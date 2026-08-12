#from __future__ import annotations

import datetime as dt
import difflib
import fnmatch
import hashlib
import html as html_lib
import json
import re
import tempfile
import threading
import time
import zipfile
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from .reporter import write_reports
from .scanner import FileEntry, scan_directory
from .structured_compare import STRUCTURED_EXTENSIONS, deep_diff, parse_structured_file
from .archive_utils import detect_archive_kind

try:
    from .docx_reporter import to_batch_docx as _docx_to_batch_docx

    _HAS_BATCH_DOCX = True
except ImportError:
    _HAS_BATCH_DOCX = False

try:
    from .excel_reporter import to_batch_excel as _excel_to_batch_excel

    _HAS_BATCH_EXCEL = True
except ImportError:
    _HAS_BATCH_EXCEL = False


def _normalize_extensions(values: Optional[Sequence[str]]) -> Set[str]:
    result: Set[str] = set()
    for raw in values or []:
        value = str(raw).strip().lower()
        if not value:
            continue
        if not value.startswith("."):
            value = "." + value
        result.add(value)
    return result


def _normalize_patterns(values: Optional[Sequence[str]]) -> List[str]:
    items: List[str] = []
    for raw in values or []:
        value = str(raw).strip()
        if value:
            items.append(value.replace("\\", "/"))
    return items


def _normalize_dirs(values: Optional[Sequence[str]]) -> List[str]:
    items: List[str] = []
    for raw in values or []:
        value = str(raw).strip().replace("\\", "/").strip("/")
        if value:
            items.append(value.lower())
    return items


def _normalize_prefixes(values: Optional[Sequence[str]]) -> List[str]:
    items: List[str] = []
    for raw in values or []:
        value = str(raw).strip().lower()
        if value:
            items.append(value)
    return items


def _path_in_dirs(path_lower: str, dirs: List[str]) -> bool:
    if not dirs:
        return True
    for d in dirs:
        if path_lower == d:
            return True
        if path_lower.startswith(d + "/"):
            return True
        if path_lower.startswith(d + "!/"):
            return True
    return False


def _path_match(
    virtual_path: str,
    include_globs: List[str],
    exclude_globs: List[str],
    include_exts: Set[str],
    path_keyword: str,
    include_dirs: List[str],
    exclude_dirs: List[str],
    include_prefixes: List[str],
    exclude_prefixes: List[str],
) -> bool:
    path_norm = virtual_path.replace("\\", "/")
    lower_path = path_norm.lower()
    base_name = lower_path.split("/")[-1] if lower_path else ""

    if include_dirs and not _path_in_dirs(lower_path, include_dirs):
        return False

    if exclude_dirs and _path_in_dirs(lower_path, exclude_dirs):
        return False

    if path_keyword and path_keyword not in lower_path:
        return False

    if include_prefixes:
        if not any(base_name.startswith(pref) for pref in include_prefixes):
            return False

    if exclude_prefixes:
        if any(base_name.startswith(pref) for pref in exclude_prefixes):
            return False

    if include_exts:
        suffix = Path(path_norm).suffix.lower()
        if suffix not in include_exts:
            return False

    if include_globs:
        matched = any(fnmatch.fnmatch(lower_path, pattern.lower()) for pattern in include_globs)
        if not matched:
            return False

    if exclude_globs:
        blocked = any(fnmatch.fnmatch(lower_path, pattern.lower()) for pattern in exclude_globs)
        if blocked:
            return False

    return True


def _sha256(path: Path, cache: Dict[str, str]) -> str:
    key = str(path.resolve())
    if key in cache:
        return cache[key]
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            block = f.read(1024 * 1024)
            if not block:
                break
            digest.update(block)
    value = digest.hexdigest()
    cache[key] = value
    return value


def _text_content_hash(text: str) -> str:
    normalized = " ".join(str(text or "").split())
    return hashlib.sha256(normalized.encode("utf-8", errors="replace")).hexdigest()


def _read_sample(path: Path, size: int = 4096) -> bytes:
    with open(path, "rb") as f:
        return f.read(size)


def _is_probably_text(sample: bytes) -> bool:
    if not sample:
        return True
    if b"\x00" in sample:
        return False
    non_ascii = 0
    for b in sample:
        if b < 9 or (13 < b < 32):
            non_ascii += 1
    return (non_ascii / len(sample)) < 0.2


def _read_text(path: Path) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    encodings = ["utf-8-sig", "utf-8", "gb18030", "utf-16", "latin-1"]
    for enc in encodings:
        try:
            return path.read_text(encoding=enc), enc, None
        except UnicodeDecodeError:
            continue
        except Exception as exc:
            return None, None, str(exc)
    return None, None, "cannot decode as text"


def _truncate_text(value: str, max_chars: int) -> Tuple[str, bool]:
    text = str(value)
    if len(text) <= max_chars:
        return text, False
    return text[:max_chars] + "\n... (truncated)", True


def _pretty_structured_content(value: Any, parser: str, max_chars: int = 90000) -> Dict[str, Any]:
    def _render_json_with_path_lines(obj: Any) -> Tuple[str, Dict[str, int]]:
        lines: List[str] = []
        path_lines: Dict[str, int] = {}

        def _json_scalar(v: Any) -> str:
            return json.dumps(v, ensure_ascii=False)

        def _append_value(val: Any, level: int, path: str, trailing_comma: bool) -> None:
            indent = "  " * level
            if isinstance(val, dict):
                if not val:
                    lines.append(indent + "{}" + ("," if trailing_comma else ""))
                    path_lines[path] = len(lines)
                    return
                lines.append(indent + "{")
                items = list(val.items())
                for idx, (k, v) in enumerate(items):
                    is_last = idx == len(items) - 1
                    key_text = json.dumps(str(k), ensure_ascii=False)
                    child_path = f"{path}.{k}" if path else f"$.{k}"
                    entry_indent = "  " * (level + 1)
                    path_lines[child_path] = len(lines) + 1
                    if isinstance(v, dict):
                        if not v:
                            lines.append(f"{entry_indent}{key_text}: {{}}" + ("," if not is_last else ""))
                            continue
                        lines.append(f"{entry_indent}{key_text}: {{")
                        sub_items = list(v.items())
                        for s_idx, (s_k, s_v) in enumerate(sub_items):
                            _append_dict_entry(
                                level=level + 2,
                                key=s_k,
                                value=s_v,
                                path=f"{child_path}.{s_k}",
                                trailing_comma=s_idx != len(sub_items) - 1,
                            )
                        lines.append(f"{entry_indent}}}" + ("," if not is_last else ""))
                        continue
                    if isinstance(v, list):
                        _append_list_entry(
                            level=level + 1,
                            key_text=key_text,
                            values=v,
                            path=child_path,
                            trailing_comma=not is_last,
                        )
                        continue
                    lines.append(
                        f"{entry_indent}{key_text}: {_json_scalar(v)}" + ("," if not is_last else "")
                    )
                lines.append(indent + "}" + ("," if trailing_comma else ""))
                path_lines[path] = path_lines.get(path, 1)
                return
            if isinstance(val, list):
                if not val:
                    lines.append(indent + "[]" + ("," if trailing_comma else ""))
                    path_lines[path] = len(lines)
                    return
                lines.append(indent + "[")
                for idx, item in enumerate(val):
                    child_path = f"{path}[{idx}]"
                    path_lines[child_path] = len(lines) + 1
                    _append_value(item, level + 1, child_path, trailing_comma=idx != len(val) - 1)
                lines.append(indent + "]" + ("," if trailing_comma else ""))
                path_lines[path] = path_lines.get(path, 1)
                return
            lines.append(indent + _json_scalar(val) + ("," if trailing_comma else ""))
            path_lines[path] = len(lines)

        def _append_dict_entry(level: int, key: Any, value: Any, path: str, trailing_comma: bool) -> None:
            indent = "  " * level
            key_text = json.dumps(str(key), ensure_ascii=False)
            path_lines[path] = len(lines) + 1
            if isinstance(value, dict):
                if not value:
                    lines.append(f"{indent}{key_text}: {{}}" + ("," if trailing_comma else ""))
                    return
                lines.append(f"{indent}{key_text}: {{")
                items = list(value.items())
                for idx, (k, v) in enumerate(items):
                    _append_dict_entry(
                        level=level + 1,
                        key=k,
                        value=v,
                        path=f"{path}.{k}",
                        trailing_comma=idx != len(items) - 1,
                    )
                lines.append(f"{indent}}}" + ("," if trailing_comma else ""))
                return
            if isinstance(value, list):
                _append_list_entry(level=level, key_text=key_text, values=value, path=path, trailing_comma=trailing_comma)
                return
            lines.append(f"{indent}{key_text}: {_json_scalar(value)}" + ("," if trailing_comma else ""))

        def _append_list_entry(level: int, key_text: str, values: List[Any], path: str, trailing_comma: bool) -> None:
            indent = "  " * level
            if not values:
                lines.append(f"{indent}{key_text}: []" + ("," if trailing_comma else ""))
                path_lines[path] = len(lines)
                return
            lines.append(f"{indent}{key_text}: [")
            for idx, item in enumerate(values):
                child_path = f"{path}[{idx}]"
                path_lines[child_path] = len(lines) + 1
                _append_value(item, level + 1, child_path, trailing_comma=idx != len(values) - 1)
            lines.append(f"{indent}]" + ("," if trailing_comma else ""))

        _append_value(obj, level=0, path="$", trailing_comma=False)
        return "\n".join(lines), path_lines

    parser_name = str(parser or "").lower()
    if parser_name in {"json", "yaml", "yml", "toml"} or isinstance(value, (dict, list)):
        raw_text, line_map = _render_json_with_path_lines(value)
    else:
        raw_text = str(value)
        line_map = {}
    preview, truncated = _truncate_text(raw_text, max_chars=max_chars)
    return {
        "parser": parser_name or "unknown",
        "content": preview,
        "truncated": truncated,
        "char_count": len(raw_text),
        "line_map": line_map,
    }


def _raw_text_preview(path: Path, max_chars: int = 12000) -> Dict[str, Any]:
    text, encoding, err = _read_text(path)
    if err:
        sample = _read_sample(path, size=2048)
        fallback = sample.decode("latin-1", errors="replace")
        preview, truncated = _truncate_text(fallback, max_chars=max_chars)
        return {
            "content": preview,
            "encoding": "latin-1",
            "truncated": truncated,
            "error": err,
        }
    preview, truncated = _truncate_text(text or "", max_chars=max_chars)
    return {
        "content": preview,
        "encoding": encoding or "unknown",
        "truncated": truncated,
        "error": None,
    }


def _extract_printable_strings(data: bytes, max_items: int = 240) -> List[str]:
    chunks = re.findall(rb"[\x20-\x7e]{4,}", data)
    items: List[str] = []
    for raw in chunks[:max_items]:
        try:
            text = raw.decode("utf-8", errors="ignore")
        except Exception:
            text = raw.decode("latin-1", errors="ignore")
        value = text.strip()
        if not value:
            continue
        if value.lower().startswith(("obj", "endobj", "stream", "endstream")):
            continue
        items.append(value)
    return items


def _pdf_unescape_literal_string(text: str) -> str:
    out: List[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch != "\\":
            out.append(ch)
            i += 1
            continue
        i += 1
        if i >= n:
            break
        esc = text[i]
        i += 1
        if esc == "n":
            out.append("\n")
        elif esc == "r":
            out.append("\r")
        elif esc == "t":
            out.append("\t")
        elif esc == "b":
            out.append("\b")
        elif esc == "f":
            out.append("\f")
        elif esc in {"\\", "(", ")"}:
            out.append(esc)
        elif esc in {"\n", "\r"}:
            # PDF line continuation after backslash.
            if esc == "\r" and i < n and text[i] == "\n":
                i += 1
        elif esc.isdigit() and esc < "8":
            oct_digits = esc
            for _ in range(2):
                if i < n and text[i].isdigit() and text[i] < "8":
                    oct_digits += text[i]
                    i += 1
                else:
                    break
            try:
                out.append(chr(int(oct_digits, 8)))
            except Exception:
                out.append(oct_digits)
        else:
            out.append(esc)
    return "".join(out)


def _pdf_decode_hex_token(hex_text: str) -> str:
    cleaned = "".join(ch for ch in str(hex_text or "") if ch in "0123456789abcdefABCDEF")
    if not cleaned:
        return ""
    if len(cleaned) % 2 == 1:
        cleaned += "0"
    try:
        raw = bytes.fromhex(cleaned)
    except Exception:
        return ""
    if not raw:
        return ""
    # Prefer UTF-16-BE for CJK if data looks like 2-byte text.
    if raw.startswith(b"\xfe\xff") and len(raw) >= 4:
        try:
            return raw[2:].decode("utf-16-be", errors="ignore")
        except Exception:
            pass
    if len(raw) >= 4 and len(raw) % 2 == 0:
        zero_hi = sum(1 for i in range(0, min(len(raw), 64), 2) if raw[i] == 0)
        if zero_hi >= 8:
            try:
                return raw.decode("utf-16-be", errors="ignore")
            except Exception:
                pass
    for enc in ("utf-8", "gb18030", "latin-1"):
        try:
            text = raw.decode(enc, errors="ignore")
            if text:
                return text
        except Exception:
            continue
    return ""


def _pdf_normalize_text(text: str) -> str:
    return " ".join(str(text or "").replace("\r", " ").replace("\n", " ").split()).strip()


def _pdf_text_readability(text: str) -> float:
    raw = str(text or "")
    if not raw:
        return 0.0
    total = 0
    good = 0
    for ch in raw:
        if ch.isspace():
            continue
        total += 1
        code = ord(ch)
        if ("0" <= ch <= "9") or ("A" <= ch <= "Z") or ("a" <= ch <= "z"):
            good += 1
            continue
        if 0x4E00 <= code <= 0x9FFF:  # CJK unified ideographs
            good += 1
            continue
        if 0x3400 <= code <= 0x4DBF:  # CJK Extension A
            good += 1
            continue
        if 0x3000 <= code <= 0x303F:  # CJK symbols/punctuation
            good += 1
            continue
        if ch in ".,:;!?()[]{}<>+-=*/%#@&'\"，。；：？！、（）《》【】“”‘’":
            good += 1
            continue
    if total <= 0:
        return 0.0
    return good / total


def _pdf_is_readable_line(text: str) -> bool:
    line = _pdf_normalize_text(text)
    if not line:
        return False
    score = _pdf_text_readability(line)
    # Avoid showing glyph-encoded garbage like "\x0eÎ..."
    if score < 0.45:
        return False
    # Require at least one letter/number/CJK.
    if not re.search(r"[A-Za-z0-9\u3400-\u9FFF]", line):
        return False
    return True


def _pdf_extract_text_lines_from_stream(stream_data: bytes) -> List[str]:
    text = stream_data.decode("latin-1", errors="ignore")
    if not text:
        return []
    lines: List[str] = []
    for block in re.finditer(r"BT(.*?)ET", text, flags=re.S):
        body = block.group(1)
        chunk_parts: List[str] = []
        for m in re.finditer(r"\((?:\\.|[^\\()])*?\)\s*Tj", body, flags=re.S):
            token = m.group(0)
            lit = token[: token.rfind(")") + 1]
            if len(lit) >= 2 and lit[0] == "(" and lit[-1] == ")":
                chunk_parts.append(_pdf_unescape_literal_string(lit[1:-1]))
        for m in re.finditer(r"<([0-9A-Fa-f\s]+)>\s*Tj", body, flags=re.S):
            chunk_parts.append(_pdf_decode_hex_token(m.group(1)))
        for m in re.finditer(r"\[(.*?)\]\s*TJ", body, flags=re.S):
            arr = m.group(1)
            for lit_m in re.finditer(r"\((?:\\.|[^\\()])*?\)", arr, flags=re.S):
                lit = lit_m.group(0)
                if len(lit) >= 2:
                    chunk_parts.append(_pdf_unescape_literal_string(lit[1:-1]))
            for hex_m in re.finditer(r"<([0-9A-Fa-f\s]+)>", arr, flags=re.S):
                chunk_parts.append(_pdf_decode_hex_token(hex_m.group(1)))
        merged = _pdf_normalize_text(" ".join(chunk_parts))
        if _pdf_is_readable_line(merged):
            lines.append(merged)
    return lines


def _pdf_iter_stream_payloads(raw: bytes, max_streams: int = 240) -> List[bytes]:
    payloads: List[bytes] = []
    count = 0
    for m in re.finditer(rb"\d+\s+\d+\s+obj(.*?)endobj", raw, flags=re.S):
        body = m.group(1)
        stream_pos = body.find(b"stream")
        if stream_pos < 0:
            continue
        end_pos = body.find(b"endstream", stream_pos + 6)
        if end_pos < 0:
            continue
        dict_bytes = body[:stream_pos]
        data = body[stream_pos + 6 : end_pos]
        if data.startswith(b"\r\n"):
            data = data[2:]
        elif data.startswith(b"\n") or data.startswith(b"\r"):
            data = data[1:]
        if data.endswith(b"\r\n"):
            data = data[:-2]
        elif data.endswith(b"\n") or data.endswith(b"\r"):
            data = data[:-1]
        if not data:
            continue
        decoded = data
        if b"/FlateDecode" in dict_bytes:
            try:
                decoded = zlib.decompress(data)
            except Exception:
                try:
                    decoded = zlib.decompress(data, -15)
                except Exception:
                    decoded = data
        payloads.append(decoded)
        count += 1
        if count >= max_streams:
            break
    return payloads


def _pdf_stream_text_preview(path: Path, max_chars: int = 24000) -> Dict[str, Any]:
    try:
        raw = path.read_bytes()
    except Exception as exc:
        return {
            "kind": "pdf_text_stream",
            "content": "",
            "truncated": False,
            "error": f"cannot read pdf bytes: {exc}",
            "reliable": False,
        }
    lines: List[str] = []
    for payload in _pdf_iter_stream_payloads(raw):
        lines.extend(_pdf_extract_text_lines_from_stream(payload))
        if len(lines) >= 5000:
            break
    if lines:
        content = "\n".join(lines)
        preview, truncated = _truncate_text(content, max_chars=max_chars)
        quality = _pdf_text_readability(preview)
        reliable = quality >= 0.55
        return {
            "kind": "pdf_text_stream",
            "content": preview,
            "truncated": truncated,
            "error": None if reliable else "PDF文本疑似字形编码流，正文提取质量不足",
            "reliable": reliable,
        }
    # Fallback: only extract readable strings from stream payloads (avoid metadata objects).
    stream_strings: List[str] = []
    for payload in _pdf_iter_stream_payloads(raw, max_streams=120):
        raw_strings = _extract_printable_strings(payload, max_items=30)
        for s in raw_strings:
            if _pdf_is_readable_line(s):
                stream_strings.append(_pdf_normalize_text(s))
        if len(stream_strings) >= 320:
            break
    if stream_strings:
        merged = "\n".join(stream_strings)
        preview, truncated = _truncate_text(merged, max_chars=max_chars)
        return {
            "kind": "pdf_text_fallback",
            "content": preview,
            "truncated": truncated,
            "error": "PDF文本提取为弱模式，可能不完整",
            "reliable": False,
        }
    return {
        "kind": "pdf_text_fallback",
        "content": "",
        "truncated": False,
        "error": "无法提取可读PDF文本（当前环境缺少高质量PDF解析库）",
        "reliable": False,
    }


def _pdf_text_preview_pdfminer(path: Path, max_chars: int = 24000) -> Dict[str, Any]:
    try:
        from pdfminer.high_level import extract_text  # type: ignore
    except Exception as exc:
        return {
            "kind": "pdf_text_pdfminer",
            "content": "",
            "truncated": False,
            "error": f"pdfminer unavailable: {exc}",
            "reliable": False,
        }
    try:
        raw_text = str(extract_text(str(path)) or "")
    except Exception as exc:
        return {
            "kind": "pdf_text_pdfminer",
            "content": "",
            "truncated": False,
            "error": f"pdfminer extract failed: {exc}",
            "reliable": False,
        }
    lines = [_pdf_normalize_text(x) for x in raw_text.splitlines()]
    lines = [x for x in lines if _pdf_is_readable_line(x)]
    if not lines:
        return {
            "kind": "pdf_text_pdfminer",
            "content": "",
            "truncated": False,
            "error": "pdfminer未提取到可读正文",
            "reliable": False,
        }
    content = "\n".join(lines)
    preview, truncated = _truncate_text(content, max_chars=max_chars)
    quality = _pdf_text_readability(preview)
    reliable = quality >= 0.55
    return {
        "kind": "pdf_text_pdfminer",
        "content": preview,
        "truncated": truncated,
        "error": None if reliable else "pdfminer提取质量不足",
        "reliable": reliable,
    }


def _pdf_text_preview(path: Path, max_chars: int = 24000) -> Dict[str, Any]:
    # Prefer pypdf, then pdfminer, then built-in stream parser.
    try:
        from pypdf import PdfReader  # type: ignore

        reader = PdfReader(str(path))
        lines: List[str] = []
        max_pages = min(len(reader.pages), 20)
        for idx in range(max_pages):
            page = reader.pages[idx]
            text = _pdf_normalize_text(page.extract_text() or "")
            if _pdf_is_readable_line(text):
                lines.append(f"[Page {idx + 1}]")
                lines.append(text)
        if lines:
            content = "\n".join(lines)
            preview, truncated = _truncate_text(content, max_chars=max_chars)
            quality = _pdf_text_readability(preview)
            reliable = quality >= 0.55
            if reliable:
                return {
                    "kind": "pdf_text",
                    "content": preview,
                    "truncated": truncated,
                    "error": None,
                    "reliable": True,
                }
        pdfminer_preview = _pdf_text_preview_pdfminer(path, max_chars=max_chars)
        if pdfminer_preview.get("reliable"):
            return pdfminer_preview
        stream_preview = _pdf_stream_text_preview(path, max_chars=max_chars)
        if stream_preview.get("reliable"):
            return stream_preview
        # Return the richer fallback message between pdfminer and stream parser.
        return pdfminer_preview if pdfminer_preview.get("content") else stream_preview
    except Exception:
        pdfminer_preview = _pdf_text_preview_pdfminer(path, max_chars=max_chars)
        if pdfminer_preview.get("reliable"):
            return pdfminer_preview
        stream_preview = _pdf_stream_text_preview(path, max_chars=max_chars)
        if stream_preview.get("reliable"):
            return stream_preview
        return pdfminer_preview if pdfminer_preview.get("content") else stream_preview


def _xlsx_parse_shared_strings(zf: zipfile.ZipFile) -> List[str]:
    name = "xl/sharedStrings.xml"
    if name not in zf.namelist():
        return []
    root = ET.fromstring(zf.read(name))
    ns = {"a": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    values: List[str] = []
    for si in root.findall("a:si", ns):
        parts = [node.text or "" for node in si.findall(".//a:t", ns)]
        values.append("".join(parts))
    return values


def _xlsx_sheet_targets(zf: zipfile.ZipFile) -> List[Tuple[str, str]]:
    ns_main = {"a": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    ns_rel = {"r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
    wb_xml = "xl/workbook.xml"
    rel_xml = "xl/_rels/workbook.xml.rels"
    if wb_xml not in zf.namelist() or rel_xml not in zf.namelist():
        return []

    wb_root = ET.fromstring(zf.read(wb_xml))
    rel_root = ET.fromstring(zf.read(rel_xml))
    rel_map: Dict[str, str] = {}
    for rel in rel_root.findall("{http://schemas.openxmlformats.org/package/2006/relationships}Relationship"):
        rid = rel.attrib.get("Id")
        target = rel.attrib.get("Target", "")
        if rid and target:
            rel_map[rid] = target

    results: List[Tuple[str, str]] = []
    for sheet in wb_root.findall("a:sheets/a:sheet", ns_main):
        name = sheet.attrib.get("name", "Sheet")
        rid = sheet.attrib.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
        if not rid:
            continue
        target = rel_map.get(rid, "")
        if not target:
            continue
        normalized = target.replace("\\", "/")
        if not normalized.startswith("xl/"):
            normalized = "xl/" + normalized.lstrip("/")
        results.append((name, normalized))
    return results


def _col_ref_to_index(cell_ref: str) -> int:
    letters = "".join(ch for ch in str(cell_ref or "") if ch.isalpha()).upper()
    if not letters:
        return 0
    idx = 0
    for ch in letters:
        idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return max(1, idx)


def _xlsx_sheet_preview(
    zf: zipfile.ZipFile,
    sheet_name: str,
    sheet_xml_path: str,
    shared: List[str],
    max_rows: int = 120,
    max_cols: int = 16,
) -> List[str]:
    if sheet_xml_path not in zf.namelist():
        return [f"[{sheet_name}] sheet xml not found: {sheet_xml_path}"]

    ns = {"a": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    root = ET.fromstring(zf.read(sheet_xml_path))
    lines: List[str] = [f"[Sheet] {sheet_name}"]
    rows = root.findall(".//a:sheetData/a:row", ns)

    shown = 0
    for row in rows:
        if shown >= max_rows:
            lines.append("... (row preview truncated)")
            break
        row_no = row.attrib.get("r", str(shown + 1))
        cells: List[str] = []
        for cell in row.findall("a:c", ns):
            ref = cell.attrib.get("r", "")
            col_idx = _col_ref_to_index(ref)
            if col_idx <= 0 or col_idx > max_cols:
                continue
            ctype = cell.attrib.get("t", "")
            value_text = ""
            if ctype == "inlineStr":
                parts = [node.text or "" for node in cell.findall(".//a:t", ns)]
                value_text = "".join(parts)
            else:
                v_node = cell.find("a:v", ns)
                value_text = (v_node.text or "") if v_node is not None else ""
                if ctype == "s":
                    try:
                        sidx = int(value_text)
                        if 0 <= sidx < len(shared):
                            value_text = shared[sidx]
                    except Exception:
                        pass
                elif ctype == "b":
                    value_text = "TRUE" if value_text == "1" else "FALSE"

            cleaned = str(value_text).replace("\r", " ").replace("\n", " ").strip()
            if cleaned:
                cells.append(f"C{col_idx}={cleaned}")
        if cells:
            lines.append(f"R{row_no}: " + " | ".join(cells))
            shown += 1
    if shown == 0:
        lines.append("(no non-empty cells in preview range)")
    return lines


def _xlsx_cell_text(cell: Any, ns: Dict[str, str], shared: List[str]) -> str:
    ctype = cell.attrib.get("t", "")
    value_text = ""
    if ctype == "inlineStr":
        parts = [node.text or "" for node in cell.findall(".//a:t", ns)]
        value_text = "".join(parts)
    else:
        v_node = cell.find("a:v", ns)
        value_text = (v_node.text or "") if v_node is not None else ""
        if ctype == "s":
            try:
                sidx = int(value_text)
                if 0 <= sidx < len(shared):
                    value_text = shared[sidx]
            except Exception:
                pass
        elif ctype == "b":
            value_text = "TRUE" if value_text == "1" else "FALSE"

    # Fallback to formula text when cached value is absent.
    if not value_text:
        f_node = cell.find("a:f", ns)
        if f_node is not None and (f_node.text or ""):
            value_text = "=" + (f_node.text or "")

    return str(value_text).replace("\r", " ").replace("\n", " ").strip()


def _xlsx_content_fingerprint(path: Path, max_chars: int = 28000) -> Dict[str, Any]:
    try:
        with zipfile.ZipFile(path, "r") as zf:
            shared = _xlsx_parse_shared_strings(zf)
            targets = _xlsx_sheet_targets(zf)
            if not targets:
                raise ValueError("xlsx workbook metadata missing")

            ns = {"a": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
            digest = hashlib.sha256()
            preview_lines: List[str] = []
            preview_len = 0
            truncated = False
            non_empty_cells = 0

            def append_preview(line: str) -> None:
                nonlocal preview_len, truncated
                if truncated:
                    return
                extra = len(line) + (1 if preview_lines else 0)
                if preview_len + extra <= max_chars:
                    preview_lines.append(line)
                    preview_len += extra
                    return
                remain = max_chars - preview_len
                if remain > 0:
                    preview_lines.append(line[:remain])
                truncated = True

            for sheet_name, sheet_xml in targets:
                if sheet_xml not in zf.namelist():
                    marker = f"[Sheet] {sheet_name} missing: {sheet_xml}"
                    digest.update((marker + "\n").encode("utf-8", errors="replace"))
                    append_preview(marker)
                    continue

                root = ET.fromstring(zf.read(sheet_xml))
                rows = root.findall(".//a:sheetData/a:row", ns)
                for row in rows:
                    row_no = row.attrib.get("r", "")
                    for pos, cell in enumerate(row.findall("a:c", ns), start=1):
                        ref = cell.attrib.get("r") or (f"R{row_no}C{pos}" if row_no else f"C{pos}")
                        value = _xlsx_cell_text(cell, ns, shared)
                        if not value:
                            continue
                        non_empty_cells += 1
                        line = f"{sheet_name}\t{ref}\t{value}"
                        digest.update((line + "\n").encode("utf-8", errors="replace"))
                        append_preview(line)

            if non_empty_cells == 0:
                marker = "(no non-empty cells)"
                digest.update((marker + "\n").encode("utf-8", errors="replace"))
                append_preview(marker)

            return {
                "kind": "excel_cells_exact",
                "content": "\n".join(preview_lines),
                "truncated": truncated,
                "error": None,
                "content_hash": digest.hexdigest(),
                "sheet_count": len(targets),
                "non_empty_cell_count": non_empty_cells,
            }
    except Exception as exc:
        return {
            "kind": "excel_cells_exact",
            "content": "",
            "truncated": False,
            "error": f"cannot extract xlsx content fingerprint: {exc}",
            "content_hash": "",
            "sheet_count": 0,
            "non_empty_cell_count": 0,
        }


def _xlsx_text_preview(path: Path, max_chars: int = 28000) -> Dict[str, Any]:
    try:
        with zipfile.ZipFile(path, "r") as zf:
            shared = _xlsx_parse_shared_strings(zf)
            targets = _xlsx_sheet_targets(zf)
            if not targets:
                raise ValueError("xlsx workbook metadata missing")
            lines: List[str] = []
            for idx, (sheet_name, sheet_xml) in enumerate(targets[:5], start=1):
                lines.extend(_xlsx_sheet_preview(zf, sheet_name, sheet_xml, shared))
                if idx < min(len(targets), 5):
                    lines.append("")
            content = "\n".join(lines)
            preview, truncated = _truncate_text(content, max_chars=max_chars)
            return {
                "kind": "excel_cells",
                "content": preview,
                "truncated": truncated,
                "error": None,
            }
    except Exception as exc:
        return {
            "kind": "excel_cells",
            "content": "",
            "truncated": False,
            "error": f"cannot extract xlsx cell preview: {exc}",
        }


def _binary_readable_preview(path: Path, max_chars: int = 28000) -> Dict[str, Any]:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return _pdf_text_preview(path, max_chars=max_chars)
    if suffix in {".xlsx", ".xlsm", ".xltx", ".xltm"}:
        return _xlsx_content_fingerprint(path, max_chars=max_chars)

    # Fallback: extract human-readable strings from binary payload.
    try:
        raw = path.read_bytes()
        strings = _extract_printable_strings(raw, max_items=260)
        if strings:
            text = "\n".join(strings)
            preview, truncated = _truncate_text(text, max_chars=max_chars)
            return {
                "kind": "binary_strings",
                "content": preview,
                "truncated": truncated,
                "error": None,
            }
    except Exception as exc:
        return {
            "kind": "binary_strings",
            "content": "",
            "truncated": False,
            "error": str(exc),
        }

    return {
        "kind": "",
        "content": "",
        "truncated": False,
        "error": None,
    }


def _build_text_hunks(
    left_text: str,
    right_text: str,
    context_lines: int = 3,
    max_hunks: int = 120,
    max_lines_per_hunk: int = 240,
) -> Tuple[List[Dict[str, Any]], bool]:
    left_lines = left_text.splitlines()
    right_lines = right_text.splitlines()

    matcher = difflib.SequenceMatcher(a=left_lines, b=right_lines, autojunk=False)
    groups = list(matcher.get_grouped_opcodes(n=context_lines))

    hunks: List[Dict[str, Any]] = []
    hunks_truncated = False

    for group_idx, group in enumerate(groups, start=1):
        if len(hunks) >= max_hunks:
            hunks_truncated = True
            break

        a_start = group[0][1] + 1
        a_end = group[-1][2]
        b_start = group[0][3] + 1
        b_end = group[-1][4]

        rows: List[Dict[str, Any]] = []
        line_truncated = False

        for tag, i1, i2, j1, j2 in group:
            if len(rows) >= max_lines_per_hunk:
                line_truncated = True
                break

            if tag == "equal":
                for offset in range(min(i2 - i1, j2 - j1)):
                    if len(rows) >= max_lines_per_hunk:
                        line_truncated = True
                        break
                    rows.append(
                        {
                            "tag": "context",
                            "left_no": i1 + offset + 1,
                            "right_no": j1 + offset + 1,
                            "left_text": left_lines[i1 + offset],
                            "right_text": right_lines[j1 + offset],
                        }
                    )
                continue

            if tag == "delete":
                for offset in range(i2 - i1):
                    if len(rows) >= max_lines_per_hunk:
                        line_truncated = True
                        break
                    rows.append(
                        {
                            "tag": "delete",
                            "left_no": i1 + offset + 1,
                            "right_no": None,
                            "left_text": left_lines[i1 + offset],
                            "right_text": "",
                        }
                    )
                continue

            if tag == "insert":
                for offset in range(j2 - j1):
                    if len(rows) >= max_lines_per_hunk:
                        line_truncated = True
                        break
                    rows.append(
                        {
                            "tag": "insert",
                            "left_no": None,
                            "right_no": j1 + offset + 1,
                            "left_text": "",
                            "right_text": right_lines[j1 + offset],
                        }
                    )
                continue

            if tag == "replace":
                left_count = i2 - i1
                right_count = j2 - j1
                pair_count = max(left_count, right_count)
                for offset in range(pair_count):
                    if len(rows) >= max_lines_per_hunk:
                        line_truncated = True
                        break
                    has_left = offset < left_count
                    has_right = offset < right_count
                    left_no = i1 + offset + 1 if has_left else None
                    right_no = j1 + offset + 1 if has_right else None
                    left_value = left_lines[i1 + offset] if has_left else ""
                    right_value = right_lines[j1 + offset] if has_right else ""
                    row_tag = "replace" if has_left and has_right else ("delete" if has_left else "insert")
                    rows.append(
                        {
                            "tag": row_tag,
                            "left_no": left_no,
                            "right_no": right_no,
                            "left_text": left_value,
                            "right_text": right_value,
                        }
                    )

        first_change_left = None
        first_change_right = None
        for row in rows:
            if row["tag"] == "context":
                continue
            first_change_left = row["left_no"] if row["left_no"] is not None else first_change_left
            first_change_right = row["right_no"] if row["right_no"] is not None else first_change_right
            if first_change_left is not None or first_change_right is not None:
                break

        hunks.append(
            {
                "index": group_idx,
                "old_start": a_start,
                "old_end": a_end,
                "new_start": b_start,
                "new_end": b_end,
                "line_count": len(rows),
                "line_truncated": line_truncated,
                "first_change_left_line": first_change_left,
                "first_change_right_line": first_change_right,
                "rows": rows,
            }
        )

    return hunks, hunks_truncated


def _preview_from_hunks(hunks: List[Dict[str, Any]], max_lines: int = 24) -> List[str]:
    preview: List[str] = []
    if not hunks:
        return preview

    first_hunk = hunks[0]
    preview.append(
        "@@ "
        + f"A:{first_hunk.get('old_start')}-{first_hunk.get('old_end')} "
        + f"B:{first_hunk.get('new_start')}-{first_hunk.get('new_end')} @@"
    )

    for row in first_hunk.get("rows", []):
        tag = row.get("tag")
        if tag == "context":
            continue
        if len(preview) >= max_lines:
            preview.append("... (preview truncated)")
            break

        if tag == "delete":
            preview.append(f"-[{row.get('left_no')}] {row.get('left_text')}")
        elif tag == "insert":
            preview.append(f"+[{row.get('right_no')}] {row.get('right_text')}")
        else:
            preview.append(f"~[{row.get('left_no')}|{row.get('right_no')}] {row.get('left_text')} -> {row.get('right_text')}")

    return preview


def _max_line_length(text: str) -> int:
    lines = text.splitlines()
    if not lines:
        return len(text)
    return max(len(line) for line in lines)


def _looks_like_html_or_markup(text: str) -> bool:
    head = str(text or "").lstrip().lower()[:512]
    if not head:
        return False
    if any(tag in head for tag in ("<html", "<style", "<table", "<body", "<div", "<span", "<tr", "<td")):
        return True
    return bool(re.search(r"<[a-zA-Z][^>]{0,120}>", head))


def _segment_html_like_text(text: str, max_lines: int = 18000) -> str:
    raw = str(text or "").replace("\r\n", "\n").replace("\r", "\n")
    if not raw:
        return raw

    # Split tags and content, then split long CSS/text content by delimiters.
    parts = re.split(r"(<[^>]+>)", raw)
    lines: List[str] = []

    def _append_line(value: str) -> None:
        item = value.strip()
        if item:
            lines.append(item)

    for part in parts:
        if not part:
            continue
        if part.startswith("<") and part.endswith(">"):
            _append_line(part)
            continue

        segment = part
        segment = re.sub(r"\s+", " ", segment)
        segment = segment.replace("}\t", "}\n").replace("} ", "}\n")
        segment = segment.replace("{ ", "{\n")
        segment = re.sub(r";\s*", ";\n", segment)
        segment = re.sub(r"\s*:\s*", ": ", segment)
        segment = re.sub(r"\s*,\s*", ", ", segment)
        for row in segment.split("\n"):
            _append_line(row)

    if len(lines) > max_lines:
        keep = max(400, max_lines - 1)
        truncated = lines[:keep]
        truncated.append("... (segmented lines truncated)")
        return "\n".join(truncated)
    return "\n".join(lines)


def _prepare_text_for_diff(left_text: str, right_text: str) -> Tuple[str, str, str, Optional[str]]:
    left_raw = str(left_text or "")
    right_raw = str(right_text or "")

    left_like_html = _looks_like_html_or_markup(left_raw)
    right_like_html = _looks_like_html_or_markup(right_raw)
    long_single_line = (
        (_max_line_length(left_raw) > 1500 or _max_line_length(right_raw) > 1500)
        and (left_raw.count("\n") <= 2 and right_raw.count("\n") <= 2)
    )

    if left_like_html and right_like_html and long_single_line:
        return (
            _segment_html_like_text(left_raw),
            _segment_html_like_text(right_raw),
            "segmented_html",
            "HTML/CSS长行已分块后再比对，定位行号为分块片段号。",
        )

    return left_raw, right_raw, "line", None


def _parse_css_blocks_from_segmented_text(text: str) -> List[Dict[str, Any]]:
    lines = str(text or "").splitlines()
    selector_re = re.compile(r"^\s*([.#][\w\-]+)\s*\{\s*$")
    prop_re = re.compile(r"^\s*([a-zA-Z\-]+)\s*:\s*(.*?)\s*;\s*$")
    blocks: List[Dict[str, Any]] = []

    i = 0
    while i < len(lines):
        line = lines[i]
        m = selector_re.match(line)
        if not m:
            i += 1
            continue

        selector = m.group(1).strip()
        selector_line_no = i + 1
        j = i + 1
        close_line_no: Optional[int] = None
        order: List[str] = []
        props: Dict[str, Dict[str, Any]] = {}

        while j < len(lines):
            raw = lines[j]
            stripped = raw.strip()
            if stripped == "}":
                close_line_no = j + 1
                break

            pm = prop_re.match(raw)
            if pm:
                key_raw = pm.group(1).strip()
                key_norm = key_raw.lower()
                value = pm.group(2).strip()
                if key_norm not in props:
                    order.append(key_norm)
                props[key_norm] = {
                    "key": key_raw,
                    "value": value,
                    "line_no": j + 1,
                    "text": f"{key_raw}: {value};",
                }
            j += 1

        if close_line_no is None:
            i += 1
            continue

        blocks.append(
            {
                "selector": selector,
                "selector_line_no": selector_line_no,
                "close_line_no": close_line_no,
                "order": order,
                "props": props,
            }
        )
        i = j + 1

    return blocks


def _build_css_selector_hunks(
    left_text: str,
    right_text: str,
    max_hunks: int = 120,
    max_rows_per_hunk: int = 280,
) -> Tuple[List[Dict[str, Any]], bool]:
    left_blocks = _parse_css_blocks_from_segmented_text(left_text)
    right_blocks = _parse_css_blocks_from_segmented_text(right_text)
    if not left_blocks or not right_blocks:
        return [], False

    left_map: Dict[str, Dict[str, Any]] = {}
    right_map: Dict[str, Dict[str, Any]] = {}
    selector_order: List[str] = []

    for blk in left_blocks:
        sel = str(blk.get("selector") or "")
        if not sel:
            continue
        if sel not in left_map:
            left_map[sel] = blk
            selector_order.append(sel)
    for blk in right_blocks:
        sel = str(blk.get("selector") or "")
        if not sel:
            continue
        if sel not in right_map:
            right_map[sel] = blk
        if sel not in selector_order:
            selector_order.append(sel)

    hunks: List[Dict[str, Any]] = []
    hunks_truncated = False

    for sel in selector_order:
        if len(hunks) >= max_hunks:
            hunks_truncated = True
            break

        left_blk = left_map.get(sel)
        right_blk = right_map.get(sel)
        rows: List[Dict[str, Any]] = []
        row_truncated = False

        def append_row(tag: str, left_no: Optional[int], right_no: Optional[int], left_txt: str, right_txt: str) -> None:
            nonlocal row_truncated
            if len(rows) >= max_rows_per_hunk:
                row_truncated = True
                return
            rows.append(
                {
                    "tag": tag,
                    "left_no": left_no,
                    "right_no": right_no,
                    "left_text": left_txt,
                    "right_text": right_txt,
                }
            )

        if left_blk and right_blk:
            append_row(
                "context",
                left_blk.get("selector_line_no"),
                right_blk.get("selector_line_no"),
                f"{sel} {{",
                f"{sel} {{",
            )
            left_props = left_blk.get("props") or {}
            right_props = right_blk.get("props") or {}
            left_order = list(left_blk.get("order") or [])
            right_order = list(right_blk.get("order") or [])
            key_order = left_order + [k for k in right_order if k not in left_order]

            for key in key_order:
                lp = left_props.get(key)
                rp = right_props.get(key)
                if lp and rp:
                    if str(lp.get("value")) == str(rp.get("value")):
                        append_row("context", lp.get("line_no"), rp.get("line_no"), str(lp.get("text") or ""), str(rp.get("text") or ""))
                    else:
                        append_row("replace", lp.get("line_no"), rp.get("line_no"), str(lp.get("text") or ""), str(rp.get("text") or ""))
                elif lp:
                    append_row("delete", lp.get("line_no"), None, str(lp.get("text") or ""), "")
                elif rp:
                    append_row("insert", None, rp.get("line_no"), "", str(rp.get("text") or ""))

            append_row(
                "context",
                left_blk.get("close_line_no"),
                right_blk.get("close_line_no"),
                "}",
                "}",
            )
        elif left_blk:
            append_row("delete", left_blk.get("selector_line_no"), None, f"{sel} {{", "")
            for key in list(left_blk.get("order") or []):
                lp = (left_blk.get("props") or {}).get(key)
                if lp:
                    append_row("delete", lp.get("line_no"), None, str(lp.get("text") or ""), "")
            append_row("delete", left_blk.get("close_line_no"), None, "}", "")
        elif right_blk:
            append_row("insert", None, right_blk.get("selector_line_no"), "", f"{sel} {{")
            for key in list(right_blk.get("order") or []):
                rp = (right_blk.get("props") or {}).get(key)
                if rp:
                    append_row("insert", None, rp.get("line_no"), "", str(rp.get("text") or ""))
            append_row("insert", None, right_blk.get("close_line_no"), "", "}")

        has_change = any(r.get("tag") != "context" for r in rows)
        if not has_change:
            continue

        left_lines = [int(r["left_no"]) for r in rows if isinstance(r.get("left_no"), int)]
        right_lines = [int(r["right_no"]) for r in rows if isinstance(r.get("right_no"), int)]
        old_start = min(left_lines) if left_lines else 1
        old_end = max(left_lines) if left_lines else old_start
        new_start = min(right_lines) if right_lines else 1
        new_end = max(right_lines) if right_lines else new_start

        first_change_left = None
        first_change_right = None
        for row in rows:
            if row.get("tag") == "context":
                continue
            first_change_left = row.get("left_no") if row.get("left_no") is not None else first_change_left
            first_change_right = row.get("right_no") if row.get("right_no") is not None else first_change_right
            if first_change_left is not None or first_change_right is not None:
                break

        hunks.append(
            {
                "index": len(hunks) + 1,
                "old_start": old_start,
                "old_end": old_end,
                "new_start": new_start,
                "new_end": new_end,
                "line_count": len(rows),
                "line_truncated": row_truncated,
                "first_change_left_line": first_change_left,
                "first_change_right_line": first_change_right,
                "rows": rows,
            }
        )

    return hunks, hunks_truncated


def _build_text_difference_payload(
    base: Dict[str, Any],
    virtual_path: str,
    left_text: str,
    right_text: str,
    left_enc: Optional[str],
    right_enc: Optional[str],
    max_text_diff_lines: int,
    source_kind: str = "text",
) -> Dict[str, Any]:
    left_diff_text, right_diff_text, diff_mode, diff_note = _prepare_text_for_diff(
        left_text=left_text,
        right_text=right_text,
    )
    if diff_mode == "segmented_html":
        hunks, hunks_truncated = _build_css_selector_hunks(
            left_text=left_diff_text,
            right_text=right_diff_text,
            max_hunks=120,
            max_rows_per_hunk=max(80, max_text_diff_lines * 2),
        )
        if not hunks:
            hunks, hunks_truncated = _build_text_hunks(
                left_text=left_diff_text,
                right_text=right_diff_text,
                context_lines=3,
                max_hunks=120,
                max_lines_per_hunk=max(60, max_text_diff_lines),
            )
        else:
            if diff_note:
                diff_note = diff_note + " 已启用按CSS选择器对齐（避免跨节点错位）。"
            else:
                diff_note = "已启用按CSS选择器对齐（避免跨节点错位）。"
    else:
        hunks, hunks_truncated = _build_text_hunks(
            left_text=left_diff_text,
            right_text=right_diff_text,
            context_lines=3,
            max_hunks=120,
            max_lines_per_hunk=max(60, max_text_diff_lines),
        )
    preview = _preview_from_hunks(hunks=hunks, max_lines=max_text_diff_lines)

    first_left = None
    first_right = None
    for h in hunks:
        for row in h.get("rows", []):
            if row.get("tag") == "context":
                continue
            first_left = row.get("left_no")
            first_right = row.get("right_no")
            break
        if first_left is not None or first_right is not None:
            break

    locator = f"{virtual_path}:A{first_left or '-'}:B{first_right or '-'}"
    payload = {
        **base,
        "type": "text_difference",
        "left_encoding": left_enc,
        "right_encoding": right_enc,
        "hunk_count": len(hunks),
        "hunks_truncated": hunks_truncated,
        "hunks": hunks,
        "first_change_left_line": first_left,
        "first_change_right_line": first_right,
        "diff_preview": preview,
        "quick_locator": locator,
        "text_diff_mode": diff_mode,
    }
    if diff_note:
        payload["text_diff_note"] = diff_note
    if diff_mode == "segmented_html":
        left_preview, left_truncated = _truncate_text(left_diff_text, max_chars=180000)
        right_preview, right_truncated = _truncate_text(right_diff_text, max_chars=180000)
        payload["left_segmented_preview"] = left_preview
        payload["right_segmented_preview"] = right_preview
        payload["segmented_preview_truncated"] = bool(left_truncated or right_truncated)
        payload["left_segmented_line_count"] = len(left_diff_text.splitlines())
        payload["right_segmented_line_count"] = len(right_diff_text.splitlines())
    if source_kind != "text":
        payload["text_fallback_source"] = source_kind
        left_preview_text, left_preview_trunc = _truncate_text(left_diff_text, max_chars=180000)
        right_preview_text, right_preview_trunc = _truncate_text(right_diff_text, max_chars=180000)
        payload["left_text_preview"] = left_preview_text
        payload["right_text_preview"] = right_preview_text
        payload["text_preview_truncated"] = bool(left_preview_trunc or right_preview_trunc)
    return payload


def _first_diff_offset(left_path: Path, right_path: Path, chunk_size: int = 8192) -> Optional[int]:
    offset = 0
    with open(left_path, "rb") as fa, open(right_path, "rb") as fb:
        while True:
            ba = fa.read(chunk_size)
            bb = fb.read(chunk_size)
            if not ba and not bb:
                return None

            max_len = max(len(ba), len(bb))
            for idx in range(max_len):
                av = ba[idx] if idx < len(ba) else None
                bv = bb[idx] if idx < len(bb) else None
                if av != bv:
                    return offset + idx
            offset += max_len


def _hex_ascii(data: bytes) -> Tuple[str, str]:
    hex_text = " ".join(f"{b:02x}" for b in data)
    ascii_text = "".join(chr(b) if 32 <= b <= 126 else "." for b in data)
    return hex_text, ascii_text


def _binary_context(path: Path, offset: int, radius: int = 24, max_bytes: int = 96) -> Dict[str, Any]:
    start = max(0, offset - radius)
    with open(path, "rb") as f:
        f.seek(start)
        data = f.read(max_bytes)
    hex_text, ascii_text = _hex_ascii(data)
    return {
        "window_start": start,
        "window_end": start + max(0, len(data) - 1),
        "focus_offset_in_window": max(0, offset - start),
        "hex": hex_text,
        "ascii": ascii_text,
    }


def _binary_signature_hint(path: Path, first_bytes: bytes) -> str:
    name = path.name.lower()
    if first_bytes.startswith(b"PK\x03\x04") or name.endswith(".zip"):
        return "ZIP/Office 压缩容器头（PK\\x03\\x04），展示的是二进制字节，不是文本乱码。"
    if first_bytes.startswith(b"\x1f\x8b"):
        return "GZIP 压缩数据头（1F 8B）。"
    if first_bytes.startswith(b"Rar!\x1a\x07"):
        return "RAR 压缩数据头。"
    if first_bytes.startswith(b"7z\xbc\xaf\x27\x1c"):
        return "7z 压缩数据头。"
    if first_bytes.startswith(b"%PDF"):
        return "PDF 二进制文档头。"
    if first_bytes.startswith(b"\x89PNG"):
        return "PNG 图片二进制头。"
    if first_bytes.startswith(b"\xff\xd8\xff"):
        return "JPEG 图片二进制头。"
    if first_bytes.startswith(b"\x7fELF"):
        return "ELF 可执行二进制头。"
    return "二进制文件差异（非文本），使用十六进制与ASCII窗口进行定位。"


def _compare_single_file(
    virtual_path: str,
    left_entry: FileEntry,
    right_entry: FileEntry,
    hash_cache: Dict[str, str],
    max_structured_diffs: int,
    max_text_diff_lines: int,
) -> Optional[Dict[str, Any]]:
    suffix = Path(virtual_path).suffix.lower()
    # Business rule: archive container itself is not content-compared.
    # We still compare archive name/presence via path matching, and compare extracted inner files.
    archive_kind = detect_archive_kind(Path(virtual_path).name)
    if archive_kind is not None:
        return None

    excel_content_suffixes = {".xlsx", ".xlsm", ".xltx", ".xltm"}
    # Excel content-only compare: ignore container metadata drift (docProps, timestamps, etc.).
    if suffix in excel_content_suffixes:
        left_excel = _xlsx_content_fingerprint(left_entry.actual_path, max_chars=28000)
        right_excel = _xlsx_content_fingerprint(right_entry.actual_path, max_chars=28000)
        if not left_excel.get("error") and not right_excel.get("error"):
            if str(left_excel.get("content_hash") or "") == str(right_excel.get("content_hash") or ""):
                return None

    left_hash = _sha256(left_entry.actual_path, hash_cache)
    right_hash = _sha256(right_entry.actual_path, hash_cache)
    if left_hash == right_hash:
        return None

    base: Dict[str, Any] = {
        "path": virtual_path,
        "left_actual_path": str(left_entry.actual_path),
        "right_actual_path": str(right_entry.actual_path),
        "left_size": left_entry.size,
        "right_size": right_entry.size,
        "left_hash": left_hash,
        "right_hash": right_hash,
        "from_archive": bool(left_entry.from_archive or right_entry.from_archive),
    }

    if suffix in STRUCTURED_EXTENSIONS:
        left_struct, left_parser, left_err = parse_structured_file(left_entry.actual_path)
        right_struct, right_parser, right_err = parse_structured_file(right_entry.actual_path)
        if left_err or right_err:
            left_preview = _raw_text_preview(left_entry.actual_path, max_chars=12000)
            right_preview = _raw_text_preview(right_entry.actual_path, max_chars=12000)
            left_raw_text, left_raw_enc, left_raw_err = _read_text(left_entry.actual_path)
            right_raw_text, right_raw_enc, right_raw_err = _read_text(right_entry.actual_path)

            # Some vendors output HTML payload but name it *.json.
            # In this case, fallback to text diff instead of structured parse_error.
            if suffix == ".json" and not left_raw_err and not right_raw_err:
                left_head = str(left_raw_text or "").lstrip()[:64].lower()
                right_head = str(right_raw_text or "").lstrip()[:64].lower()
                looks_like_html = (
                    (left_head.startswith("<") and right_head.startswith("<"))
                    or ("<style" in left_head and "<style" in right_head)
                    or ("<table" in left_head and "<table" in right_head)
                )
                if looks_like_html:
                    return _build_text_difference_payload(
                        base=base,
                        virtual_path=virtual_path,
                        left_text=left_raw_text or "",
                        right_text=right_raw_text or "",
                        left_enc=left_raw_enc,
                        right_enc=right_raw_enc,
                        max_text_diff_lines=max_text_diff_lines,
                        source_kind="json_html_fallback",
                    )

            return {
                **base,
                "type": "structured_parse_error",
                "left_error": left_err,
                "right_error": right_err,
                "left_raw_preview": left_preview.get("content"),
                "right_raw_preview": right_preview.get("content"),
                "left_raw_encoding": left_preview.get("encoding"),
                "right_raw_encoding": right_preview.get("encoding"),
                "quick_locator": f"{virtual_path}#parse_error",
            }

        diffs, truncated = deep_diff(left_struct, right_struct, max_diffs=max_structured_diffs)
        if not diffs:
            left_struct_preview = _pretty_structured_content(left_struct, left_parser or right_parser, max_chars=50000)
            right_struct_preview = _pretty_structured_content(right_struct, left_parser or right_parser, max_chars=50000)
            return {
                **base,
                "type": "format_only_difference",
                "detail": "Structured payload is equivalent but raw file bytes differ.",
                "parser": left_parser or right_parser,
                "left_structured_preview": left_struct_preview.get("content"),
                "right_structured_preview": right_struct_preview.get("content"),
                "structured_preview_truncated": bool(
                    left_struct_preview.get("truncated") or right_struct_preview.get("truncated")
                ),
                "quick_locator": f"{virtual_path}#format_only",
            }

        first_path = diffs[0].get("path") if diffs else "$"
        parser_name = left_parser or right_parser or "unknown"
        left_struct_preview = _pretty_structured_content(left_struct, parser_name, max_chars=90000)
        right_struct_preview = _pretty_structured_content(right_struct, parser_name, max_chars=90000)
        left_line_map = left_struct_preview.get("line_map") or {}
        right_line_map = right_struct_preview.get("line_map") or {}
        enriched_diffs: List[Dict[str, Any]] = []
        for diff_item in diffs:
            row = dict(diff_item)
            p = str(row.get("path", ""))
            lno = left_line_map.get(p)
            rno = right_line_map.get(p)
            if isinstance(lno, int):
                row["left_line"] = lno
            if isinstance(rno, int):
                row["right_line"] = rno
            enriched_diffs.append(row)
        return {
            **base,
            "type": "structured_difference",
            "parser": parser_name,
            "diff_count": len(enriched_diffs),
            "diff_truncated": truncated,
            "diffs": enriched_diffs,
            "left_structured_preview": left_struct_preview.get("content"),
            "right_structured_preview": right_struct_preview.get("content"),
            "structured_preview_truncated": bool(
                left_struct_preview.get("truncated") or right_struct_preview.get("truncated")
            ),
            "quick_locator": f"{virtual_path}::{first_path}",
        }

    if suffix == ".pdf":
        left_pdf = _pdf_text_preview(left_entry.actual_path, max_chars=180000)
        right_pdf = _pdf_text_preview(right_entry.actual_path, max_chars=180000)
        left_pdf_text = str(left_pdf.get("content") or "")
        right_pdf_text = str(right_pdf.get("content") or "")
        left_pdf_reliable = bool(left_pdf.get("reliable"))
        right_pdf_reliable = bool(right_pdf.get("reliable"))
        # Only trust text-level diff when both sides are reliably extracted text.
        if (left_pdf_text or right_pdf_text) and left_pdf_reliable and right_pdf_reliable:
            if _text_content_hash(left_pdf_text) == _text_content_hash(right_pdf_text):
                return None
            return _build_text_difference_payload(
                base=base,
                virtual_path=virtual_path,
                left_text=left_pdf_text,
                right_text=right_pdf_text,
                left_enc=left_pdf.get("kind"),
                right_enc=right_pdf.get("kind"),
                max_text_diff_lines=max_text_diff_lines,
                source_kind="pdf_text",
            )

    left_sample = _read_sample(left_entry.actual_path)
    right_sample = _read_sample(right_entry.actual_path)
    force_binary_suffixes = {".pdf", ".xlsx", ".xlsm", ".xltx", ".xltm", ".xls"}
    if suffix not in force_binary_suffixes and _is_probably_text(left_sample) and _is_probably_text(right_sample):
        left_text, left_enc, left_err = _read_text(left_entry.actual_path)
        right_text, right_enc, right_err = _read_text(right_entry.actual_path)
        if left_err or right_err:
            return {
                **base,
                "type": "text_decode_error",
                "left_error": left_err,
                "right_error": right_err,
                "quick_locator": f"{virtual_path}#decode_error",
            }

        return _build_text_difference_payload(
            base=base,
            virtual_path=virtual_path,
            left_text=left_text or "",
            right_text=right_text or "",
            left_enc=left_enc,
            right_enc=right_enc,
            max_text_diff_lines=max_text_diff_lines,
            source_kind="text",
        )

    first_offset = _first_diff_offset(left_entry.actual_path, right_entry.actual_path)
    if first_offset is None:
        first_offset = 0
    left_head = _read_sample(left_entry.actual_path, size=16)
    right_head = _read_sample(right_entry.actual_path, size=16)
    left_readable = _binary_readable_preview(left_entry.actual_path, max_chars=28000)
    right_readable = _binary_readable_preview(right_entry.actual_path, max_chars=28000)
    left_readable_text = str(left_readable.get("content") or "")
    right_readable_text = str(right_readable.get("content") or "")

    readable_hunks: List[Dict[str, Any]] = []
    readable_hunks_truncated = False
    readable_diff_preview: List[str] = []
    readable_first_left: Optional[int] = None
    readable_first_right: Optional[int] = None
    if left_readable_text or right_readable_text:
        readable_hunks, readable_hunks_truncated = _build_text_hunks(
            left_text=left_readable_text,
            right_text=right_readable_text,
            context_lines=2,
            max_hunks=80,
            max_lines_per_hunk=max(80, max_text_diff_lines),
        )
        readable_diff_preview = _preview_from_hunks(hunks=readable_hunks, max_lines=max_text_diff_lines)
        for hunk in readable_hunks:
            for row in hunk.get("rows", []):
                if row.get("tag") == "context":
                    continue
                readable_first_left = row.get("left_no")
                readable_first_right = row.get("right_no")
                break
            if readable_first_left is not None or readable_first_right is not None:
                break

    quick_locator = f"{virtual_path}:byte@{first_offset}"
    if readable_first_left is not None or readable_first_right is not None:
        quick_locator += f";A{readable_first_left or '-'}:B{readable_first_right or '-'}"

    return {
        **base,
        "type": "binary_difference",
        "first_diff_offset": first_offset,
        "left_binary_hint": _binary_signature_hint(left_entry.actual_path, left_head),
        "right_binary_hint": _binary_signature_hint(right_entry.actual_path, right_head),
        "left_binary_context": _binary_context(left_entry.actual_path, first_offset),
        "right_binary_context": _binary_context(right_entry.actual_path, first_offset),
        "left_readable_kind": left_readable.get("kind"),
        "right_readable_kind": right_readable.get("kind"),
        "left_readable_preview": left_readable.get("content"),
        "right_readable_preview": right_readable.get("content"),
        "left_readable_truncated": left_readable.get("truncated"),
        "right_readable_truncated": right_readable.get("truncated"),
        "left_readable_error": left_readable.get("error"),
        "right_readable_error": right_readable.get("error"),
        "readable_hunk_count": len(readable_hunks),
        "readable_hunks_truncated": readable_hunks_truncated,
        "readable_hunks": readable_hunks,
        "readable_first_change_left_line": readable_first_left,
        "readable_first_change_right_line": readable_first_right,
        "readable_diff_preview": readable_diff_preview,
        "quick_locator": quick_locator,
    }


def _build_file_index(
    a_entries: Dict[str, FileEntry],
    b_entries: Dict[str, FileEntry],
    common_paths: Sequence[str],
    identical_paths: Sequence[str],
    differences: Sequence[Dict[str, Any]],
    only_in_a: Sequence[str],
    only_in_b: Sequence[str],
) -> List[Dict[str, Any]]:
    identical_set = set(str(x) for x in identical_paths)
    diff_map: Dict[str, Dict[str, Any]] = {}
    for diff in differences:
        path = str(diff.get("path", ""))
        if path:
            diff_map[path] = diff

    rows: List[Dict[str, Any]] = []

    for path in sorted(common_paths):
        left_entry = a_entries.get(path)
        right_entry = b_entries.get(path)
        diff = diff_map.get(path)
        if diff is not None:
            status = "different"
            diff_type = str(diff.get("type") or "different")
            locator = str(diff.get("quick_locator") or "")
        else:
            status = "identical" if path in identical_set else "identical"
            diff_type = "identical"
            locator = ""
        rows.append(
            {
                "path": path,
                "status": status,
                "diff_type": diff_type,
                "quick_locator": locator,
                "left_actual_path": str(left_entry.actual_path) if left_entry else "",
                "right_actual_path": str(right_entry.actual_path) if right_entry else "",
                "left_size": left_entry.size if left_entry else None,
                "right_size": right_entry.size if right_entry else None,
                "from_archive": bool((left_entry and left_entry.from_archive) or (right_entry and right_entry.from_archive)),
            }
        )

    for path in sorted(only_in_a):
        left_entry = a_entries.get(path)
        rows.append(
            {
                "path": path,
                "status": "only_in_a",
                "diff_type": "only_in_a",
                "quick_locator": f"{path}#only_in_a",
                "left_actual_path": str(left_entry.actual_path) if left_entry else "",
                "right_actual_path": "",
                "left_size": left_entry.size if left_entry else None,
                "right_size": None,
                "from_archive": bool(left_entry and left_entry.from_archive),
            }
        )

    for path in sorted(only_in_b):
        right_entry = b_entries.get(path)
        rows.append(
            {
                "path": path,
                "status": "only_in_b",
                "diff_type": "only_in_b",
                "quick_locator": f"{path}#only_in_b",
                "left_actual_path": "",
                "right_actual_path": str(right_entry.actual_path) if right_entry else "",
                "left_size": None,
                "right_size": right_entry.size if right_entry else None,
                "from_archive": bool(right_entry and right_entry.from_archive),
            }
        )

    return rows


def compare_directories(
    a_dir: str,
    b_dir: str,
    output_dir: str,
    extract_archives: bool = True,
    max_structured_diffs: int = 30000,
    max_text_diff_lines: int = 160,
    include_globs: Optional[Sequence[str]] = None,
    exclude_globs: Optional[Sequence[str]] = None,
    include_extensions: Optional[Sequence[str]] = None,
    include_dirs: Optional[Sequence[str]] = None,
    exclude_dirs: Optional[Sequence[str]] = None,
    include_prefixes: Optional[Sequence[str]] = None,
    exclude_prefixes: Optional[Sequence[str]] = None,
    path_keyword: str = "",
    progress_callback: Any = None,
) -> Dict[str, Any]:
    start_ts = time.time()
    started_at = dt.datetime.now().isoformat(timespec="seconds")

    a_root = Path(a_dir).resolve()
    b_root = Path(b_dir).resolve()
    out_root = Path(output_dir).resolve()
    out_root.mkdir(parents=True, exist_ok=True)

    if not a_root.exists() or not a_root.is_dir():
        raise ValueError(f"A directory is invalid: {a_root}")
    if not b_root.exists() or not b_root.is_dir():
        raise ValueError(f"B directory is invalid: {b_root}")

    scan_errors: List[str] = []
    hash_cache: Dict[str, str] = {}
    include_globs_norm = _normalize_patterns(include_globs)
    exclude_globs_norm = _normalize_patterns(exclude_globs)
    include_exts_norm = _normalize_extensions(include_extensions)
    include_dirs_norm = _normalize_dirs(include_dirs)
    exclude_dirs_norm = _normalize_dirs(exclude_dirs)
    include_prefixes_norm = _normalize_prefixes(include_prefixes)
    exclude_prefixes_norm = _normalize_prefixes(exclude_prefixes)
    keyword_norm = str(path_keyword or "").strip().lower()

    if progress_callback:
        progress_callback("scanning", f"扫描目录 A: {a_root.name}", 0, 0)

    with tempfile.TemporaryDirectory(prefix="ab_cmp_a_") as temp_a, tempfile.TemporaryDirectory(
        prefix="ab_cmp_b_"
    ) as temp_b:
        a_entries = scan_directory(
            root_dir=a_root,
            temp_extract_root=Path(temp_a),
            extract_archives=extract_archives,
            errors=scan_errors,
            progress_callback=progress_callback,
            label=f"A: {a_root.name}",
        )
        if progress_callback:
            progress_callback("scanning", f"扫描目录 B: {b_root.name}", 0, 0)
        b_entries = scan_directory(
            root_dir=b_root,
            temp_extract_root=Path(temp_b),
            extract_archives=extract_archives,
            errors=scan_errors,
            progress_callback=progress_callback,
            label=f"B: {b_root.name}",
        )

        a_paths = {
            p
            for p in a_entries.keys()
            if _path_match(
                virtual_path=p,
                include_globs=include_globs_norm,
                exclude_globs=exclude_globs_norm,
                include_exts=include_exts_norm,
                path_keyword=keyword_norm,
                include_dirs=include_dirs_norm,
                exclude_dirs=exclude_dirs_norm,
                include_prefixes=include_prefixes_norm,
                exclude_prefixes=exclude_prefixes_norm,
            )
        }
        b_paths = {
            p
            for p in b_entries.keys()
            if _path_match(
                virtual_path=p,
                include_globs=include_globs_norm,
                exclude_globs=exclude_globs_norm,
                include_exts=include_exts_norm,
                path_keyword=keyword_norm,
                include_dirs=include_dirs_norm,
                exclude_dirs=exclude_dirs_norm,
                include_prefixes=include_prefixes_norm,
                exclude_prefixes=exclude_prefixes_norm,
            )
        }

        only_in_a = sorted(a_paths - b_paths)
        only_in_b = sorted(b_paths - a_paths)
        common_paths = sorted(a_paths & b_paths)

        differences: List[Dict[str, Any]] = []
        identical_paths: List[str] = []
        total_common = len(common_paths)

        for idx, path in enumerate(common_paths):
            if progress_callback:
                progress_callback(
                    "comparing",
                    f"比对: {path}",
                    idx + 1,
                    total_common,
                )
            diff = _compare_single_file(
                virtual_path=path,
                left_entry=a_entries[path],
                right_entry=b_entries[path],
                hash_cache=hash_cache,
                max_structured_diffs=max_structured_diffs,
                max_text_diff_lines=max_text_diff_lines,
            )
            if diff is None:
                identical_paths.append(path)
            else:
                differences.append(diff)

    type_counter: Dict[str, int] = {}
    for item in differences:
        t = item.get("type", "unknown")
        type_counter[t] = type_counter.get(t, 0) + 1

    finished_at = dt.datetime.now().isoformat(timespec="seconds")
    elapsed_sec = round(time.time() - start_ts, 3)

    report: Dict[str, Any] = {
        "meta": {
            "started_at": started_at,
            "finished_at": finished_at,
            "elapsed_seconds": elapsed_sec,
            "tool": "ab_compare_tool",
            "version": "1.2.0",
        },
        "input": {
            "a_dir": str(a_root),
            "b_dir": str(b_root),
            "extract_archives": extract_archives,
            "max_structured_diffs": max_structured_diffs,
            "max_text_diff_lines": max_text_diff_lines,
            "filters": {
                "path_keyword": keyword_norm,
                "include_globs": include_globs_norm,
                "exclude_globs": exclude_globs_norm,
                "include_extensions": sorted(include_exts_norm),
                "include_dirs": include_dirs_norm,
                "exclude_dirs": exclude_dirs_norm,
                "include_prefixes": include_prefixes_norm,
                "exclude_prefixes": exclude_prefixes_norm,
            },
        },
        "summary": {
            "a_file_count": len(a_entries),
            "b_file_count": len(b_entries),
            "common_file_count": len(common_paths),
            "union_file_count": len(common_paths) + len(only_in_a) + len(only_in_b),
            "identical_file_count": len(identical_paths),
            "different_file_count": len(differences),
            "only_in_a_count": len(only_in_a),
            "only_in_b_count": len(only_in_b),
            "difference_type_breakdown": type_counter,
            "scan_error_count": len(scan_errors),
        },
        "only_in_a": only_in_a,
        "only_in_b": only_in_b,
        "differences": differences,
        "file_index": _build_file_index(
            a_entries=a_entries,
            b_entries=b_entries,
            common_paths=common_paths,
            identical_paths=identical_paths,
            differences=differences,
            only_in_a=only_in_a,
            only_in_b=only_in_b,
        ),
        "scan_errors": scan_errors,
    }

    report_paths = write_reports(report, out_root)
    report["output"] = report_paths

    summary_path = out_root / "summary.json"
    summary_path.write_text(
        json.dumps(
            {
                "summary": report["summary"],
                "analytics": report.get("analytics", {}),
                "output": report_paths,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    return report


def _choose_sample_pair_dirs(sample_dir: Path) -> Tuple[Optional[Path], Optional[Path], Optional[str]]:
    children = sorted([p for p in sample_dir.iterdir() if p.is_dir()], key=lambda x: x.name.lower())
    if len(children) != 2:
        return None, None, f"样本目录下子目录数量应为2，实际为{len(children)}"

    etax_dirs = [p for p in children if p.name.upper().startswith("ETAX")]
    numeric_dirs = [p for p in children if re.fullmatch(r"\d{6,}", p.name)]

    if len(etax_dirs) == 1:
        b_dir = etax_dirs[0]
        a_dir = children[0] if children[1] == b_dir else children[1]
        return a_dir, b_dir, None

    if len(numeric_dirs) == 1:
        a_dir = numeric_dirs[0]
        b_dir = children[0] if children[1] == a_dir else children[1]
        return a_dir, b_dir, None

    # Fallback rule: lexicographic order.
    a_dir, b_dir = children[0], children[1]
    return a_dir, b_dir, "未识别到明确A/B命名规则，已按目录名字典序配对。"


def _batch_summary_markdown(batch_report: Dict[str, Any]) -> str:
    summary = batch_report.get("summary", {}) or {}
    samples = batch_report.get("samples", []) or []
    lines = [
        "# 批量A/B比对总报告",
        "",
        "## 总体统计",
        "| 指标 | 数值 |",
        "|---|---:|",
        f"| 样本总数 | {summary.get('total_samples', 0)} |",
        f"| 成功样本数 | {summary.get('success_samples', 0)} |",
        f"| 失败样本数 | {summary.get('failed_samples', 0)} |",
        f"| 有差异样本数 | {summary.get('samples_with_diff', 0)} |",
        f"| 差异文件总数 | {summary.get('total_different_files', 0)} |",
        "",
        "## 样本明细",
        "| 样本 | 状态 | 差异文件数 | 共同文件数 | A目录 | B目录 | 报告HTML | 备注 |",
        "|---|---|---:|---:|---|---|---|---|",
    ]
    for item in samples:
        lines.append(
            f"| `{item.get('sample_id', '-')}` | {item.get('status', '-')} | "
            + f"{item.get('different_file_count', 0)} | {item.get('common_file_count', 0)} | "
            + f"`{item.get('a_dir', '-')}` | `{item.get('b_dir', '-')}` | "
            + f"`{item.get('report_html', '-')}` | {item.get('note', '') or item.get('error', '')} |"
        )
    return "\n".join(lines)


def _batch_summary_html(batch_report: Dict[str, Any]) -> str:
    summary = batch_report.get("summary", {}) or {}
    samples = batch_report.get("samples", []) or []

    rows: List[str] = []
    for item in samples:
        status = str(item.get("status", "-"))
        cls = "ok" if status == "ok" else "fail"
        sample_id = str(item.get("sample_id", "") or "").strip()
        if sample_id and status == "ok":
            link_html = (
                f"<a href='./samples/{html_lib.escape(sample_id)}/report.html' "
                + f"data-sample-id='{html_lib.escape(sample_id)}' target='_blank'>打开</a>"
            )
        else:
            link_html = "-"
        note = str(item.get("note", "") or item.get("error", "") or "")
        rows.append(
            "<tr>"
            + f"<td class='mono'>{html_lib.escape(str(item.get('sample_id', '-')))}</td>"
            + f"<td><span class='pill {cls}'>{html_lib.escape(status)}</span></td>"
            + f"<td>{html_lib.escape(str(item.get('different_file_count', 0)))}</td>"
            + f"<td>{html_lib.escape(str(item.get('common_file_count', 0)))}</td>"
            + f"<td class='mono'>{html_lib.escape(str(item.get('a_dir', '-')))}</td>"
            + f"<td class='mono'>{html_lib.escape(str(item.get('b_dir', '-')))}</td>"
            + f"<td>{link_html}</td>"
            + f"<td>{html_lib.escape(note)}</td>"
            + "</tr>"
        )

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <title>批量A/B比对总报告</title>
  <style>
    body {{ font-family: "Segoe UI", "Microsoft YaHei", sans-serif; background:#f3f6fb; margin:0; color:#21334d; }}
    .wrap {{ max-width: 1320px; margin: 18px auto; padding: 0 14px; }}
    .card {{ background:#fff; border:1px solid #d9e4f7; border-radius: 10px; padding: 12px; margin-bottom: 12px; }}
    h1, h2 {{ margin: 0 0 10px 0; }}
    .metrics {{ display:grid; grid-template-columns: repeat(5, minmax(0,1fr)); gap:8px; }}
    .metric {{ border:1px solid #d8e6fb; border-radius:8px; background:#f8fbff; padding:8px; }}
    .k {{ color:#50698f; font-size:12px; }}
    .v {{ font-size:20px; font-weight:700; color:#123b73; }}
    table {{ width:100%; border-collapse: collapse; font-size:13px; }}
    th, td {{ border:1px solid #e1e8f6; padding:7px; text-align:left; vertical-align:top; }}
    th {{ background:#eef4ff; }}
    .mono {{ font-family: Consolas, "Courier New", monospace; font-size:12px; word-break: break-all; }}
    .pill {{ display:inline-block; border-radius:999px; padding:2px 8px; color:#fff; font-size:12px; font-weight:700; }}
    .pill.ok {{ background:#1f8a43; }}
    .pill.fail {{ background:#c23a3a; }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="card">
      <h1>批量A/B比对总报告</h1>
      <div class="metrics">
        <div class="metric"><div class="k">样本总数</div><div class="v">{html_lib.escape(str(summary.get("total_samples", 0)))}</div></div>
        <div class="metric"><div class="k">成功样本数</div><div class="v">{html_lib.escape(str(summary.get("success_samples", 0)))}</div></div>
        <div class="metric"><div class="k">失败样本数</div><div class="v">{html_lib.escape(str(summary.get("failed_samples", 0)))}</div></div>
        <div class="metric"><div class="k">有差异样本数</div><div class="v">{html_lib.escape(str(summary.get("samples_with_diff", 0)))}</div></div>
        <div class="metric"><div class="k">差异文件总数</div><div class="v">{html_lib.escape(str(summary.get("total_different_files", 0)))}</div></div>
      </div>
    </div>
    <div class="card">
      <h2>样本明细</h2>
      <table>
        <thead>
          <tr>
            <th>样本</th><th>状态</th><th>差异文件数</th><th>共同文件数</th><th>A目录</th><th>B目录</th><th>HTML报告</th><th>备注</th>
          </tr>
        </thead>
        <tbody>
          {"".join(rows)}
        </tbody>
      </table>
    </div>
  </div>
</body>
</html>
"""


def _write_batch_reports(batch_report: Dict[str, Any], output_dir: Path) -> Dict[str, str]:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path = output_dir / "batch_summary.json"
    md_path = output_dir / "batch_summary.md"
    html_path = output_dir / "batch_summary.html"

    json_path.write_text(json.dumps(batch_report, ensure_ascii=False, indent=2), encoding="utf-8")
    md_path.write_text(_batch_summary_markdown(batch_report), encoding="utf-8")
    html_path.write_text(_batch_summary_html(batch_report), encoding="utf-8")

    # Word report (optional — skipped silently if python-docx is unavailable).
    docx_path = output_dir / f"{output_dir.name}.docx"
    if _HAS_BATCH_DOCX:
        try:
            _docx_to_batch_docx(batch_report, docx_path)
        except Exception:
            pass

    # Excel report (optional — skipped silently if openpyxl is unavailable).
    xlsx_path = output_dir / f"{output_dir.name}.xlsx"
    if _HAS_BATCH_EXCEL:
        try:
            _excel_to_batch_excel(batch_report, xlsx_path)
        except Exception:
            pass

    paths = {
        "batch_summary_json": str(json_path),
        "batch_summary_markdown": str(md_path),
        "batch_summary_html": str(html_path),
    }
    if _HAS_BATCH_DOCX and docx_path.exists():
        paths["batch_summary_docx"] = str(docx_path)
    if _HAS_BATCH_EXCEL and xlsx_path.exists():
        paths["batch_summary_xlsx"] = str(xlsx_path)
    return paths


def compare_samples_in_root(
    sample_root_dir: str,
    output_dir: str,
    extract_archives: bool = True,
    max_structured_diffs: int = 30000,
    max_text_diff_lines: int = 160,
    include_globs: Optional[Sequence[str]] = None,
    exclude_globs: Optional[Sequence[str]] = None,
    include_extensions: Optional[Sequence[str]] = None,
    include_dirs: Optional[Sequence[str]] = None,
    exclude_dirs: Optional[Sequence[str]] = None,
    include_prefixes: Optional[Sequence[str]] = None,
    exclude_prefixes: Optional[Sequence[str]] = None,
    path_keyword: str = "",
    progress_callback: Any = None,
    max_workers: int = 1,
) -> Dict[str, Any]:
    start_ts = time.time()
    started_at = dt.datetime.now().isoformat(timespec="seconds")

    root = Path(sample_root_dir).resolve()
    out_root = Path(output_dir).resolve()
    out_root.mkdir(parents=True, exist_ok=True)

    if not root.exists() or not root.is_dir():
        raise ValueError(f"样本根目录无效: {root}")

    sample_dirs = sorted([p for p in root.iterdir() if p.is_dir()], key=lambda x: x.name.lower())
    total_samples = len(sample_dirs)
    workers = max(1, min(4, int(max_workers)))

    # Pre-identify A/B pairs (fast, no I/O heavy work) and filter failures.
    pending: List[Tuple[int, str, Path, Path, Optional[str]]] = []
    for s_idx, sample_dir in enumerate(sample_dirs):
        sample_id = sample_dir.name
        a_dir, b_dir, note = _choose_sample_pair_dirs(sample_dir)
        if not a_dir or not b_dir:
            samples.append({...})  # placeholder — will fill below
        else:
            pending.append((s_idx, sample_id, a_dir, b_dir, note))

    # Build the samples result list preserving original order.
    samples: List[Optional[Dict[str, Any]]] = [None] * total_samples
    for s_idx, sample_dir in enumerate(sample_dirs):
        if samples[s_idx] is not None:
            continue
        # Pre-fill failures (already identified above).
        sd_name = sample_dir.name
        a_dir, b_dir, note = _choose_sample_pair_dirs(sample_dir)
        if not a_dir or not b_dir:
            samples[s_idx] = {
                "sample_id": sd_name,
                "status": "failed",
                "error": note or "无法识别A/B目录",
                "a_dir": "", "b_dir": "",
                "different_file_count": 0, "common_file_count": 0,
                "report_html": "", "report_json": "", "report_markdown": "",
                "report_trace_csv": "", "final_json": "", "note": "",
            }

    def _process_one(s_idx: int, sample_id: str, a_dir: Path, b_dir: Path, note: Optional[str]) -> Dict[str, Any]:
        sample_output = out_root / "samples" / sample_id
        _batch_progress_fn = None
        if progress_callback:
            _outer_cb = progress_callback
            _s = s_idx
            _ts = total_samples

            def _bp(phase: str, current: str, index: int, total: int) -> None:
                if phase == "scanning":
                    _outer_cb("scanning", f"[{_s + 1}/{_ts}] {current}", 0, 0)
                elif phase == "comparing":
                    inner_pct = index / max(total, 1)
                    overall_idx = _s * 1000 + int(inner_pct * 1000)
                    overall_total = _ts * 1000
                    _outer_cb("comparing", f"[{_s + 1}/{_ts}] {current}", overall_idx, overall_total)
                else:
                    _outer_cb(phase, current, index, total)
            _batch_progress_fn = _bp
        try:
            report = compare_directories(
                a_dir=str(a_dir), b_dir=str(b_dir),
                output_dir=str(sample_output),
                extract_archives=extract_archives,
                max_structured_diffs=max_structured_diffs,
                max_text_diff_lines=max_text_diff_lines,
                include_globs=include_globs,
                exclude_globs=exclude_globs,
                include_extensions=include_extensions,
                include_dirs=include_dirs,
                exclude_dirs=exclude_dirs,
                include_prefixes=include_prefixes,
                exclude_prefixes=exclude_prefixes,
                path_keyword=path_keyword,
                progress_callback=_batch_progress_fn,
            )
            summary = report.get("summary", {}) or {}
            output_paths = report.get("output", {}) or {}
            return {
                "sample_id": sample_id, "status": "ok", "error": "",
                "a_dir": str(a_dir), "b_dir": str(b_dir),
                "different_file_count": int(summary.get("different_file_count", 0)),
                "common_file_count": int(summary.get("common_file_count", 0)),
                "report_html": output_paths.get("report_html", ""),
                "report_json": output_paths.get("report_json", ""),
                "report_markdown": output_paths.get("report_markdown", ""),
                "report_trace_csv": output_paths.get("report_trace_csv", ""),
                "final_json": output_paths.get("final_json", ""),
                "note": note or "",
                "difference_type_breakdown": summary.get("difference_type_breakdown", {}) or {},
            }
        except Exception as exc:
            return {
                "sample_id": sample_id, "status": "failed", "error": str(exc),
                "a_dir": str(a_dir), "b_dir": str(b_dir),
                "different_file_count": 0, "common_file_count": 0,
                "report_html": "", "report_json": "", "report_markdown": "",
                "report_trace_csv": "", "final_json": "", "note": note or "",
            }

    if workers <= 1 or len(pending) <= 1:
        for s_idx, sample_id, a_dir, b_dir, note in pending:
            samples[s_idx] = _process_one(s_idx, sample_id, a_dir, b_dir, note)
    else:
        # Thread-safe monotonic progress: only report when overall_idx increases.
        _prog_lock = threading.Lock()
        _prog_max = [0]  # mutable container for closure

        def _make_progress_cb(s_idx: int) -> Any:
            """Wrap the per-sample progress callback so the overall bar only moves forward."""
            _s = s_idx
            _ts = total_samples

            def _mono_progress(phase: str, current: str, index: int, total: int) -> None:
                if not progress_callback:
                    return
                if phase == "scanning":
                    progress_callback("scanning", f"[{_s + 1}/{_ts}] {current}", 0, 0)
                    return
                if phase == "comparing":
                    inner_pct = index / max(total, 1)
                    overall_idx = _s * 1000 + int(inner_pct * 1000)
                    with _prog_lock:
                        if overall_idx > _prog_max[0]:
                            _prog_max[0] = overall_idx
                            progress_callback("comparing", f"[{_s + 1}/{_ts}] {current}", overall_idx, _ts * 1000)
                    return
                progress_callback(phase, current, index, total)

            return _mono_progress

        from concurrent.futures import ThreadPoolExecutor, as_completed
        with ThreadPoolExecutor(max_workers=workers) as executor:
            futures = {}
            for s_idx, sample_id, a_dir, b_dir, note in pending:
                # Build a per-sample _process_one closure with a monotonic progress callback.
                def _task(_si=s_idx, _sid=sample_id, _ad=a_dir, _bd=b_dir, _n=note, _cb=_make_progress_cb(s_idx)) -> Dict[str, Any]:
                    sample_output = out_root / "samples" / _sid
                    try:
                        report = compare_directories(
                            a_dir=str(_ad), b_dir=str(_bd),
                            output_dir=str(sample_output),
                            extract_archives=extract_archives,
                            max_structured_diffs=max_structured_diffs,
                            max_text_diff_lines=max_text_diff_lines,
                            include_globs=include_globs,
                            exclude_globs=exclude_globs,
                            include_extensions=include_extensions,
                            include_dirs=include_dirs,
                            exclude_dirs=exclude_dirs,
                            include_prefixes=include_prefixes,
                            exclude_prefixes=exclude_prefixes,
                            path_keyword=path_keyword,
                            progress_callback=_cb,
                        )
                        summary = report.get("summary", {}) or {}
                        output_paths = report.get("output", {}) or {}
                        return {
                            "sample_id": _sid, "status": "ok", "error": "",
                            "a_dir": str(_ad), "b_dir": str(_bd),
                            "different_file_count": int(summary.get("different_file_count", 0)),
                            "common_file_count": int(summary.get("common_file_count", 0)),
                            "report_html": output_paths.get("report_html", ""),
                            "report_json": output_paths.get("report_json", ""),
                            "report_markdown": output_paths.get("report_markdown", ""),
                            "report_trace_csv": output_paths.get("report_trace_csv", ""),
                            "final_json": output_paths.get("final_json", ""),
                            "note": _n or "",
                            "difference_type_breakdown": summary.get("difference_type_breakdown", {}) or {},
                        }
                    except Exception as exc:
                        return {
                            "sample_id": _sid, "status": "failed", "error": str(exc),
                            "a_dir": str(_ad), "b_dir": str(_bd),
                            "different_file_count": 0, "common_file_count": 0,
                            "report_html": "", "report_json": "", "report_markdown": "",
                            "report_trace_csv": "", "final_json": "", "note": _n or "",
                        }

                futures[executor.submit(_task)] = s_idx

            for future in as_completed(futures):
                s_idx = futures[future]
                try:
                    samples[s_idx] = future.result()
                except Exception as exc:
                    samples[s_idx] = {
                        "sample_id": sample_dirs[s_idx].name,
                        "status": "failed", "error": str(exc),
                        "a_dir": "", "b_dir": "",
                        "different_file_count": 0, "common_file_count": 0,
                        "report_html": "", "report_json": "", "report_markdown": "",
                        "report_trace_csv": "", "final_json": "", "note": "",
                    }

    final_samples = [s for s in samples if s is not None]

    success_samples = [x for x in final_samples if x.get("status") == "ok"]
    failed_samples = [x for x in final_samples if x.get("status") != "ok"]
    samples_with_diff = [x for x in success_samples if int(x.get("different_file_count", 0)) > 0]
    type_counter: Dict[str, int] = {}
    for item in success_samples:
        for t, c in (item.get("difference_type_breakdown", {}) or {}).items():
            key = str(t)
            type_counter[key] = type_counter.get(key, 0) + int(c or 0)

    finished_at = dt.datetime.now().isoformat(timespec="seconds")
    elapsed_sec = round(time.time() - start_ts, 3)

    batch_report: Dict[str, Any] = {
        "meta": {
            "started_at": started_at,
            "finished_at": finished_at,
            "elapsed_seconds": elapsed_sec,
            "tool": "ab_compare_tool",
            "version": "1.3.0",
        },
        "input": {
            "sample_root_dir": str(root),
            "extract_archives": extract_archives,
            "max_structured_diffs": max_structured_diffs,
            "max_text_diff_lines": max_text_diff_lines,
            "filters": {
                "path_keyword": str(path_keyword or "").strip().lower(),
                "include_globs": _normalize_patterns(include_globs),
                "exclude_globs": _normalize_patterns(exclude_globs),
                "include_extensions": sorted(_normalize_extensions(include_extensions)),
                "include_dirs": _normalize_dirs(include_dirs),
                "exclude_dirs": _normalize_dirs(exclude_dirs),
                "include_prefixes": _normalize_prefixes(include_prefixes),
                "exclude_prefixes": _normalize_prefixes(exclude_prefixes),
            },
        },
        "summary": {
            "total_samples": len(sample_dirs),
            "success_samples": len(success_samples),
            "failed_samples": len(failed_samples),
            "samples_with_diff": len(samples_with_diff),
            "total_different_files": sum(int(x.get("different_file_count", 0)) for x in success_samples),
            "total_common_files": sum(int(x.get("common_file_count", 0)) for x in success_samples),
            "difference_type_breakdown": type_counter,
        },
        "samples": final_samples,
    }

    output_paths = _write_batch_reports(batch_report, out_root)
    batch_report["output"] = output_paths
    return batch_report
