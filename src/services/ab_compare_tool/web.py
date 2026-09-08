import datetime as dt
import html as html_lib
import io
import json
import mimetypes
import threading
import hashlib
import tempfile
import zipfile
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer

try:
    from http.server import ThreadingHTTPServer  # py3.7+
except ImportError:
    from socketserver import ThreadingMixIn

    class ThreadingHTTPServer(ThreadingMixIn, HTTPServer):
        daemon_threads = True
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple
from urllib.parse import parse_qs, urlparse
from config.runtime_paths import AB_COMPARE_DEFAULT_SAMPLE_ROOT

from .comparator import (
    _binary_readable_preview,
    _is_probably_text,
    _pretty_structured_content,
    _raw_text_preview,
    _read_sample,
    _read_text,
    compare_directories,
    compare_samples_in_root,
)
from .structured_compare import STRUCTURED_EXTENSIONS, parse_structured_file

_DIR_PICKER_LOCK = threading.Lock()
_compare_progress: Dict[str, Any] = {"phase": "idle", "current": "", "index": 0, "total": 0}
_compare_progress_lock = threading.Lock()


def _update_progress(phase: str, current: str, index: int, total: int) -> None:
    with _compare_progress_lock:
        _compare_progress["phase"] = phase
        _compare_progress["current"] = current
        _compare_progress["index"] = index
        _compare_progress["total"] = total


def _reset_progress() -> None:
    with _compare_progress_lock:
        _compare_progress["phase"] = "idle"
        _compare_progress["current"] = ""
        _compare_progress["index"] = 0
        _compare_progress["total"] = 0


def _json_response(handler: BaseHTTPRequestHandler, payload: Dict[str, Any], status: int = 200) -> None:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def _html_response(handler: BaseHTTPRequestHandler, html: str, status: int = 200) -> None:
    body = html.encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "text/html; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def _file_download_response(handler: BaseHTTPRequestHandler, file_path: str, display_name: str = "") -> None:
    """Serve a file with ``Content-Disposition: attachment`` to trigger browser download."""
    path = Path(file_path)
    if not path.exists() or not path.is_file():
        _json_response(handler, {"error": "file not found"}, status=HTTPStatus.NOT_FOUND)
        return

    try:
        data = path.read_bytes()
    except Exception as exc:
        _json_response(handler, {"error": f"cannot read file: {exc}"}, status=HTTPStatus.INTERNAL_SERVER_ERROR)
        return

    name = display_name or path.name
    mime_type, _ = mimetypes.guess_type(name)
    if mime_type is None:
        mime_type = "application/octet-stream"

    handler.send_response(HTTPStatus.OK)
    handler.send_header("Content-Type", mime_type)
    handler.send_header("Content-Disposition", f'attachment; filename="{name}"')
    handler.send_header("Content-Length", str(len(data)))
    handler.end_headers()
    handler.wfile.write(data)


def _parse_post_json(handler: BaseHTTPRequestHandler) -> Tuple[Dict[str, Any], Optional[str]]:
    try:
        length = int(handler.headers.get("Content-Length", "0"))
    except ValueError:
        return {}, "invalid Content-Length"
    if length <= 0:
        return {}, "empty body"
    raw = handler.rfile.read(length)
    try:
        payload = json.loads(raw.decode("utf-8"))
    except Exception as exc:
        return {}, str(exc)
    if not isinstance(payload, dict):
        return {}, "json payload must be object"
    return payload, None


def _pick_directory(initial_dir: str = "") -> Tuple[Optional[str], Optional[str]]:
    with _DIR_PICKER_LOCK:
        try:
            import tkinter as tk
            from tkinter import filedialog
        except Exception as exc:
            return None, f"无法打开目录选择器: {exc}"

        initial = str(initial_dir or "").strip()
        if initial and not Path(initial).exists():
            initial = ""

        root: Any = None
        try:
            root = tk.Tk()
            root.withdraw()
            root.attributes("-topmost", True)
            selected = filedialog.askdirectory(
                title="请选择目录",
                mustexist=True,
                initialdir=initial or str(Path.home()),
            )
            return str(selected or ""), None
        except Exception as exc:
            return None, f"打开目录选择器失败: {exc}"
        finally:
            if root is not None:
                try:
                    root.destroy()
                except Exception:
                    pass


def _to_list(value: Any) -> List[str]:
    if value is None:
        return []
    if isinstance(value, list):
        items = value
    else:
        text = str(value)
        items = text.replace("\n", ";").replace(",", ";").split(";")
    return [str(x).strip() for x in items if str(x).strip()]


def _run_dir(output_base: Path, run_id: str) -> Path:
    return output_base / run_id


def _parse_limit(value: Any, default: int = 5000, minimum: int = 1, maximum: int = 200000) -> int:
    try:
        parsed = int(str(value or "").strip())
    except Exception:
        return default
    if parsed < minimum:
        return default
    if parsed > maximum:
        return maximum
    return parsed


def _truncate_text(value: str, max_chars: int = 120000) -> Tuple[str, bool]:
    text = str(value or "")
    if len(text) <= max_chars:
        return text, False
    return text[:max_chars] + "\n... (truncated)", True


def _resolve_zip_member_name(zf: zipfile.ZipFile, member: str) -> Optional[str]:
    target = str(member or "").replace("\\", "/").lstrip("/")
    if not target:
        return None
    names = zf.namelist()
    if target in names:
        return target
    lower_target = target.lower()
    for name in names:
        norm = str(name).replace("\\", "/").lstrip("/")
        if norm.lower() == lower_target:
            return name
    return None


def _resolve_virtual_path_to_file(side_root: str, virtual_path: str) -> Tuple[Optional[Path], str, Optional[str]]:
    root = Path(str(side_root or "").strip())
    vpath = str(virtual_path or "").replace("\\", "/").strip("/")
    if not root or not root.exists() or not root.is_dir():
        return None, str(root), "根目录无效"
    if not vpath:
        return None, str(root), "虚拟路径为空"

    display_path = str((root / vpath).resolve()) if "!/" not in vpath else f"{root}\\{vpath}"
    if "!/" not in vpath:
        candidate = (root / vpath).resolve()
        if candidate.exists() and candidate.is_file():
            return candidate, str(candidate), None
        return None, str(candidate), "文件不存在"

    parts = [p for p in vpath.split("!/") if p != ""]
    if len(parts) < 2:
        return None, display_path, "压缩包虚拟路径无效"

    outer_archive = (root / parts[0]).resolve()
    if not outer_archive.exists() or not outer_archive.is_file():
        return None, str(outer_archive), "外层压缩包不存在"

    inner_parts = parts[1:]
    data: Optional[bytes] = None
    current_from_file = outer_archive

    for idx, member in enumerate(inner_parts):
        last = idx == len(inner_parts) - 1
        try:
            if current_from_file is not None:
                with zipfile.ZipFile(current_from_file, "r") as zf:
                    hit = _resolve_zip_member_name(zf, member)
                    if hit is None:
                        return None, display_path, f"压缩包内未找到成员: {member}"
                    data = zf.read(hit)
            else:
                with zipfile.ZipFile(io.BytesIO(data or b""), "r") as zf:
                    hit = _resolve_zip_member_name(zf, member)
                    if hit is None:
                        return None, display_path, f"压缩包内未找到成员: {member}"
                    data = zf.read(hit)
        except Exception as exc:
            return None, display_path, f"读取压缩包成员失败: {exc}"

        current_from_file = None
        if not last:
            if data is None:
                return None, display_path, "读取压缩包成员失败"
            continue

    if data is None:
        return None, display_path, "压缩包成员为空"

    suffix = Path(inner_parts[-1]).suffix
    cache_root = Path(tempfile.gettempdir()) / "ab_compare_tool_view_cache"
    cache_root.mkdir(parents=True, exist_ok=True)
    cache_key = hashlib.sha1(f"{root}|{vpath}".encode("utf-8", errors="replace")).hexdigest()
    cache_path = cache_root / f"{cache_key}{suffix}"
    try:
        cache_path.write_bytes(data)
    except Exception as exc:
        return None, display_path, f"写入临时查看文件失败: {exc}"
    return cache_path, display_path, None


def _preview_existing_file(file_path: Path, virtual_path: str, display_path: Optional[str] = None, max_chars: int = 120000) -> Dict[str, Any]:
    side: Dict[str, Any] = {
        "path": str(display_path or file_path),
        "exists": True,
        "mode": "missing",
        "parser": "",
        "encoding": "",
        "content": "",
        "truncated": False,
        "error": "",
    }
    suffix = Path(str(virtual_path or file_path.name)).suffix.lower()
    if suffix in STRUCTURED_EXTENSIONS:
        parsed, parser, parse_err = parse_structured_file(file_path)
        if parse_err is None:
            pretty = _pretty_structured_content(parsed, parser=parser, max_chars=max_chars)
            side.update(
                {
                    "mode": "structured",
                    "parser": str(parser or ""),
                    "encoding": "-",
                    "content": str(pretty.get("content") or ""),
                    "truncated": bool(pretty.get("truncated")),
                    "error": "",
                }
            )
            return side

    sample = b""
    sample_err: Optional[str] = None
    try:
        sample = _read_sample(file_path, size=2048)
    except Exception as exc:
        sample_err = str(exc)

    if sample and _is_probably_text(sample):
        if suffix == ".json":
            text, encoding, text_err = _read_text(file_path)
            if text_err is None and text is not None:
                try:
                    pretty_json = json.dumps(json.loads(text), ensure_ascii=False, indent=2)
                    preview, truncated = _truncate_text(pretty_json, max_chars=max_chars)
                    side.update(
                        {
                            "mode": "structured",
                            "parser": "json",
                            "encoding": encoding or "unknown",
                            "content": preview,
                            "truncated": truncated,
                            "error": "",
                        }
                    )
                    return side
                except Exception:
                    pass
        raw_preview = _raw_text_preview(file_path, max_chars=max_chars)
        side.update(
            {
                "mode": "text",
                "parser": "",
                "encoding": str(raw_preview.get("encoding") or "unknown"),
                "content": str(raw_preview.get("content") or ""),
                "truncated": bool(raw_preview.get("truncated")),
                "error": str(raw_preview.get("error") or ""),
            }
        )
        return side

    bin_preview = _binary_readable_preview(file_path, max_chars=max_chars)
    side.update(
        {
            "mode": "binary",
            "parser": "",
            "encoding": str(bin_preview.get("kind") or ""),
            "content": str(bin_preview.get("content") or ""),
            "truncated": bool(bin_preview.get("truncated")),
            "error": str(bin_preview.get("error") or sample_err or ""),
        }
    )
    if not side["content"]:
        side["content"] = "(二进制文件，无可读文本预览)"
    return side


def _build_file_content_side(actual_path: str, virtual_path: str, side_root: str = "", max_chars: int = 120000) -> Dict[str, Any]:
    side: Dict[str, Any] = {
        "path": str(actual_path or ""),
        "exists": False,
        "mode": "missing",
        "parser": "",
        "encoding": "",
        "content": "",
        "truncated": False,
        "error": "",
    }
    raw = str(actual_path or "").strip()
    if raw:
        candidate = Path(raw)
        if candidate.exists() and candidate.is_file():
            return _preview_existing_file(candidate, virtual_path=virtual_path, display_path=str(candidate), max_chars=max_chars)

    if side_root:
        resolved, display_path, resolve_err = _resolve_virtual_path_to_file(side_root=side_root, virtual_path=virtual_path)
        if resolved is not None and resolved.exists() and resolved.is_file():
            view = _preview_existing_file(resolved, virtual_path=virtual_path, display_path=display_path, max_chars=max_chars)
            if resolve_err and not view.get("error"):
                view["error"] = resolve_err
            return view
        side["path"] = display_path
        side["error"] = resolve_err or "文件不存在或不可读取"
        return side

    side["error"] = "文件不存在或不可读取"
    return side


def _attach_content_view(payload: Dict[str, Any], virtual_path: str, a_root: str = "", b_root: str = "") -> Dict[str, Any]:
    payload["view_mode"] = "content_view"
    payload["left_content"] = _build_file_content_side(
        str(payload.get("left_actual_path") or ""),
        virtual_path=virtual_path,
        side_root=a_root,
    )
    payload["right_content"] = _build_file_content_side(
        str(payload.get("right_actual_path") or ""),
        virtual_path=virtual_path,
        side_root=b_root,
    )
    return payload


def _load_report_json(output_base: Path, run_id: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    if not run_id or "/" in run_id or "\\" in run_id:
        return None, "invalid run_id"
    run_dir = _run_dir(output_base, run_id)
    if not run_dir.exists() or not run_dir.is_dir():
        return None, "run not found"
    report_json = run_dir / "report.json"
    if not report_json.exists():
        return None, "report.json not found"
    try:
        payload = json.loads(report_json.read_text(encoding="utf-8"))
    except Exception as exc:
        return None, f"invalid report.json: {exc}"
    return payload, None


def _report_file_items(report: Dict[str, Any]) -> List[Dict[str, Any]]:
    file_index = report.get("file_index")
    if isinstance(file_index, list) and file_index:
        out: List[Dict[str, Any]] = []
        for row in file_index:
            if not isinstance(row, dict):
                continue
            item = dict(row)
            item["status"] = str(item.get("status") or "different").lower()
            item["diff_type"] = str(item.get("diff_type") or item.get("type") or item.get("status") or "different").lower()
            out.append(item)
        return out

    # Backward compatibility for old reports without file_index.
    rows: List[Dict[str, Any]] = []
    for diff in report.get("differences", []) or []:
        if not isinstance(diff, dict):
            continue
        rows.append(
            {
                **diff,
                "status": "different",
                "diff_type": str(diff.get("type") or "different").lower(),
            }
        )
    for path in report.get("only_in_a", []) or []:
        rows.append(
            {
                "path": str(path),
                "status": "only_in_a",
                "diff_type": "only_in_a",
                "quick_locator": f"{path}#only_in_a",
                "left_actual_path": "",
                "right_actual_path": "",
            }
        )
    for path in report.get("only_in_b", []) or []:
        rows.append(
            {
                "path": str(path),
                "status": "only_in_b",
                "diff_type": "only_in_b",
                "quick_locator": f"{path}#only_in_b",
                "left_actual_path": "",
                "right_actual_path": "",
            }
        )
    return rows


def _to_file_preview(item: Dict[str, Any]) -> Dict[str, Any]:
    status = str(item.get("status") or "different").lower()
    diff_type = str(item.get("diff_type") or item.get("type") or status or "different").lower()
    status_tags = _build_status_tags(item=item, status=status, diff_type=diff_type)
    preview = {
        "path": item.get("path"),
        "status": status,
        "diff_type": diff_type,
        "status_tags": status_tags,
        "type": item.get("type") or diff_type,
        "quick_locator": item.get("quick_locator"),
        "left_actual_path": item.get("left_actual_path"),
        "right_actual_path": item.get("right_actual_path"),
        "is_diff": status != "identical",
    }
    if "_sample_id" in item:
        preview["sample_id"] = item.get("_sample_id")
        preview["batch_original_path"] = item.get("_original_path")
    if diff_type == "text_difference":
        preview["first_change_left_line"] = item.get("first_change_left_line")
        preview["first_change_right_line"] = item.get("first_change_right_line")
        preview["hunk_count"] = item.get("hunk_count")
        preview["diff_preview"] = item.get("diff_preview", [])[:5]
    elif diff_type == "structured_difference":
        preview["parser"] = item.get("parser")
        preview["diff_count"] = item.get("diff_count")
        first = (item.get("diffs") or [{}])[0]
        preview["first_structured_path"] = first.get("path")
    elif diff_type == "binary_difference":
        preview["first_diff_offset"] = item.get("first_diff_offset")
        preview["readable_first_change_left_line"] = item.get("readable_first_change_left_line")
        preview["readable_first_change_right_line"] = item.get("readable_first_change_right_line")
        preview["readable_hunk_count"] = item.get("readable_hunk_count")
    return preview


def _build_status_tags(item: Dict[str, Any], status: str, diff_type: str) -> List[str]:
    tags: List[str] = []
    seen: Set[str] = set()

    def _add(tag: Any) -> None:
        t = str(tag or "").strip().lower()
        if not t or t in seen:
            return
        seen.add(t)
        tags.append(t)

    raw_tags = item.get("status_tags")
    if isinstance(raw_tags, list):
        for t in raw_tags:
            _add(t)

    if diff_type and diff_type not in {"different", status}:
        _add(diff_type)

    # Multi-label strategy: a structured/binary diff can also carry readable text diff signals.
    if diff_type in {"structured_difference", "format_only_difference"}:
        _add("text_difference")
    if diff_type == "binary_difference":
        try:
            if int(item.get("readable_hunk_count") or 0) > 0:
                _add("text_difference")
        except Exception:
            pass

    if status in {"identical", "only_in_a", "only_in_b"}:
        _add(status)

    concrete = {
        "text_difference",
        "structured_difference",
        "binary_difference",
        "structured_parse_error",
        "text_decode_error",
        "format_only_difference",
    }
    if status == "different":
        if not any(t in concrete for t in tags):
            _add("different")
    elif status:
        _add(status)

    if not tags:
        _add(diff_type or status or "different")
    return tags


def _filter_file_items(
    items_src: Sequence[Dict[str, Any]],
    keyword: str,
    diff_type: str,
    ext: str,
    dir_prefix: str,
) -> List[Dict[str, Any]]:
    kw = str(keyword or "").strip().lower()
    dt = str(diff_type or "").strip().lower()
    ex = str(ext or "").strip().lower()
    if ex and not ex.startswith("."):
        ex = "." + ex
    dir_norm = str(dir_prefix or "").strip().replace("\\", "/").strip("/").lower()
    root_only = dir_norm in {"__root__"}

    items: List[Dict[str, Any]] = []
    for item in items_src:
        path = str(item.get("path", ""))
        locator = str(item.get("quick_locator", ""))
        status = str(item.get("status") or "different").lower()
        dtype = str(item.get("diff_type") or item.get("type") or status).lower()
        tags = set(_build_status_tags(item=item, status=status, diff_type=dtype))
        suffix = Path(path).suffix.lower()
        path_norm = path.replace("\\", "/").lower()

        if kw and kw not in path.lower() and kw not in locator.lower():
            continue
        if dt and dt != "all":
            if dt in {"identical", "different", "only_in_a", "only_in_b"}:
                if status != dt:
                    continue
            elif dt not in tags and dtype != dt:
                continue
        if ex and suffix != ex:
            continue
        if root_only:
            if "/" in path_norm:
                continue
        elif dir_norm:
            if not (
                path_norm == dir_norm
                or path_norm.startswith(dir_norm + "/")
                or path_norm.startswith(dir_norm + "!/")
            ):
                continue
        items.append(item)
    return items


def _difference_dir_path(virtual_path: str) -> str:
    path = str(virtual_path or "").replace("\\", "/")
    if "/" not in path:
        return ""
    return path.rsplit("/", 1)[0]


def _build_dir_tree(items: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    root: Dict[str, Any] = {
        "name": "",
        "path": "",
        "count": 0,
        "diff_count": 0,
        "ok_count": 0,
        "files": [],
        "children": {},
    }

    for item in items:
        path = str(item.get("path", ""))
        if not path:
            continue
        status = str(item.get("status") or "different").lower()
        is_diff = status != "identical"
        dir_path = _difference_dir_path(path)
        file_name = path.rsplit("/", 1)[-1]
        root["count"] += 1
        if is_diff:
            root["diff_count"] += 1
        else:
            root["ok_count"] += 1

        cursor = root
        parts = [p for p in dir_path.split("/") if p] if dir_path else []
        acc: List[str] = []
        for part in parts:
            acc.append(part)
            key = "/".join(acc)
            children = cursor["children"]
            if part not in children:
                children[part] = {
                    "name": part,
                    "path": key,
                    "count": 0,
                    "diff_count": 0,
                    "ok_count": 0,
                    "files": [],
                    "children": {},
                }
            cursor = children[part]
            cursor["count"] += 1
            if is_diff:
                cursor["diff_count"] += 1
            else:
                cursor["ok_count"] += 1
        node_files = cursor.setdefault("files", [])
        node_files.append(
            {
                "name": file_name,
                "path": path,
                "count": 1,
                "diff_count": 1 if is_diff else 0,
                "ok_count": 0 if is_diff else 1,
                "files": [],
                "children": {},
            }
        )

    def _serialize(node: Dict[str, Any]) -> Dict[str, Any]:
        children_map = node.get("children", {})
        children = [_serialize(children_map[k]) for k in sorted(children_map.keys(), key=lambda x: x.lower())]
        diff_count = int(node.get("diff_count", 0) or 0)
        total_count = int(node.get("count", 0) or 0)
        files_src = node.get("files") if isinstance(node.get("files"), list) else []
        files = sorted(
            [
                {
                    "name": str(x.get("name", "")),
                    "path": str(x.get("path", "")),
                    "count": int(x.get("count", 0) or 0),
                    "diff_count": int(x.get("diff_count", 0) or 0),
                    "ok_count": int(x.get("ok_count", 0) or 0),
                    "files": [],
                    "children": [],
                }
                for x in files_src
                if isinstance(x, dict)
            ],
            key=lambda x: str(x.get("name", "")).lower(),
        )

        # Merge archive container file with extracted archive folder:
        # e.g. ".../FP_LOAD_DATA.zip" + ".../FP_LOAD_DATA.zip!" -> one row ".../FP_LOAD_DATA.zip".
        if children and files:
            children_by_path: Dict[str, Dict[str, Any]] = {}
            for child in children:
                c_path = str(child.get("path", ""))
                if c_path:
                    children_by_path[c_path] = child
            merged_files: List[Dict[str, Any]] = []
            for rf in files:
                rf_path = str(rf.get("path", ""))
                archive_dir_path = rf_path + "!"
                target = children_by_path.get(archive_dir_path)
                # Avoid accidental merge if a real folder with same plain name already exists.
                if target is None or rf_path in children_by_path:
                    merged_files.append(rf)
                    continue
                target["name"] = rf.get("name", target.get("name", ""))
                target["path"] = rf_path
                target["count"] = int(target.get("count", 0) or 0) + int(rf.get("count", 0) or 0)
                target["diff_count"] = int(target.get("diff_count", 0) or 0) + int(rf.get("diff_count", 0) or 0)
                target["ok_count"] = int(target.get("ok_count", 0) or 0) + int(rf.get("ok_count", 0) or 0)
                target["has_diff"] = int(target.get("diff_count", 0) or 0) > 0
            files = merged_files
            children = sorted(children, key=lambda x: str(x.get("name", "")).lower())

        return {
            "name": node.get("name", ""),
            "path": node.get("path", ""),
            "count": total_count,
            "diff_count": diff_count,
            "ok_count": int(node.get("ok_count", 0) or 0),
            "files": files,
            "root_files": files if str(node.get("path", "")) == "" else [],
            "has_diff": diff_count > 0,
            "children": children,
        }

    return _serialize(root)


def _load_diff_list(
    output_base: Path,
    run_id: str,
    limit: int = 5000,
    keyword: str = "",
    diff_type: str = "all",
    ext: str = "",
    dir_prefix: str = "",
) -> Tuple[Optional[List[Dict[str, Any]]], Optional[str], int]:
    report, err = _load_report_json(output_base, run_id)
    if err:
        return None, err, 0
    file_items = _report_file_items(report)
    filtered = _filter_file_items(
        file_items,
        keyword=keyword,
        diff_type=diff_type,
        ext=ext,
        dir_prefix=dir_prefix,
    )
    return [_to_file_preview(x) for x in filtered[:limit]], None, len(filtered)


def _load_dir_tree(
    output_base: Path,
    run_id: str,
    keyword: str = "",
    diff_type: str = "all",
    ext: str = "",
) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    report, err = _load_report_json(output_base, run_id)
    if err:
        return None, err
    file_items = _report_file_items(report)
    filtered = _filter_file_items(
        file_items,
        keyword=keyword,
        diff_type=diff_type,
        ext=ext,
        dir_prefix="",
    )
    return _build_dir_tree(filtered), None


def _load_file_diff(output_base: Path, run_id: str, virtual_path: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    report, err = _load_report_json(output_base, run_id)
    if err:
        return None, err
    report_input = report.get("input", {}) if isinstance(report.get("input"), dict) else {}
    a_root = str(report_input.get("a_dir") or "")
    b_root = str(report_input.get("b_dir") or "")
    for item in report.get("differences", []):
        if str(item.get("path")) == virtual_path:
            return item, None
    for row in _report_file_items(report):
        if str(row.get("path", "")) != virtual_path:
            continue
        status = str(row.get("status") or "different").lower()
        diff_type = str(row.get("diff_type") or status).lower()
        payload = {
            "type": status,
            "status": status,
            "diff_type": diff_type,
            "path": virtual_path,
            "quick_locator": str(row.get("quick_locator") or ""),
            "left_actual_path": str(row.get("left_actual_path") or ""),
            "right_actual_path": str(row.get("right_actual_path") or ""),
            "left_size": row.get("left_size"),
            "right_size": row.get("right_size"),
            "detail": "文件内容一致" if status == "identical" else ("仅A存在" if status == "only_in_a" else "仅B存在"),
        }
        if status in {"identical", "only_in_a", "only_in_b"}:
            payload = _attach_content_view(payload, virtual_path=virtual_path, a_root=a_root, b_root=b_root)
        return payload, None
    return None, "file path not found"


def _load_history(output_base: Path, limit: int = 80) -> List[Dict[str, Any]]:
    history: List[Dict[str, Any]] = []
    if not output_base.exists() or not output_base.is_dir():
        return history

    run_dirs = [
        p
        for p in output_base.iterdir()
        if p.is_dir() and (p.name.startswith("run_") or p.name.startswith("batch_"))
    ]
    run_dirs.sort(key=lambda p: p.stat().st_mtime, reverse=True)

    for run_dir in run_dirs[:limit]:
        is_batch = run_dir.name.startswith("batch_")
        if is_batch:
            batch_summary_json = run_dir / "batch_summary.json"
            batch_summary_html = run_dir / "batch_summary.html"
            if not batch_summary_html.exists():
                continue
            item = {
                "run_id": run_dir.name,
                "run_kind": "batch",
                "run_path": str(run_dir),
                "report_html": str(batch_summary_html.resolve()),
                "created_at": dt.datetime.fromtimestamp(run_dir.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
                "summary": {},
                "analytics": {},
            }
            if batch_summary_json.exists():
                try:
                    payload = json.loads(batch_summary_json.read_text(encoding="utf-8"))
                    item["summary"] = payload.get("summary", {})
                    item["sample_count"] = len(payload.get("samples", []) or [])
                except Exception:
                    pass
            history.append(item)
            continue

        summary_json = run_dir / "summary.json"
        report_md = run_dir / "report.md"
        report_json = run_dir / "report.json"
        final_json = run_dir / "final_json.json"
        report_html = run_dir / "report.html"
        report_trace_csv = run_dir / "report_trace.csv"
        if not report_html.exists():
            continue
        item = {
            "run_id": run_dir.name,
            "run_kind": "single",
            "run_path": str(run_dir),
            "report_markdown": str(report_md.resolve()),
            "report_json": str(report_json.resolve()),
            "final_json": str(final_json.resolve()),
            "report_html": str(report_html.resolve()),
            "report_trace_csv": str(report_trace_csv.resolve()),
            "created_at": dt.datetime.fromtimestamp(run_dir.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
            "summary": {},
            "analytics": {},
        }
        if summary_json.exists():
            try:
                payload = json.loads(summary_json.read_text(encoding="utf-8"))
                item["summary"] = payload.get("summary", {})
                item["analytics"] = payload.get("analytics", {})
            except Exception:
                pass
        history.append(item)
    return history


def _load_report_content(output_base: Path, run_id: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    if not run_id or "/" in run_id or "\\" in run_id:
        return None, "invalid run_id"
    run_dir = _run_dir(output_base, run_id)
    if not run_dir.exists() or not run_dir.is_dir():
        return None, "run not found"

    report_md = run_dir / "report.md"
    report_json = run_dir / "report.json"
    final_json = run_dir / "final_json.json"
    report_html = run_dir / "report.html"
    report_trace_csv = run_dir / "report_trace.csv"
    summary_json = run_dir / "summary.json"
    if not report_md.exists():
        return None, "report.md not found"

    summary: Dict[str, Any] = {}
    analytics: Dict[str, Any] = {}
    if summary_json.exists():
        try:
            payload = json.loads(summary_json.read_text(encoding="utf-8"))
            summary = payload.get("summary", {})
            analytics = payload.get("analytics", {})
        except Exception:
            summary = {}
            analytics = {}

    return (
        {
            "run_id": run_id,
            "report_markdown_path": str(report_md.resolve()),
            "report_json_path": str(report_json.resolve()),
            "final_json_path": str(final_json.resolve()),
            "report_html_path": str(report_html.resolve()),
            "report_trace_csv_path": str(report_trace_csv.resolve()),
            "summary": summary,
            "analytics": analytics,
            "markdown_content": report_md.read_text(encoding="utf-8"),
        },
        None,
    )


def _load_report_html_content(output_base: Path, run_id: str) -> Tuple[Optional[str], Optional[str]]:
    if not run_id or "/" in run_id or "\\" in run_id:
        return None, "invalid run_id"
    run_dir = _run_dir(output_base, run_id)
    if not run_dir.exists() or not run_dir.is_dir():
        return None, "run not found"
    report_html = run_dir / "report.html"
    if not report_html.exists():
        return None, "report.html not found"
    try:
        return report_html.read_text(encoding="utf-8"), None
    except Exception as exc:
        return None, f"cannot read report.html: {exc}"


def _inject_batch_sample_links(html_text: str, report_dir: Path) -> str:
    report_dir_json = json.dumps(str(report_dir))
    rewrite_script = f"""
<script>
(function() {{
  const REPORT_DIR = {report_dir_json};
  const toSampleUrl = (sampleId) => {{
    const sampleReport = REPORT_DIR + "/samples/" + sampleId + "/report.html";
    return "/api/report-html-path?report_html=" + encodeURIComponent(sampleReport);
  }};
  const pickSampleId = (a) => {{
    const dataSid = (a.getAttribute("data-sample-id") || "").trim();
    if (dataSid) return dataSid;
    const hrefRaw = String(a.getAttribute("href") || "");
    const hrefNorm = hrefRaw.replace(/\\\\/g, "/");
    const m = hrefNorm.match(/\\/samples\\/([^\\/]+)\\/report\\.html$/i);
    if (m && m[1]) return m[1];
    const tr = a.closest("tr");
    if (!tr) return "";
    const firstCell = tr.querySelector("td.mono");
    return firstCell ? String(firstCell.textContent || "").trim() : "";
  }};
  document.querySelectorAll("a[href]").forEach((a) => {{
    const sid = pickSampleId(a);
    if (!sid) return;
    a.setAttribute("href", toSampleUrl(sid));
    a.setAttribute("target", "_blank");
    a.setAttribute("rel", "noopener");
  }});
}})();
</script>
"""
    if "</body>" in html_text:
        return html_text.replace("</body>", rewrite_script + "\n</body>", 1)
    return html_text + rewrite_script


def _load_report_html_by_path(report_html_path: str) -> Tuple[Optional[str], Optional[str]]:
    raw = str(report_html_path or "").strip()
    if not raw:
        return None, "invalid report_html path"
    html_path = Path(raw)
    if html_path.name.lower() not in {"report.html", "batch_summary.html"}:
        return None, "invalid report html name"
    if not html_path.exists() or not html_path.is_file():
        return None, "report.html not found"
    try:
        html_text = html_path.read_text(encoding="utf-8")
        if html_path.name.lower() == "batch_summary.html":
            html_text = _inject_batch_sample_links(html_text, report_dir=html_path.parent)
        return html_text, None
    except Exception as exc:
        return None, f"cannot read report.html: {exc}"


def _safe_child_dir(base: Path, child_name: str, required_prefix: str = "") -> Tuple[Optional[Path], Optional[str]]:
    if not child_name or "/" in child_name or "\\" in child_name:
        return None, "invalid name"
    if required_prefix and not child_name.startswith(required_prefix):
        return None, f"name must start with {required_prefix}"

    resolved_base = base.resolve()
    resolved = (resolved_base / child_name).resolve()
    try:
        resolved.relative_to(resolved_base)
    except ValueError:
        return None, "invalid path"
    if not resolved.exists() or not resolved.is_dir():
        return None, "path not found"
    return resolved, None


def _load_batch_summary(output_base: Path, batch_run_id: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    batch_dir, err = _safe_child_dir(output_base, batch_run_id, required_prefix="batch_")
    if err:
        return None, err
    summary_path = (batch_dir or output_base) / "batch_summary.json"
    if not summary_path.exists():
        return None, "batch_summary.json not found"
    try:
        payload = json.loads(summary_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return None, f"invalid batch_summary.json: {exc}"
    return payload, None


def _load_batch_report_html_content(output_base: Path, batch_run_id: str) -> Tuple[Optional[str], Optional[str]]:
    batch_dir, err = _safe_child_dir(output_base, batch_run_id, required_prefix="batch_")
    if err:
        return None, err
    report_html = (batch_dir or output_base) / "batch_summary.html"
    if not report_html.exists():
        return None, "batch_summary.html not found"
    try:
        html_text = report_html.read_text(encoding="utf-8")
        html_text = _inject_batch_sample_links(html_text, report_dir=report_html.parent)
        return html_text, None
    except Exception as exc:
        return None, f"cannot read batch_summary.html: {exc}"


def _load_batch_sample_report_html_content(
    output_base: Path,
    batch_run_id: str,
    sample_id: str,
) -> Tuple[Optional[str], Optional[str]]:
    if not sample_id or "/" in sample_id or "\\" in sample_id:
        return None, "invalid sample_id"
    batch_dir, err = _safe_child_dir(output_base, batch_run_id, required_prefix="batch_")
    if err:
        return None, err
    sample_report = (batch_dir or output_base) / "samples" / sample_id / "report.html"
    try:
        sample_report.relative_to((batch_dir or output_base).resolve())
    except ValueError:
        return None, "invalid sample report path"
    if not sample_report.exists():
        return None, "sample report.html not found"
    try:
        return sample_report.read_text(encoding="utf-8"), None
    except Exception as exc:
        return None, f"cannot read sample report.html: {exc}"


def _load_batch_diff_items(output_base: Path, batch_run_id: str) -> Tuple[Optional[List[Dict[str, Any]]], Optional[str]]:
    payload, err = _load_batch_summary(output_base=output_base, batch_run_id=batch_run_id)
    if err:
        return None, err

    batch_dir, err = _safe_child_dir(output_base, batch_run_id, required_prefix="batch_")
    if err:
        return None, err

    items: List[Dict[str, Any]] = []
    for sample in payload.get("samples", []) or []:
        sample_id = str(sample.get("sample_id", "") or "").strip()
        status = str(sample.get("status", "") or "").lower()
        if not sample_id or status != "ok":
            continue
        sample_report = (batch_dir or output_base) / "samples" / sample_id / "report.json"
        if not sample_report.exists():
            continue
        try:
            report_payload = json.loads(sample_report.read_text(encoding="utf-8"))
        except Exception:
            continue

        for diff in report_payload.get("differences", []) or []:
            if not isinstance(diff, dict):
                continue
            origin_path = str(diff.get("path", ""))
            merged = dict(diff)
            merged["_sample_id"] = sample_id
            merged["_original_path"] = origin_path
            merged["path"] = f"{sample_id}/{origin_path}" if origin_path else sample_id
            locator = str(diff.get("quick_locator", "") or "")
            merged["quick_locator"] = f"{sample_id} | {locator}" if locator else sample_id
            items.append(merged)
    return items, None


_batch_file_items_cache: Dict[str, List[Dict[str, Any]]] = {}


def _load_batch_file_items(output_base: Path, batch_run_id: str, sample_id: str = "") -> Tuple[Optional[List[Dict[str, Any]]], Optional[str]]:
    sid = str(sample_id or "").strip()
    cache_key = f"{output_base.resolve()}/{batch_run_id}/{sid}"
    if cache_key in _batch_file_items_cache:
        return _batch_file_items_cache[cache_key], None

    payload, err = _load_batch_summary(output_base=output_base, batch_run_id=batch_run_id)
    if err:
        return None, err

    batch_dir, err = _safe_child_dir(output_base, batch_run_id, required_prefix="batch_")
    if err:
        return None, err

    items: List[Dict[str, Any]] = []
    for sample in payload.get("samples", []) or []:
        s_id = str(sample.get("sample_id", "") or "").strip()
        if sid and s_id != sid:
            continue
        status = str(sample.get("status", "") or "").lower()
        if not s_id or status != "ok":
            continue
        sample_report = (batch_dir or output_base) / "samples" / s_id / "report.json"
        if not sample_report.exists():
            continue
        try:
            report_payload = json.loads(sample_report.read_text(encoding="utf-8"))
        except Exception:
            continue

        for row in _report_file_items(report_payload):
            if not isinstance(row, dict):
                continue
            origin_path = str(row.get("path", ""))
            merged = dict(row)
            merged["_sample_id"] = s_id
            merged["_original_path"] = origin_path
            # When viewing a single sample, use the original path (no prefix).
            if sid:
                merged["path"] = origin_path
                merged["quick_locator"] = str(row.get("quick_locator", "") or "")
            else:
                merged["path"] = f"{s_id}/{origin_path}" if origin_path else s_id
                locator = str(row.get("quick_locator", "") or "")
                merged["quick_locator"] = f"{s_id} | {locator}" if locator else s_id
            items.append(merged)
    _batch_file_items_cache[cache_key] = items
    return items, None


def _load_batch_diff_list(
    output_base: Path,
    batch_run_id: str,
    limit: int = 5000,
    keyword: str = "",
    diff_type: str = "all",
    ext: str = "",
    dir_prefix: str = "",
    sample_id: str = "",
) -> Tuple[Optional[List[Dict[str, Any]]], Optional[str], int]:
    file_items, err = _load_batch_file_items(output_base=output_base, batch_run_id=batch_run_id, sample_id=sample_id)
    if err:
        return None, err, 0
    filtered = _filter_file_items(
        file_items or [],
        keyword=keyword,
        diff_type=diff_type,
        ext=ext,
        dir_prefix=dir_prefix,
    )
    return [_to_file_preview(x) for x in filtered[:limit]], None, len(filtered)


def _load_batch_dir_tree(
    output_base: Path,
    batch_run_id: str,
    keyword: str = "",
    diff_type: str = "all",
    ext: str = "",
    sample_id: str = "",
) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    file_items, err = _load_batch_file_items(output_base=output_base, batch_run_id=batch_run_id, sample_id=sample_id)
    if err:
        return None, err
    filtered = _filter_file_items(
        file_items or [],
        keyword=keyword,
        diff_type=diff_type,
        ext=ext,
        dir_prefix="",
    )
    return _build_dir_tree(filtered), None


def _load_batch_file_diff(
    output_base: Path,
    batch_run_id: str,
    sample_id: str,
    virtual_path: str,
) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    sample = str(sample_id or "").strip()
    origin = str(virtual_path or "").strip()
    if not sample and "/" in origin:
        sample, origin = origin.split("/", 1)
    if not sample:
        return None, "sample_id is required"

    batch_dir, err = _safe_child_dir(output_base, batch_run_id, required_prefix="batch_")
    if err:
        return None, err

    sample_report = (batch_dir or output_base) / "samples" / sample / "report.json"
    if not sample_report.exists():
        return None, "sample report.json not found"

    try:
        report_payload = json.loads(sample_report.read_text(encoding="utf-8"))
    except Exception as exc:
        return None, f"invalid sample report.json: {exc}"
    report_input = report_payload.get("input", {}) if isinstance(report_payload.get("input"), dict) else {}
    a_root = str(report_input.get("a_dir") or "")
    b_root = str(report_input.get("b_dir") or "")

    for item in report_payload.get("differences", []) or []:
        if str(item.get("path", "")) != origin:
            continue
        merged = dict(item)
        merged["sample_id"] = sample
        merged["batch_original_path"] = origin
        merged["path"] = f"{sample}/{origin}" if origin else sample
        locator = str(item.get("quick_locator", "") or "")
        merged["quick_locator"] = f"{sample} | {locator}" if locator else sample
        return merged, None
    for row in _report_file_items(report_payload):
        if str(row.get("path", "")) != origin:
            continue
        merged = dict(row)
        merged["sample_id"] = sample
        merged["batch_original_path"] = origin
        merged["path"] = f"{sample}/{origin}" if origin else sample
        locator = str(row.get("quick_locator", "") or "")
        merged["quick_locator"] = f"{sample} | {locator}" if locator else sample
        merged["type"] = str(merged.get("status") or merged.get("diff_type") or "unknown")
        status = str(merged.get("status") or "").lower()
        if status in {"identical", "only_in_a", "only_in_b"}:
            merged = _attach_content_view(merged, virtual_path=origin, a_root=a_root, b_root=b_root)
        return merged, None
    return None, "file path not found"


def _make_page(default_a: str, default_b: str, output_base: str, default_sample_root: str, compact: bool = False) -> str:
    header_html = ""
    compact_css = """
    :root {
      --bg: #fff !important;
      --bg-soft: #fff !important;
      --panel: #fff !important;
      --primary-soft: #fff !important;
      --ok-soft: #fff !important;
      --danger-soft: #fff !important;
      --card-shadow: none !important;
      --card-shadow-soft: none !important;
      --radius: 0 !important;
      --radius-sm: 0 !important;
    }
    html, body {
      background: #fff !important;
      overflow-x: hidden !important;
    }
    .wrap {
      width: 100% !important;
      max-width: 100% !important;
      margin: 0 !important;
      padding: 8px !important;
    }
    .card {
      margin: 0 !important;
      border: 0 !important;
      border-radius: 0 !important;
      padding: 8px !important;
      box-shadow: none !important;
      animation: none !important;
    }
    h1,
    .card h1 {
      display: none !important;
    }
    .actions {
      margin-top: 8px !important;
      padding-top: 8px !important;
    }
    .workspace-block,
    .metric,
    .scroll,
    .tree-scroll,
    .tree-body,
    .detail-meta,
    .history-scroll,
    .structured-panel,
    .structured-panel pre,
    .progress-wrap,
    table,
    th,
    td {
      background: #fff !important;
      background-image: none !important;
      box-shadow: none !important;
    }
    .workspace-block {
      margin-bottom: 6px !important;
      padding: 8px !important;
      border-radius: 8px !important;
      border-color: #edf2f7 !important;
    }
    """ if compact else ""

    template_path = Path(__file__).resolve().parents[3] / "templates" / "ab_compare_page.html"
    try:
        template = template_path.read_text(encoding="utf-8")
    except Exception as exc:
        return f"<!doctype html><html><body>template load failed: {html_lib.escape(str(exc))}</body></html>"

    return (
        template
        .replace("__DEFAULT_A__", html_lib.escape(default_a, quote=True))
        .replace("__DEFAULT_B__", html_lib.escape(default_b, quote=True))
        .replace("__OUTPUT_BASE__", html_lib.escape(output_base, quote=True))
        .replace("__DEFAULT_SAMPLE_ROOT__", html_lib.escape(default_sample_root, quote=True))
        .replace("__HEADER_HTML__", header_html)
        .replace("__COMPACT_CSS__", compact_css)
    )


class CompareHandler(BaseHTTPRequestHandler):
    default_a = ""
    default_b = ""
    default_output_base = str(Path.cwd() / "reports")
    default_sample_root = str(AB_COMPARE_DEFAULT_SAMPLE_ROOT)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        query = self._query_to_dict(parsed.query)

        if parsed.path == "/":
            compact = str(query.get("compact", "")).strip().lower() in {"1", "true", "yes", "y"}
            _html_response(
                self,
                _make_page(
                    default_a=self.default_a,
                    default_b=self.default_b,
                    output_base=self.default_output_base,
                    default_sample_root=self.default_sample_root,
                    compact=compact,
                ),
            )
            return

        if parsed.path == "/health":
            _json_response(self, {"ok": True})
            return

        if parsed.path == "/api/progress":
            with _compare_progress_lock:
                snap = dict(_compare_progress)
            _json_response(self, {"ok": True, **snap})
            return

        if parsed.path == "/api/pick-directory":
            initial_dir = query.get("initial_dir", "")
            picked, err = _pick_directory(initial_dir=initial_dir)
            if err:
                _json_response(self, {"error": err}, status=HTTPStatus.BAD_REQUEST)
                return
            _json_response(self, {"ok": True, "path": picked or ""})
            return

        if parsed.path == "/api/history":
            output_base = Path(query.get("output_dir", self.default_output_base))
            history = _load_history(output_base=output_base)
            _json_response(self, {"ok": True, "history": history})
            return

        if parsed.path == "/api/download":
            file_path = query.get("path", "")
            display_name = query.get("name", "")
            if not file_path:
                _json_response(self, {"error": "path is required"}, status=HTTPStatus.BAD_REQUEST)
                return

            # Security: verify the resolved path is within the output base directory.
            output_base = Path(self.default_output_base).resolve()
            resolved = Path(file_path).resolve()
            try:
                resolved.relative_to(output_base)
            except ValueError:
                # Also allow download if the file is under the temp view cache.
                cache_root = Path(tempfile.gettempdir()) / "ab_compare_tool_view_cache"
                try:
                    resolved.relative_to(cache_root.resolve())
                except ValueError:
                    _json_response(self, {"error": "access denied"}, status=HTTPStatus.FORBIDDEN)
                    return

            _file_download_response(self, str(resolved), display_name=display_name)
            return

        if parsed.path == "/api/report":
            output_base = Path(query.get("output_dir", self.default_output_base))
            run_id = query.get("run_id", "")
            payload, err = _load_report_content(output_base=output_base, run_id=run_id)
            if err:
                _json_response(self, {"error": err}, status=HTTPStatus.BAD_REQUEST)
                return
            _json_response(self, {"ok": True, **(payload or {})})
            return

        if parsed.path == "/api/report-html":
            output_base = Path(query.get("output_dir", self.default_output_base))
            run_id = query.get("run_id", "")
            html_text, err = _load_report_html_content(output_base=output_base, run_id=run_id)
            if err:
                _html_response(self, f"<h3>无法打开报告</h3><pre>{html_lib.escape(err)}</pre>", status=HTTPStatus.BAD_REQUEST)
                return
            _html_response(self, html_text or "", status=HTTPStatus.OK)
            return

        if parsed.path == "/api/report-html-path":
            report_html_path = query.get("report_html", "")
            html_text, err = _load_report_html_by_path(report_html_path=report_html_path)
            if err:
                _html_response(self, f"<h3>无法打开报告</h3><pre>{html_lib.escape(err)}</pre>", status=HTTPStatus.BAD_REQUEST)
                return
            _html_response(self, html_text or "", status=HTTPStatus.OK)
            return

        if parsed.path == "/api/batch-summary":
            output_base = Path(query.get("output_dir", self.default_output_base))
            batch_run_id = query.get("batch_run_id", "")
            payload, err = _load_batch_summary(output_base=output_base, batch_run_id=batch_run_id)
            if err:
                _json_response(self, {"error": err}, status=HTTPStatus.BAD_REQUEST)
                return
            _json_response(self, {"ok": True, **(payload or {})})
            return

        if parsed.path == "/api/batch-report-html":
            output_base = Path(query.get("output_dir", self.default_output_base))
            batch_run_id = query.get("batch_run_id", "")
            html_text, err = _load_batch_report_html_content(output_base=output_base, batch_run_id=batch_run_id)
            if err:
                _html_response(self, f"<h3>无法打开批量报告</h3><pre>{html_lib.escape(err)}</pre>", status=HTTPStatus.BAD_REQUEST)
                return
            _html_response(self, html_text or "", status=HTTPStatus.OK)
            return

        if parsed.path == "/api/batch-sample-report-html":
            output_base = Path(query.get("output_dir", self.default_output_base))
            batch_run_id = query.get("batch_run_id", "")
            sample_id = query.get("sample_id", "")
            html_text, err = _load_batch_sample_report_html_content(
                output_base=output_base,
                batch_run_id=batch_run_id,
                sample_id=sample_id,
            )
            if err:
                _html_response(self, f"<h3>无法打开样本报告</h3><pre>{html_lib.escape(err)}</pre>", status=HTTPStatus.BAD_REQUEST)
                return
            _html_response(self, html_text or "", status=HTTPStatus.OK)
            return

        if parsed.path == "/api/batch-dir-tree":
            output_base = Path(query.get("output_dir", self.default_output_base))
            batch_run_id = query.get("batch_run_id", "")
            sample_id = query.get("sample_id", "")
            keyword = query.get("keyword", "")
            diff_type = query.get("diff_type", "all")
            ext = query.get("ext", "")
            tree, err = _load_batch_dir_tree(
                output_base=output_base,
                batch_run_id=batch_run_id,
                sample_id=sample_id,
                keyword=keyword,
                diff_type=diff_type,
                ext=ext,
            )
            if err:
                _json_response(self, {"error": err}, status=HTTPStatus.BAD_REQUEST)
                return
            _json_response(self, {"ok": True, "batch_run_id": batch_run_id, "tree": tree or {"count": 0, "children": []}})
            return

        if parsed.path == "/api/batch-diff-list":
            output_base = Path(query.get("output_dir", self.default_output_base))
            batch_run_id = query.get("batch_run_id", "")
            sample_id = query.get("sample_id", "")
            limit = _parse_limit(query.get("limit", "5000"), default=5000)
            keyword = query.get("keyword", "")
            diff_type = query.get("diff_type", "all")
            ext = query.get("ext", "")
            dir_prefix = query.get("dir", "")
            payload, err, total = _load_batch_diff_list(
                output_base=output_base,
                batch_run_id=batch_run_id,
                sample_id=sample_id,
                limit=limit,
                keyword=keyword,
                diff_type=diff_type,
                ext=ext,
                dir_prefix=dir_prefix,
            )
            if err:
                _json_response(self, {"error": err}, status=HTTPStatus.BAD_REQUEST)
                return
            _json_response(
                self,
                {
                    "ok": True,
                    "batch_run_id": batch_run_id,
                    "filtered_total": total,
                    "differences": payload or [],
                },
            )
            return

        if parsed.path == "/api/batch-file-diff":
            output_base = Path(query.get("output_dir", self.default_output_base))
            batch_run_id = query.get("batch_run_id", "")
            sample_id = query.get("sample_id", "")
            diff_path = query.get("path", "")
            payload, err = _load_batch_file_diff(
                output_base=output_base,
                batch_run_id=batch_run_id,
                sample_id=sample_id,
                virtual_path=diff_path,
            )
            if err:
                _json_response(self, {"error": err}, status=HTTPStatus.BAD_REQUEST)
                return
            _json_response(self, {"ok": True, "batch_run_id": batch_run_id, "sample_id": sample_id, "diff": payload or {}})
            return

        if parsed.path == "/api/dir-tree":
            output_base = Path(query.get("output_dir", self.default_output_base))
            run_id = query.get("run_id", "")
            keyword = query.get("keyword", "")
            diff_type = query.get("diff_type", "all")
            ext = query.get("ext", "")
            tree, err = _load_dir_tree(
                output_base=output_base,
                run_id=run_id,
                keyword=keyword,
                diff_type=diff_type,
                ext=ext,
            )
            if err:
                _json_response(self, {"error": err}, status=HTTPStatus.BAD_REQUEST)
                return
            _json_response(self, {"ok": True, "run_id": run_id, "tree": tree or {"count": 0, "children": []}})
            return

        if parsed.path == "/api/diff-list":
            output_base = Path(query.get("output_dir", self.default_output_base))
            run_id = query.get("run_id", "")
            limit = _parse_limit(query.get("limit", "5000"), default=5000)
            keyword = query.get("keyword", "")
            diff_type = query.get("diff_type", "all")
            ext = query.get("ext", "")
            dir_prefix = query.get("dir", "")
            payload, err, total = _load_diff_list(
                output_base=output_base,
                run_id=run_id,
                limit=limit,
                keyword=keyword,
                diff_type=diff_type,
                ext=ext,
                dir_prefix=dir_prefix,
            )
            if err:
                _json_response(self, {"error": err}, status=HTTPStatus.BAD_REQUEST)
                return
            _json_response(
                self,
                {
                    "ok": True,
                    "run_id": run_id,
                    "filtered_total": total,
                    "differences": payload or [],
                },
            )
            return

        if parsed.path == "/api/file-diff":
            output_base = Path(query.get("output_dir", self.default_output_base))
            run_id = query.get("run_id", "")
            diff_path = query.get("path", "")
            payload, err = _load_file_diff(output_base=output_base, run_id=run_id, virtual_path=diff_path)
            if err:
                _json_response(self, {"error": err}, status=HTTPStatus.BAD_REQUEST)
                return
            _json_response(self, {"ok": True, "run_id": run_id, "diff": payload or {}})
            return

        _json_response(self, {"error": "not found"}, status=HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path not in {"/api/compare", "/api/batch-compare"}:
            _json_response(self, {"error": "not found"}, status=HTTPStatus.NOT_FOUND)
            return

        payload, err = _parse_post_json(self)
        if err:
            _json_response(self, {"error": err}, status=HTTPStatus.BAD_REQUEST)
            return

        output_dir = str(payload.get("output_dir", "")).strip()
        extract_archives = bool(payload.get("extract_archives", True))
        output_base = Path(output_dir) if output_dir else Path(self.default_output_base)
        output_base.mkdir(parents=True, exist_ok=True)
        path_keyword = str(payload.get("path_keyword", "") or "")
        include_extensions = _to_list(payload.get("include_extensions"))
        include_prefixes = _to_list(payload.get("include_prefixes"))
        exclude_prefixes = _to_list(payload.get("exclude_prefixes"))
        include_globs = _to_list(payload.get("include_globs"))
        exclude_globs = _to_list(payload.get("exclude_globs"))
        include_dirs = _to_list(payload.get("include_dirs"))
        exclude_dirs = _to_list(payload.get("exclude_dirs"))
        max_structured_diffs = _parse_limit(payload.get("max_structured_diffs", 30000), default=30000, minimum=200, maximum=200000)

        try:
            if parsed.path == "/api/batch-compare":
                sample_root_dir = str(payload.get("sample_root_dir", "")).strip()
                if not sample_root_dir:
                    _json_response(self, {"error": "sample_root_dir is required"}, status=HTTPStatus.BAD_REQUEST)
                    return
                max_workers = int(payload.get("max_workers", 1) or 1)
                max_workers = max(1, min(4, max_workers))

                batch_run_id = "batch_" + dt.datetime.now().strftime("%Y%m%d_%H%M%S")
                batch_output = output_base / batch_run_id
                batch_output.mkdir(parents=True, exist_ok=True)

                _update_progress("batch_sample", f"批量比对: {Path(sample_root_dir).name}", 0, 0)
                try:
                    report = compare_samples_in_root(
                        sample_root_dir=sample_root_dir,
                        output_dir=str(batch_output),
                        extract_archives=extract_archives,
                        path_keyword=path_keyword,
                        include_extensions=include_extensions,
                        include_prefixes=include_prefixes,
                        exclude_prefixes=exclude_prefixes,
                        include_globs=include_globs,
                        exclude_globs=exclude_globs,
                        include_dirs=include_dirs,
                        exclude_dirs=exclude_dirs,
                        progress_callback=_update_progress,
                        max_structured_diffs=max_structured_diffs,
                        max_workers=max_workers,
                    )
                finally:
                    _reset_progress()
                # Clear cached file items for this batch so subsequent requests load fresh data.
                cache_key = f"{output_base.resolve()}/{batch_run_id}"
                _batch_file_items_cache.pop(cache_key, None)

                _json_response(
                    self,
                    {
                        "ok": True,
                        "batch_run_id": batch_run_id,
                        "summary": report.get("summary", {}),
                        "samples": report.get("samples", []),
                        "batch_summary_html": report.get("output", {}).get("batch_summary_html", ""),
                        "batch_summary_json": report.get("output", {}).get("batch_summary_json", ""),
                    },
                )
                return

            a_dir = str(payload.get("a_dir", "")).strip()
            b_dir = str(payload.get("b_dir", "")).strip()
            if not a_dir or not b_dir:
                _json_response(self, {"error": "a_dir and b_dir are required"}, status=HTTPStatus.BAD_REQUEST)
                return

            run_name = "run_" + dt.datetime.now().strftime("%Y%m%d_%H%M%S")
            run_output = output_base / run_name
            run_output.mkdir(parents=True, exist_ok=True)

            _update_progress("scanning", f"扫描目录 A: {Path(a_dir).name or 'A'}", 0, 0)
            try:
                report = compare_directories(
                    a_dir=a_dir,
                    b_dir=b_dir,
                    output_dir=str(run_output),
                    extract_archives=extract_archives,
                    path_keyword=path_keyword,
                    include_extensions=include_extensions,
                    include_prefixes=include_prefixes,
                    exclude_prefixes=exclude_prefixes,
                    include_globs=include_globs,
                    exclude_globs=exclude_globs,
                    include_dirs=include_dirs,
                    exclude_dirs=exclude_dirs,
                    progress_callback=_update_progress,
                    max_structured_diffs=max_structured_diffs,
                )
            finally:
                _reset_progress()
            differences = report.get("differences", [])
            preview = [_to_file_preview(x) for x in _report_file_items(report)[:500]]
            _json_response(
                self,
                {
                    "ok": True,
                    "run_id": run_name,
                    "summary": report.get("summary", {}),
                    "analytics": report.get("analytics", {}),
                    "different_total": len(differences),
                    "differences_preview": preview,
                    "report_json": report.get("output", {}).get("report_json"),
                    "final_json": report.get("output", {}).get("final_json"),
                    "report_markdown": report.get("output", {}).get("report_markdown"),
                    "report_html": report.get("output", {}).get("report_html"),
                    "report_trace_csv": report.get("output", {}).get("report_trace_csv"),
                },
            )
        except Exception as exc:
            _json_response(self, {"error": str(exc)}, status=HTTPStatus.INTERNAL_SERVER_ERROR)

    def _query_to_dict(self, query_text: str) -> Dict[str, str]:
        result: Dict[str, str] = {}
        parsed = parse_qs(query_text or "", keep_blank_values=True)
        for key, values in parsed.items():
            result[key] = values[0] if values else ""
        return result

    def log_message(self, format: str, *args: Any) -> None:
        # Re-enable built-in HTTP access logs (method/path/status/latency).
        super().log_message(format, *args)


def run_server(
    host: str,
    port: int,
    default_a: str,
    default_b: str,
    output_base: str,
    default_sample_root: str = str(AB_COMPARE_DEFAULT_SAMPLE_ROOT),
) -> None:
    CompareHandler.default_a = default_a
    CompareHandler.default_b = default_b
    CompareHandler.default_output_base = output_base
    CompareHandler.default_sample_root = default_sample_root

    server = ThreadingHTTPServer((host, port), CompareHandler)
    print(f"Server started at http://{host}:{port}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()




