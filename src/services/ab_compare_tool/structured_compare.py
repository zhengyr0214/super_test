import configparser
import csv
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    import yaml  # type: ignore
except Exception:
    yaml = None


STRUCTURED_EXTENSIONS = {
    ".json",
    ".yaml",
    ".yml",
    ".xml",
    ".csv",
    ".tsv",
    ".ini",
    ".cfg",
    ".conf",
}


def _read_text(path: Path) -> Tuple[Optional[str], Optional[str]]:
    encodings = ["utf-8-sig", "utf-8", "gb18030", "utf-16", "latin-1"]
    for enc in encodings:
        try:
            return path.read_text(encoding=enc), None
        except UnicodeDecodeError:
            continue
        except Exception as exc:
            return None, str(exc)
    return None, "cannot decode file with supported encodings"


def _xml_to_obj(elem: ET.Element) -> Dict[str, Any]:
    children = [_xml_to_obj(child) for child in list(elem)]
    text = (elem.text or "").strip()
    result: Dict[str, Any] = {
        "__tag__": elem.tag,
        "__attrs__": dict(sorted(elem.attrib.items(), key=lambda x: x[0])),
        "__children__": children,
    }
    if text:
        result["__text__"] = text
    return result


def _parse_csv_text(text: str, delimiter: str) -> Dict[str, Any]:
    rows = list(csv.reader(text.splitlines(), delimiter=delimiter))
    if not rows:
        return {"headers": [], "rows": []}
    headers = rows[0]
    body = rows[1:]
    max_rows = 5000
    limited_rows = body[:max_rows]
    record_rows: List[Dict[str, Any]] = []
    for row in limited_rows:
        item: Dict[str, Any] = {}
        for idx, header in enumerate(headers):
            value = row[idx] if idx < len(row) else None
            item[header] = value
        if len(row) > len(headers):
            item["__extra__"] = row[len(headers) :]
        record_rows.append(item)
    payload: Dict[str, Any] = {"headers": headers, "rows": record_rows}
    if len(body) > max_rows:
        payload["__truncated__"] = True
        payload["__total_rows__"] = len(body)
    return payload


def parse_structured_file(path: Path) -> Tuple[Optional[Any], Optional[str], Optional[str]]:
    suffix = path.suffix.lower()
    text, text_err = _read_text(path)

    if suffix in {".json"}:
        if text is None:
            return None, None, text_err
        try:
            return json.loads(text), "json", None
        except Exception as exc:
            return None, None, str(exc)

    if suffix in {".yaml", ".yml"}:
        if text is None:
            return None, None, text_err
        if yaml is None:
            return None, None, "PyYAML is not installed"
        try:
            return yaml.safe_load(text), "yaml", None
        except Exception as exc:
            return None, None, str(exc)

    if suffix in {".xml"}:
        try:
            tree = ET.parse(path)
            root = tree.getroot()
            return _xml_to_obj(root), "xml", None
        except Exception as exc:
            return None, None, str(exc)

    if suffix in {".csv"}:
        if text is None:
            return None, None, text_err
        try:
            return _parse_csv_text(text, ","), "csv", None
        except Exception as exc:
            return None, None, str(exc)

    if suffix in {".tsv"}:
        if text is None:
            return None, None, text_err
        try:
            return _parse_csv_text(text, "\t"), "tsv", None
        except Exception as exc:
            return None, None, str(exc)

    if suffix in {".ini", ".cfg", ".conf"}:
        if text is None:
            return None, None, text_err
        parser = configparser.ConfigParser()
        try:
            parser.read_string(text)
            payload: Dict[str, Dict[str, str]] = {}
            for section in parser.sections():
                payload[section] = dict(parser.items(section))
            return payload, "ini", None
        except Exception as exc:
            return None, None, str(exc)

    return None, None, "not a supported structured file extension"


def _preview(value: Any, max_len: int = 200) -> str:
    text = repr(value)
    return text if len(text) <= max_len else f"{text[:max_len]}...(truncated)"


def _deep_preview(value: Any, max_len: int = 4000) -> str:
    """Preview for embedding full content in a diff entry (e.g. one side empty)."""
    if isinstance(value, (dict, list)):
        try:
            text = json.dumps(value, ensure_ascii=False, indent=2)
        except Exception:
            text = repr(value)
    else:
        text = repr(value)
    if len(text) <= max_len:
        return text
    return text[:max_len] + "\n...(truncated)"


def deep_diff(
    left: Any,
    right: Any,
    path: str = "$",
    max_diffs: int = 2000,
) -> Tuple[List[Dict[str, Any]], bool]:
    diffs: List[Dict[str, Any]] = []
    truncated = False

    def _append(diff: Dict[str, Any]) -> None:
        nonlocal truncated
        if len(diffs) >= max_diffs:
            truncated = True
            return
        diffs.append(diff)

    def _walk(a: Any, b: Any, p: str) -> None:
        if len(diffs) >= max_diffs:
            return

        if type(a) is not type(b):
            _append(
                {
                    "path": p,
                    "kind": "type_mismatch",
                    "left_type": type(a).__name__,
                    "right_type": type(b).__name__,
                    "left_value": _preview(a),
                    "right_value": _preview(b),
                }
            )
            return

        if isinstance(a, dict):
            # If one side is an empty dict while the other has content,
            # embed full preview and skip enumerating individual keys.
            if not a and b:
                _append(
                    {
                        "path": p,
                        "kind": "missing_in_left",
                        "right_value": _deep_preview(b),
                    }
                )
                return
            if not b and a:
                _append(
                    {
                        "path": p,
                        "kind": "missing_in_right",
                        "left_value": _deep_preview(a),
                    }
                )
                return
            keys = sorted(set(a.keys()) | set(b.keys()), key=lambda x: str(x))
            for key in keys:
                child_path = f"{p}.{key}"
                if key not in a:
                    _append({"path": child_path, "kind": "missing_in_left", "right_value": _preview(b[key])})
                    continue
                if key not in b:
                    _append({"path": child_path, "kind": "missing_in_right", "left_value": _preview(a[key])})
                    continue
                _walk(a[key], b[key], child_path)
            return

        if isinstance(a, list):
            if len(a) != len(b):
                diff_entry: Dict[str, Any] = {
                    "path": p,
                    "kind": "list_length_mismatch",
                    "left_length": len(a),
                    "right_length": len(b),
                }
                # If one side is empty, embed full preview in the diff entry
                # and skip enumerating individual child items (pure noise).
                if len(a) == 0 and len(b) > 0:
                    diff_entry["right_value"] = _deep_preview(b)
                    _append(diff_entry)
                    return
                if len(b) == 0 and len(a) > 0:
                    diff_entry["left_value"] = _deep_preview(a)
                    _append(diff_entry)
                    return
                _append(diff_entry)
            min_len = min(len(a), len(b))
            for idx in range(min_len):
                _walk(a[idx], b[idx], f"{p}[{idx}]")
            # Report extra items beyond min_len as individual diffs
            extra_start = min_len
            if len(a) > len(b):
                for idx in range(extra_start, len(a)):
                    _append(
                        {
                            "path": f"{p}[{idx}]",
                            "kind": "missing_in_right",
                            "left_value": _preview(a[idx]),
                        }
                    )
            elif len(b) > len(a):
                for idx in range(extra_start, len(b)):
                    _append(
                        {
                            "path": f"{p}[{idx}]",
                            "kind": "missing_in_left",
                            "right_value": _preview(b[idx]),
                        }
                    )
            return

        if a != b:
            _append(
                {
                    "path": p,
                    "kind": "value_mismatch",
                    "left_value": _preview(a),
                    "right_value": _preview(b),
                }
            )

    _walk(left, right, path)
    return diffs, truncated
