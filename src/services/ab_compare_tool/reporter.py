from __future__ import annotations

import csv
import difflib
import html
import json
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Tuple

try:
    from .docx_reporter import to_docx as _docx_to_docx

    _HAS_DOCX = True
except ImportError:
    _HAS_DOCX = False

try:
    from .excel_reporter import to_excel as _excel_to_excel

    _HAS_EXCEL = True
except ImportError:
    _HAS_EXCEL = False


def _type_label_zh(dtype: str) -> str:
    mapping = {
        "text_difference": "文本差异",
        "structured_difference": "结构化差异",
        "binary_difference": "二进制差异",
        "structured_parse_error": "结构化解析异常",
        "text_decode_error": "文本解码异常",
        "format_only_difference": "仅格式差异",
    }
    key = str(dtype or "unknown")
    return mapping.get(key, key)


def _row_tag_label_zh(tag: Any) -> str:
    mapping = {
        "context": "一致上下文",
        "replace": "值不一致",
        "insert": "仅B存在内容",
        "delete": "仅A存在内容",
    }
    key = str(tag or "context").lower()
    return mapping.get(key, str(tag or "context"))


def _structured_kind_label_zh(kind: Any) -> str:
    mapping = {
        "value_mismatch": "值不一致",
        "type_mismatch": "类型不一致",
        "missing_in_left": "仅B存在字段",
        "missing_in_right": "仅A存在字段",
        "list_length_mismatch": "列表长度不一致",
        "missing_left": "仅B存在字段",
        "missing_right": "仅A存在字段",
        "added": "新增字段",
        "add": "新增字段",
        "removed": "删除字段",
        "remove": "删除字段",
    }
    key = str(kind or "").lower()
    return mapping.get(key, str(kind or "-"))


def _truncate(text: Any, max_len: int = 160) -> str:
    value = str(text)
    if len(value) <= max_len:
        return value
    return value[:max_len] + "...(truncated)"


def _summary_table(summary: Dict[str, Any]) -> str:
    rows = [
        ("A 文件数", summary.get("a_file_count", 0)),
        ("B 文件数", summary.get("b_file_count", 0)),
        ("共同文件数", summary.get("common_file_count", 0)),
        ("相同文件数", summary.get("identical_file_count", 0)),
        ("差异文件数", summary.get("different_file_count", 0)),
        ("仅 A 存在", summary.get("only_in_a_count", 0)),
        ("仅 B 存在", summary.get("only_in_b_count", 0)),
        ("扫描异常", summary.get("scan_error_count", 0)),
    ]
    lines = ["| 指标 | 数值 |", "|---|---:|"]
    for key, value in rows:
        lines.append(f"| {key} | {value} |")
    return "\n".join(lines)


def _breakdown_text(type_breakdown: Dict[str, int]) -> str:
    if not type_breakdown:
        return "- 无"
    lines = []
    for key, value in sorted(type_breakdown.items(), key=lambda x: x[0]):
        lines.append(f"- `{_type_label_zh(key)}`: {value}")
    return "\n".join(lines)


def _diff_dir(path: str) -> str:
    value = str(path or "").replace("\\", "/")
    if "/" not in value:
        return ""
    return value.rsplit("/", 1)[0]


def _index_rows(differences: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for idx, item in enumerate(differences, start=1):
        dtype = str(item.get("type", "unknown"))
        first_point = "-"
        if dtype == "text_difference":
            first_point = f"A:{item.get('first_change_left_line')} B:{item.get('first_change_right_line')}"
        elif dtype == "structured_difference":
            first = (item.get("diffs") or [{}])[0]
            first_point = str(first.get("path", "-"))
        elif dtype == "binary_difference":
            first_point = f"byte@{item.get('first_diff_offset')}"
            left_line = item.get("readable_first_change_left_line")
            right_line = item.get("readable_first_change_right_line")
            if left_line is not None or right_line is not None:
                first_point += f"; text A:{left_line or '-'} B:{right_line or '-'}"

        path = str(item.get("path", ""))
        rows.append(
            {
                "id": idx,
                "type": dtype,
                "path": path,
                "directory": _diff_dir(path),
                "extension": Path(path).suffix.lower(),
                "locator": str(item.get("quick_locator", "-")),
                "first_point": first_point,
                "left_path": str(item.get("left_actual_path", "")),
                "right_path": str(item.get("right_actual_path", "")),
            }
        )
    return rows


def _count_text_changed_lines(item: Dict[str, Any]) -> int:
    count = 0
    for hunk in item.get("hunks", []) or []:
        for row in hunk.get("rows", []) or []:
            if row.get("tag") != "context":
                count += 1
    return count


def _diff_score(item: Dict[str, Any]) -> Tuple[int, Dict[str, Any]]:
    dtype = str(item.get("type", "unknown"))
    metric: Dict[str, Any] = {}
    if dtype == "structured_difference":
        fields = int(item.get("diff_count") or len(item.get("diffs", []) or []))
        score = max(1, fields)
        metric = {"结构化字段差异": fields}
        return score, metric
    if dtype == "text_difference":
        hunks = int(item.get("hunk_count") or len(item.get("hunks", []) or []))
        changed = _count_text_changed_lines(item)
        score = max(1, changed + hunks * 2)
        metric = {"文本变化行": changed, "文本分段": hunks}
        return score, metric
    if dtype == "binary_difference":
        readable_hunks = int(item.get("readable_hunk_count") or len(item.get("readable_hunks", []) or []))
        score = max(1, readable_hunks)
        metric = {"可读分段": readable_hunks}
        return score, metric
    if dtype in {"structured_parse_error", "text_decode_error"}:
        return 1, {"异常": 1}
    if dtype == "format_only_difference":
        return 1, {"仅格式差异": 1}
    return 1, {"差异": 1}


def _top_diff_files(differences: List[Dict[str, Any]], limit: int = 30) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    for item in differences:
        path = str(item.get("path", ""))
        dtype = str(item.get("type", "unknown"))
        score, metric = _diff_score(item)
        rows.append(
            {
                "path": path,
                "type": dtype,
                "type_zh": _type_label_zh(dtype),
                "score": int(score),
                "metric": metric,
                "locator": str(item.get("quick_locator", "-")),
            }
        )
    rows.sort(
        key=lambda x: (
            -int(x.get("score", 0) or 0),
            str(x.get("type", "")),
            str(x.get("path", "")).lower(),
        )
    )
    return rows[:limit]


def _compute_analytics(report: Dict[str, Any]) -> Dict[str, Any]:
    summary = report.get("summary", {}) or {}
    differences = report.get("differences", []) or []

    text_diff_files = 0
    text_hunk_count = 0
    text_changed_line_count = 0
    structured_diff_files = 0
    structured_field_diff_count = 0
    structured_added_fields = 0
    structured_removed_fields = 0
    structured_modified_fields = 0
    binary_diff_files = 0
    parse_error_files = 0
    format_only_files = 0

    ext_counter: Counter[str] = Counter()
    dir_counter: Counter[str] = Counter()

    for item in differences:
        dtype = str(item.get("type", "unknown"))
        path = str(item.get("path", ""))
        ext_counter[Path(path).suffix.lower() or "(no_ext)"] += 1
        dir_counter[_diff_dir(path) or "(root)"] += 1

        if dtype == "text_difference":
            text_diff_files += 1
            text_hunk_count += int(item.get("hunk_count") or len(item.get("hunks", []) or []))
            text_changed_line_count += _count_text_changed_lines(item)
            continue

        if dtype == "structured_difference":
            structured_diff_files += 1
            diffs = item.get("diffs", []) or []
            structured_field_diff_count += int(item.get("diff_count") or len(diffs))
            for diff_item in diffs:
                kind = str(diff_item.get("kind", "")).lower()
                if kind in {"added", "add", "missing_left"}:
                    structured_added_fields += 1
                elif kind in {"removed", "remove", "missing_right"}:
                    structured_removed_fields += 1
                else:
                    structured_modified_fields += 1
            continue

        if dtype == "binary_difference":
            binary_diff_files += 1
            continue

        if dtype in {"structured_parse_error", "text_decode_error"}:
            parse_error_files += 1
            continue

        if dtype == "format_only_difference":
            format_only_files += 1

    sample_compared_count = int(summary.get("common_file_count", 0))
    only_in_a_count = int(summary.get("only_in_a_count", 0))
    only_in_b_count = int(summary.get("only_in_b_count", 0))
    scoped_file_total = sample_compared_count + only_in_a_count + only_in_b_count
    different_file_count = int(summary.get("different_file_count", 0))
    ratio = round((different_file_count / sample_compared_count) * 100, 2) if sample_compared_count else 0.0
    top_diff_files = _top_diff_files(differences, limit=40)

    return {
        "sample_compared_count": sample_compared_count,
        "scoped_file_total": scoped_file_total,
        "different_file_count": different_file_count,
        "difference_ratio_percent": ratio,
        "structured_diff_file_count": structured_diff_files,
        "structured_field_diff_count": structured_field_diff_count,
        "structured_added_fields": structured_added_fields,
        "structured_removed_fields": structured_removed_fields,
        "structured_modified_fields": structured_modified_fields,
        "text_diff_file_count": text_diff_files,
        "text_hunk_count": text_hunk_count,
        "text_changed_line_count": text_changed_line_count,
        "binary_diff_file_count": binary_diff_files,
        "parse_error_file_count": parse_error_files,
        "format_only_file_count": format_only_files,
        "only_in_a_count": only_in_a_count,
        "only_in_b_count": only_in_b_count,
        "difference_extension_breakdown": dict(ext_counter.most_common(30)),
        "difference_directory_breakdown": [
            {"directory": k, "count": v} for k, v in dir_counter.most_common(40)
        ],
        "top_diff_files": top_diff_files,
    }


def _render_index_markdown(rows: List[Dict[str, Any]], max_items: int = 2500) -> str:
    lines = [
        "| ID | 差异类型 | 路径 | 定位标识 | 首个差异点 |",
        "|---:|---|---|---|---|",
    ]
    for row in rows[:max_items]:
        lines.append(
            f"| {row['id']} | `{_type_label_zh(str(row['type']))}` | `{row['path']}` | `{_truncate(row['locator'], 90)}` | `{_truncate(row['first_point'], 90)}` |"
        )
    if len(rows) > max_items:
        lines.append(f"\n...（其余 {len(rows) - max_items} 行已省略）")
    return "\n".join(lines)


def _render_detail_markdown(differences: List[Dict[str, Any]], max_items: int = 120) -> str:
    if not differences:
        return "无差异。"

    lines: List[str] = []
    for idx, item in enumerate(differences[:max_items], start=1):
        dtype = str(item.get("type", "unknown"))
        lines.append(f"{idx}. `{item.get('path')}`（{_type_label_zh(dtype)}）")
        lines.append(f"   - 定位标识: `{item.get('quick_locator', '-')}`")
        lines.append(f"   - A: `{item.get('left_actual_path', '-')}`")
        lines.append(f"   - B: `{item.get('right_actual_path', '-')}`")

        if dtype == "text_difference":
            lines.append(
                f"   - 首个变化: A:{item.get('first_change_left_line')} B:{item.get('first_change_right_line')}"
            )
            for hunk in (item.get("hunks") or [])[:2]:
                lines.append(
                    f"   - 分段#{hunk.get('index')} A[{hunk.get('old_start')}-{hunk.get('old_end')}] "
                    + f"B[{hunk.get('new_start')}-{hunk.get('new_end')}]"
                )
                changed = 0
                for row in hunk.get("rows", []):
                    tag = row.get("tag")
                    if tag == "context":
                        continue
                    if changed >= 10:
                        break
                    changed += 1
                    if tag == "delete":
                        lines.append(f"     - - A:{row.get('left_no')} {row.get('left_text')}")
                    elif tag == "insert":
                        lines.append(f"     - + B:{row.get('right_no')} {row.get('right_text')}")
                    else:
                        lines.append(
                            f"     - ~ A:{row.get('left_no')} B:{row.get('right_no')} "
                            + f"{row.get('left_text')} -> {row.get('right_text')}"
                        )
        elif dtype == "structured_difference":
            lines.append(f"   - 解析器: `{item.get('parser')}` 差异数={item.get('diff_count')}")
            for diff_item in (item.get("diffs") or [])[:12]:
                lines.append(
                    "   - "
                    + f"{diff_item.get('path')} [{diff_item.get('kind')}] "
                    + f"L={diff_item.get('left_value', diff_item.get('left_type', '-'))} "
                    + f"R={diff_item.get('right_value', diff_item.get('right_type', '-'))}"
                )
        elif dtype == "binary_difference":
            lines.append(f"   - 首个字节差异偏移: {item.get('first_diff_offset')}")
            lines.append(f"   - A(说明): `{item.get('left_binary_hint', '-')}`")
            lines.append(f"   - B(说明): `{item.get('right_binary_hint', '-')}`")
            lines.append(f"   - A(hex): `{_truncate(item.get('left_binary_context', {}).get('hex', '-'), 140)}`")
            lines.append(f"   - B(hex): `{_truncate(item.get('right_binary_context', {}).get('hex', '-'), 140)}`")
        else:
            lines.append(f"   - 详情: `{_truncate(json.dumps(item, ensure_ascii=False), 220)}`")

    if len(differences) > max_items:
        lines.append(f"...（其余 {len(differences) - max_items} 条差异已省略）")
    return "\n".join(lines)


def _analytics_table_markdown(analytics: Dict[str, Any]) -> str:
    rows = [
        ("对比样本数", analytics.get("sample_compared_count", 0)),
        ("参与范围文件数(A∪B)", analytics.get("scoped_file_total", 0)),
        ("差异占比", f"{analytics.get('difference_ratio_percent', 0)}%"),
        ("结构化差异文件数", analytics.get("structured_diff_file_count", 0)),
        ("结构化字段差异数", analytics.get("structured_field_diff_count", 0)),
        ("文本差异文件数", analytics.get("text_diff_file_count", 0)),
        ("文本差异分段数", analytics.get("text_hunk_count", 0)),
        ("文本变化行数", analytics.get("text_changed_line_count", 0)),
        ("二进制差异文件数", analytics.get("binary_diff_file_count", 0)),
        ("解析/解码异常数", analytics.get("parse_error_file_count", 0)),
        ("仅格式差异数", analytics.get("format_only_file_count", 0)),
    ]
    lines = ["| 指标 | 数值 |", "|---|---:|"]
    for key, value in rows:
        lines.append(f"| {key} | {value} |")
    return "\n".join(lines)


def _hot_files_markdown(items: List[Dict[str, Any]]) -> str:
    if not items:
        return "- 无"
    lines = [
        "| 排名 | 路径 | 差异类型 | 差异强度 | 指标 |",
        "|---:|---|---|---:|---|",
    ]
    for idx, item in enumerate(items[:40], start=1):
        metric = item.get("metric", {}) or {}
        metric_text = "; ".join([f"{k}={v}" for k, v in metric.items()]) if metric else "-"
        lines.append(
            f"| {idx} | `{item.get('path', '')}` | `{item.get('type_zh', item.get('type', '-'))}` | "
            + f"{item.get('score', 0)} | `{_truncate(metric_text, 120)}` |"
        )
    return "\n".join(lines)


def to_markdown(report: Dict[str, Any]) -> str:
    summary = report.get("summary", {})
    analytics = report.get("analytics") or _compute_analytics(report)
    meta = report.get("meta", {})
    inp = report.get("input", {})
    differences = report.get("differences", [])
    rows = _index_rows(differences)

    sections = [
        "# A/B 目录比对报告",
        "",
        "## 元数据",
        f"- 开始时间: `{meta.get('started_at')}`",
        f"- 结束时间: `{meta.get('finished_at')}`",
        f"- 耗时(秒): `{meta.get('elapsed_seconds')}`",
        f"- 版本: `{meta.get('version')}`",
        "",
        "## 输入参数",
        f"- A: `{inp.get('a_dir')}`",
        f"- B: `{inp.get('b_dir')}`",
        f"- 是否解压压缩包: `{inp.get('extract_archives')}`",
        f"- 筛选条件: `{json.dumps(inp.get('filters', {}), ensure_ascii=False)}`",
        "",
        "## 汇总",
        _summary_table(summary),
        "",
        "## 统计分析",
        _analytics_table_markdown(analytics),
        "",
        "## 差异类型分布",
        _breakdown_text(summary.get("difference_type_breakdown", {})),
        "",
        "## 高频差异文件（按差异强度排序）",
        _hot_files_markdown(analytics.get("top_diff_files", [])),
        "",
        "## 差异索引（快速追溯）",
        _render_index_markdown(rows),
        "",
        "## 差异详情（前 N 条）",
        _render_detail_markdown(differences),
        "",
    ]
    return "\n".join(sections)


def _pct(part: int, total: int) -> str:
    if total <= 0:
        return "0.00%"
    return f"{(part / total) * 100:.2f}%"


def _render_type_breakdown_html(summary: Dict[str, Any], total_diff: int) -> str:
    breakdown = summary.get("difference_type_breakdown", {}) or {}
    if not breakdown:
        return "<div class='hint'>无差异类型分布数据。</div>"
    rows: List[str] = []
    for key, value in sorted(breakdown.items(), key=lambda x: (-x[1], x[0])):
        ratio = _pct(int(value), total_diff)
        rows.append(
            "<tr>"
            + f"<td><span class='pill {html.escape(str(key))}'>{html.escape(_type_label_zh(str(key)))}</span></td>"
            + f"<td>{html.escape(str(value))}</td>"
            + f"<td>{html.escape(ratio)}</td>"
            + "</tr>"
        )
    return (
        "<table><thead><tr><th>类型</th><th>数量</th><th>占比</th></tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table>"
    )


def _render_top_distribution_html(mapping: Dict[str, Any], title_left: str, title_right: str) -> str:
    if not mapping:
        return "<div class='hint'>无数据。</div>"
    rows: List[str] = []
    for key, value in list(mapping.items())[:20]:
        rows.append(
            "<tr>"
            + f"<td class='mono'>{html.escape(str(key))}</td>"
            + f"<td>{html.escape(str(value))}</td>"
            + "</tr>"
        )
    return (
        "<table><thead><tr>"
        + f"<th>{html.escape(title_left)}</th><th>{html.escape(title_right)}</th>"
        + "</tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table>"
    )


def _render_top_dirs_html(items: List[Dict[str, Any]]) -> str:
    if not items:
        return "<div class='hint'>无数据。</div>"
    rows: List[str] = []
    for item in items[:20]:
        rows.append(
            "<tr>"
            + f"<td class='mono'>{html.escape(str(item.get('directory', '-')))}</td>"
            + f"<td>{html.escape(str(item.get('count', 0)))}</td>"
            + "</tr>"
        )
    return (
        "<table><thead><tr><th>目录</th><th>差异文件数</th></tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table>"
    )


def _render_hot_files_html(items: List[Dict[str, Any]]) -> str:
    if not items:
        return "<div class='hint'>无数据。</div>"
    rows: List[str] = []
    for idx, item in enumerate(items[:40], start=1):
        metric = item.get("metric", {}) or {}
        metric_text = "; ".join([f"{k}={v}" for k, v in metric.items()]) if metric else "-"
        rows.append(
            "<tr>"
            + f"<td>{idx}</td>"
            + f"<td class='mono'>{html.escape(str(item.get('path', '-')))}</td>"
            + f"<td><span class='pill {html.escape(str(item.get('type', 'unknown')))}'>{html.escape(str(item.get('type_zh', '-')))}</span></td>"
            + f"<td>{html.escape(str(item.get('score', 0)))}</td>"
            + f"<td class='mono'>{html.escape(_truncate(metric_text, 180))}</td>"
            + "</tr>"
        )
    return (
        "<table><thead><tr><th>#</th><th>路径</th><th>差异类型</th><th>差异强度</th><th>指标</th></tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table>"
    )


def _html_index_rows(rows: List[Dict[str, Any]]) -> str:
    parts: List[str] = []
    for row in rows:
        parts.append(
            "<tr "
            + f"data-diff-id='{row['id']}' "
            + f"data-type='{html.escape(str(row['type']))}' "
            + f"data-path='{html.escape(str(row['path']).lower())}' "
            + f"data-dir='{html.escape(str(row['directory']).lower())}' "
            + f"data-ext='{html.escape(str(row['extension']).lower())}'"
            + ">"
            + f"<td>{row['id']}</td>"
            + f"<td><span class='pill {html.escape(row['type'])}'>{html.escape(_type_label_zh(str(row['type'])))}</span></td>"
            + f"<td class='mono'>{html.escape(row['path'])}</td>"
            + f"<td class='mono'>{html.escape(row['locator'])}</td>"
            + f"<td class='mono'>{html.escape(row['first_point'])}</td>"
            + f"<td><a href='#' class='idx-jump' data-target='diff-{row['id']}'>跳转</a></td>"
            + "</tr>"
        )
    return "".join(parts)


def _inline_diff_html(left_text: str, right_text: str, max_total_len: int = 1800) -> Tuple[str, str]:
    left = str(left_text or "")
    right = str(right_text or "")

    if left == right:
        return html.escape(left), html.escape(right)

    if len(left) + len(right) > max_total_len:
        context = 160
        min_len = min(len(left), len(right))
        start = 0
        while start < min_len and left[start] == right[start]:
            start += 1

        end_left = len(left) - 1
        end_right = len(right) - 1
        while end_left >= start and end_right >= start and left[end_left] == right[end_right]:
            end_left -= 1
            end_right -= 1

        left_diff_start = min(start, len(left))
        right_diff_start = min(start, len(right))
        left_diff_end = max(left_diff_start, end_left + 1)
        right_diff_end = max(right_diff_start, end_right + 1)

        left_seg_start = max(0, left_diff_start - context)
        right_seg_start = max(0, right_diff_start - context)
        left_seg_end = min(len(left), left_diff_end + context)
        right_seg_end = min(len(right), right_diff_end + context)

        left_head = ("... " if left_seg_start > 0 else "") + html.escape(left[left_seg_start:left_diff_start])
        right_head = ("... " if right_seg_start > 0 else "") + html.escape(right[right_seg_start:right_diff_start])
        left_core = html.escape(left[left_diff_start:left_diff_end])
        right_core = html.escape(right[right_diff_start:right_diff_end])
        left_tail = html.escape(left[left_diff_end:left_seg_end]) + (" ..." if left_seg_end < len(left) else "")
        right_tail = html.escape(right[right_diff_end:right_seg_end]) + (" ..." if right_seg_end < len(right) else "")

        note = "<span class='mono' style='color:#8090ad'> [long line: diff context view]</span>"
        left_html = left_head + f"<span class='char-del'>{left_core or '&nbsp;'}</span>" + left_tail + note
        right_html = right_head + f"<span class='char-add'>{right_core or '&nbsp;'}</span>" + right_tail + note
        return left_html, right_html

    left_parts: List[str] = []
    right_parts: List[str] = []
    matcher = difflib.SequenceMatcher(a=left, b=right, autojunk=False)

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        left_chunk = html.escape(left[i1:i2])
        right_chunk = html.escape(right[j1:j2])
        if tag == "equal":
            if left_chunk:
                left_parts.append(left_chunk)
            if right_chunk:
                right_parts.append(right_chunk)
            continue
        if left_chunk:
            left_parts.append(f"<span class='char-del'>{left_chunk}</span>")
        if right_chunk:
            right_parts.append(f"<span class='char-add'>{right_chunk}</span>")

    left_html = "".join(left_parts) or "&nbsp;"
    right_html = "".join(right_parts) or "&nbsp;"
    return left_html, right_html


def _render_text_diff_detail(item: Dict[str, Any]) -> str:
    blocks: List[str] = []
    mode = str(item.get("text_diff_mode") or "line")
    left_text_preview = str(item.get("left_text_preview") or "")
    right_text_preview = str(item.get("right_text_preview") or "")
    if mode != "segmented_html" and (left_text_preview or right_text_preview):
        blocks.append(
            "<div class='structured-panels'>"
            + "<div class='structured-panel'>"
            + "<div class='hd'>A 文本内容预览</div>"
            + f"<pre class='mono'>{html.escape(left_text_preview or '-')}</pre>"
            + "</div>"
            + "<div class='structured-panel'>"
            + "<div class='hd'>B 文本内容预览</div>"
            + f"<pre class='mono'>{html.escape(right_text_preview or '-')}</pre>"
            + "</div>"
            + "</div>"
        )
    if mode == "segmented_html":
        blocks.append(
            "<div class='structured-panels'>"
            + "<div class='structured-panel'>"
            + "<div class='hd' data-text-seg-title='left'>A HTML分块内容</div>"
            + f"<pre class='mono' data-text-seg-side='left'>{html.escape(str(item.get('left_segmented_preview') or '-'))}</pre>"
            + "</div>"
            + "<div class='structured-panel'>"
            + "<div class='hd' data-text-seg-title='right'>B HTML分块内容</div>"
            + f"<pre class='mono' data-text-seg-side='right'>{html.escape(str(item.get('right_segmented_preview') or '-'))}</pre>"
            + "</div>"
            + "</div>"
        )
    hunks = (item.get("hunks") or [])[:10]
    if hunks:
        blocks.append(
            "<div class='table-wrap'><table class='hunk'><thead><tr>"
            + "<th>路径</th><th>类型</th><th>A</th><th>B</th>"
            + "</tr></thead><tbody>"
        )
        shown_total = 0
        for hunk in hunks:
            hunk_path = (
                f"hunk#{hunk.get('index')} "
                f"A[{hunk.get('old_start')}-{hunk.get('old_end')}] "
                f"B[{hunk.get('new_start')}-{hunk.get('new_end')}]"
            )
            for row in hunk.get("rows", []) or []:
                tag = row.get("tag")
                css = "ctx"
                if tag == "delete":
                    css = "del"
                elif tag == "insert":
                    css = "add"
                elif tag == "replace":
                    css = "rep"
                left_text = str(row.get("left_text") or "")
                right_text = str(row.get("right_text") or "")
                if tag == "replace":
                    left_html, right_html = _inline_diff_html(left_text, right_text)
                else:
                    left_html = html.escape(left_text)
                    right_html = html.escape(right_text)
                left_no = row.get("left_no")
                right_no = row.get("right_no")
                left_attr = str(left_no) if left_no is not None else ""
                right_attr = str(right_no) if right_no is not None else ""
                left_with_line = (
                    (f"<span style='color:#6b7f9f'>[A{html.escape(left_attr)}]</span> " if left_attr else "")
                    + left_html
                )
                right_with_line = (
                    (f"<span style='color:#6b7f9f'>[B{html.escape(right_attr)}]</span> " if right_attr else "")
                    + right_html
                )
                blocks.append(
                    f"<tr class='text-diff-row' data-tag='{html.escape(str(tag or 'context'))}' "
                    + f"data-left-line='{html.escape(left_attr)}' data-right-line='{html.escape(right_attr)}'>"
                    + f"<td class='mono'>{html.escape(hunk_path)}</td>"
                    + f"<td>{html.escape(_row_tag_label_zh(tag or 'context'))}</td>"
                    + f"<td class='mono {css}'>{left_with_line}</td>"
                    + f"<td class='mono {css}'>{right_with_line}</td>"
                    + "</tr>"
                )
                shown_total += 1
                if shown_total >= 280:
                    blocks.append("<tr><td colspan='4' class='hint'>...该分段行数较多，已截断展示...</td></tr>")
                    break
            if shown_total >= 280:
                break
        blocks.append("</tbody></table></div>")

    if not blocks:
        return "<div class='hint'>无文本分段详情。</div>"
    return "".join(blocks)


def _render_structured_diff_detail(item: Dict[str, Any]) -> str:
    def _display_value(value: Any, fallback: Any = "-") -> str:
        raw = value if value is not None else fallback
        if isinstance(raw, (dict, list)):
            try:
                return json.dumps(raw, ensure_ascii=False)
            except Exception:
                return str(raw)
        return str(raw)

    def _hint_value(value: Any, fallback: Any = "") -> str:
        text = _display_value(value, fallback).replace("\r", " ").replace("\n", " ")
        text = " ".join(text.split()).strip()
        if (
            (len(text) >= 2 and text.startswith("'") and text.endswith("'"))
            or (len(text) >= 2 and text.startswith('"') and text.endswith('"'))
        ):
            text = text[1:-1].strip()
        text = text.replace("\\'", "'").replace('\\"', '"')
        if not text or text == "-":
            return ""
        return text[:120]

    left_preview = str(item.get("left_structured_preview") or "")
    right_preview = str(item.get("right_structured_preview") or "")
    head = ""
    if left_preview or right_preview:
        head = (
            "<div class='structured-panels'>"
            + "<div class='structured-panel'>"
            + "<div class='hd' data-structured-title='left'>A 结构化内容（格式化）</div>"
            + f"<pre class='mono' data-structured-side='left'>{html.escape(left_preview or '-')}</pre>"
            + "</div>"
            + "<div class='structured-panel'>"
            + "<div class='hd' data-structured-title='right'>B 结构化内容（格式化）</div>"
            + f"<pre class='mono' data-structured-side='right'>{html.escape(right_preview or '-')}</pre>"
            + "</div>"
            + "</div>"
        )

    rows: List[str] = []
    for diff_item in (item.get("diffs") or [])[:400]:
        left_text = _display_value(diff_item.get("left_value"), diff_item.get("left_type", "-"))
        right_text = _display_value(diff_item.get("right_value"), diff_item.get("right_type", "-"))
        left_hint = _hint_value(diff_item.get("left_value"), diff_item.get("left_type", ""))
        right_hint = _hint_value(diff_item.get("right_value"), diff_item.get("right_type", ""))
        left_line = diff_item.get("left_line")
        right_line = diff_item.get("right_line")
        left_line_attr = str(left_line) if isinstance(left_line, int) and left_line > 0 else ""
        right_line_attr = str(right_line) if isinstance(right_line, int) and right_line > 0 else ""
        rows.append(
            f"<tr class='structured-diff-row' data-path='{html.escape(str(diff_item.get('path', '-')))}' "
            + f"data-left-hint='{html.escape(left_hint)}' data-right-hint='{html.escape(right_hint)}' "
            + f"data-left-line='{html.escape(left_line_attr)}' data-right-line='{html.escape(right_line_attr)}'>"
            + f"<td class='mono'>{html.escape(str(diff_item.get('path', '-')))}</td>"
            + f"<td>{html.escape(_structured_kind_label_zh(diff_item.get('kind', '-')))}</td>"
            + f"<td class='mono'>{html.escape(left_text)}</td>"
            + f"<td class='mono'>{html.escape(right_text)}</td>"
            + "</tr>"
        )
    if not rows:
        return "<div class='hint'>无结构化差异详情。</div>"
    return (
        head
        + "<div class='table-wrap'><table>"
        + "<thead><tr><th>路径</th><th>类型</th><th>A</th><th>B</th></tr></thead>"
        + "<tbody>"
        + "".join(rows)
        + "</tbody></table></div>"
    )


def _render_binary_diff_detail(item: Dict[str, Any]) -> str:
    left = item.get("left_binary_context", {}) or {}
    right = item.get("right_binary_context", {}) or {}
    left_readable = str(item.get("left_readable_preview") or "")
    right_readable = str(item.get("right_readable_preview") or "")
    parts = [
        f"<div class='hint'>首个字节差异偏移: {html.escape(str(item.get('first_diff_offset')))}</div>"
    ]
    parts.append(f"<div class='mono'>A说明: {html.escape(str(item.get('left_binary_hint', '-')))}</div>")
    parts.append(
        f"<div class='mono'>A可读类型: {html.escape(str(item.get('left_readable_kind', '-')))}; "
        + f"异常: {html.escape(str(item.get('left_readable_error', '-')))}</div>"
    )
    parts.append(
        f"<div class='mono'>B可读类型: {html.escape(str(item.get('right_readable_kind', '-')))}; "
        + f"异常: {html.escape(str(item.get('right_readable_error', '-')))}</div>"
    )
    parts.append(
        f"<div class='mono'>可读定位: A{html.escape(str(item.get('readable_first_change_left_line', '-')))} "
        + f"B{html.escape(str(item.get('readable_first_change_right_line', '-')))}; "
        + f"分段数={html.escape(str(item.get('readable_hunk_count', 0)))}</div>"
    )
    readable_hunks = item.get("readable_hunks") or []
    if readable_hunks:
        parts.append(_render_text_diff_detail({"hunks": readable_hunks}))

    parts.append(
        "<div class='structured-panels'>"
        + "<div class='structured-panel'>"
        + "<div class='hd'>A 可读预览（PDF/Excel/字符串）</div>"
        + f"<pre class='mono'>{html.escape(left_readable or '-')}</pre>"
        + "</div>"
        + "<div class='structured-panel'>"
        + "<div class='hd'>B 可读预览（PDF/Excel/字符串）</div>"
        + f"<pre class='mono'>{html.escape(right_readable or '-')}</pre>"
        + "</div>"
        + "</div>"
    )
    parts.append(f"<pre class='mono'>{html.escape(str(left.get('hex', '')))}</pre>")
    parts.append(f"<pre class='mono'>{html.escape(str(left.get('ascii', '')))}</pre>")
    parts.append(f"<div class='mono'>B说明: {html.escape(str(item.get('right_binary_hint', '-')))}</div>")
    parts.append(f"<pre class='mono'>{html.escape(str(right.get('hex', '')))}</pre>")
    parts.append(f"<pre class='mono'>{html.escape(str(right.get('ascii', '')))}</pre>")
    return "".join(parts)


def _html_detail_sections(differences: List[Dict[str, Any]]) -> str:
    sections: List[str] = []
    for idx, item in enumerate(differences, start=1):
        dtype = str(item.get("type", "unknown"))
        path = str(item.get("path", ""))
        open_flag = ""

        header = (
            "<summary>"
            + f"<span class='summary-left'><span class='pill {html.escape(dtype)}'>{html.escape(_type_label_zh(dtype))}</span>"
            + f"<span class='mono'>{html.escape(path)}</span></span>"
            + f"<span class='summary-right'>#{idx}</span>"
            + "</summary>"
        )

        meta = (
            "<div class='meta-grid'>"
            + f"<div><b>定位标识:</b> <span class='mono'>{html.escape(str(item.get('quick_locator', '-')))}</span></div>"
            + f"<div><b>A路径:</b> <span class='mono'>{html.escape(str(item.get('left_actual_path', '-')))}</span></div>"
            + f"<div><b>B路径:</b> <span class='mono'>{html.escape(str(item.get('right_actual_path', '-')))}</span></div>"
            + "</div>"
        )

        if dtype == "text_difference":
            content = _render_text_diff_detail(item)
        elif dtype == "structured_difference":
            content = _render_structured_diff_detail(item)
        elif dtype == "binary_difference":
            content = _render_binary_diff_detail(item)
        else:
            content = f"<pre class='mono'>{html.escape(json.dumps(item, ensure_ascii=False, indent=2))}</pre>"

        sections.append(
            f"<details class='diff-card' id='diff-{idx}'{open_flag}>"
            + header
            + meta
            + content
            + "</details>"
        )
    if not sections:
        return "<div class='hint'>无差异。</div>"
    return "".join(sections)


def _render_metric_cards(summary: Dict[str, Any], analytics: Dict[str, Any]) -> str:
    cards = [
        ("对比样本", analytics.get("sample_compared_count", 0)),
        ("差异文件", summary.get("different_file_count", 0)),
        ("差异占比", f"{analytics.get('difference_ratio_percent', 0)}%"),
        ("结构化字段差异", analytics.get("structured_field_diff_count", 0)),
        ("文本分段数", analytics.get("text_hunk_count", 0)),
        ("文本变化行", analytics.get("text_changed_line_count", 0)),
        ("二进制差异", analytics.get("binary_diff_file_count", 0)),
        ("解析异常", analytics.get("parse_error_file_count", 0)),
        (
            "仅A / 仅B",
            f"{analytics.get('only_in_a_count', 0)} / {analytics.get('only_in_b_count', 0)}",
        ),
    ]
    return "".join(
        "<div class='metric'>"
        + f"<div class='k'>{html.escape(str(key))}</div>"
        + f"<div class='v'>{html.escape(str(value))}</div>"
        + "</div>"
        for key, value in cards
    )


def to_html(report: Dict[str, Any]) -> str:
    summary = report.get("summary", {}) or {}
    meta = report.get("meta", {}) or {}
    inp = report.get("input", {}) or {}
    filters = inp.get("filters", {}) or {}
    differences = report.get("differences", []) or []
    rows = _index_rows(differences)
    rows_json = json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")
    file_index_rows: List[Dict[str, Any]] = []
    raw_file_index = report.get("file_index")
    if isinstance(raw_file_index, list) and raw_file_index:
        for row in raw_file_index:
            if not isinstance(row, dict):
                continue
            status = str(row.get("status") or "different").lower()
            diff_type = str(row.get("diff_type") or row.get("type") or status or "different").lower()
            item: Dict[str, Any] = {
                "path": str(row.get("path") or ""),
                "status": status,
                "diff_type": diff_type,
                "type": row.get("type") or diff_type,
                "quick_locator": str(row.get("quick_locator") or ""),
                "left_actual_path": str(row.get("left_actual_path") or ""),
                "right_actual_path": str(row.get("right_actual_path") or ""),
                "left_size": row.get("left_size"),
                "right_size": row.get("right_size"),
            }
            for key in (
                "parser",
                "diff_count",
                "hunk_count",
                "diff_preview",
                "readable_hunk_count",
                "readable_first_change_left_line",
                "readable_first_change_right_line",
                "first_diff_offset",
                "first_structured_path",
            ):
                if key in row:
                    item[key] = row.get(key)
            if isinstance(row.get("status_tags"), list):
                item["status_tags"] = row.get("status_tags")
            file_index_rows.append(item)
    else:
        for item in differences:
            if not isinstance(item, dict):
                continue
            file_index_rows.append(
                {
                    "path": str(item.get("path") or ""),
                    "status": "different",
                    "diff_type": str(item.get("type") or "different").lower(),
                    "type": item.get("type") or "different",
                    "quick_locator": str(item.get("quick_locator") or ""),
                    "left_actual_path": str(item.get("left_actual_path") or ""),
                    "right_actual_path": str(item.get("right_actual_path") or ""),
                    "status_tags": [str(item.get("type") or "different").lower()],
                }
            )
        for path in report.get("only_in_a", []) or []:
            file_index_rows.append(
                {
                    "path": str(path),
                    "status": "only_in_a",
                    "diff_type": "only_in_a",
                    "type": "only_in_a",
                    "quick_locator": f"{path}#only_in_a",
                }
            )
        for path in report.get("only_in_b", []) or []:
            file_index_rows.append(
                {
                    "path": str(path),
                    "status": "only_in_b",
                    "diff_type": "only_in_b",
                    "type": "only_in_b",
                    "quick_locator": f"{path}#only_in_b",
                }
            )
    file_index_json = json.dumps(file_index_rows, ensure_ascii=False).replace("</", "<\\/")
    analytics = report.get("analytics") or _compute_analytics(report)

    total_diff = int(summary.get("different_file_count", len(differences)))
    metric_html = _render_metric_cards(summary, analytics)
    type_breakdown_html = _render_type_breakdown_html(summary, max(total_diff, 1))
    ext_html = _render_top_distribution_html(
        analytics.get("difference_extension_breakdown", {}),
        "扩展名",
        "差异文件数",
    )
    dir_html = _render_top_dirs_html(analytics.get("difference_directory_breakdown", []))
    hot_files_html = _render_hot_files_html(analytics.get("top_diff_files", []))
    detail_html = _html_detail_sections(differences)

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8" />
  <title>A/B 深度比对报告</title>
  <style>
    :root {{
      --bg: #eff3f9;
      --panel: #ffffff;
      --line: #d8e3f3;
      --line-strong: #c6d5eb;
      --text: #1f2d42;
      --muted: #5f7193;
      --brand: #0f5fb6;
      --brand-2: #1882c5;
      --brand-soft: #e9f2ff;
      --ok-soft: #ebf8ef;
      --ok-line: #c8e7d1;
      --danger-soft: #fff1f4;
      --danger-line: #ffd0d7;
      --card-shadow: 0 16px 36px rgba(20, 43, 82, 0.11);
      --card-shadow-soft: 0 8px 18px rgba(20, 43, 82, 0.08);
      --radius: 14px;
      --radius-sm: 10px;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background:
        radial-gradient(1200px 700px at -8% -18%, #eaf2ff 0%, transparent 58%),
        radial-gradient(1000px 620px at 112% -10%, #e8f6ff 0%, transparent 52%),
        linear-gradient(180deg, #f6f8fc 0%, var(--bg) 100%);
      color: var(--text);
      font-family: "Microsoft YaHei UI", "PingFang SC", "Noto Sans SC", "Segoe UI", sans-serif;
      font-weight: 400;
    }}
    .wrap {{
      max-width: 1780px;
      margin: 12px auto 24px;
      padding: 0 12px;
      display: flex;
      gap: 12px;
      align-items: flex-start;
    }}
    .side-nav {{
      position: sticky;
      top: 12px;
      width: 175px;
      flex-shrink: 0;
      background: linear-gradient(180deg, #ffffff 0%, #fbfdff 100%);
      border: 1px solid var(--line);
      border-radius: var(--radius);
      box-shadow: var(--card-shadow);
      padding: 10px 0;
      max-height: calc(100vh - 24px);
      overflow-y: auto;
      font-size: 12px;
      z-index: 10;
    }}
    .side-nav .nav-title {{
      padding: 6px 12px 10px;
      font-weight: 600;
      color: #18365f;
      font-size: 13px;
      border-bottom: 1px solid #e4ecf8;
      margin-bottom: 4px;
    }}
    .side-nav a {{
      display: block;
      padding: 6px 12px;
      color: #3d5680;
      text-decoration: none;
      border-left: 3px solid transparent;
      transition: background .12s ease, border-color .12s ease, color .12s ease;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }}
    .side-nav a:hover {{
      background: #eef5ff;
      color: #1c3d6b;
    }}
    .side-nav a.active {{
      background: #e2efff;
      border-left-color: #2f76d2;
      color: #183e75;
      font-weight: 600;
    }}
    .main-content {{
      flex: 1;
      min-width: 0;
    }}
    .panel {{
      background: linear-gradient(180deg, #ffffff 0%, #fbfdff 100%);
      border: 1px solid var(--line);
      border-radius: var(--radius);
      box-shadow: var(--card-shadow);
      padding: 14px;
      margin-bottom: 12px;
      animation: panelRise .24s ease-out;
    }}
    h1, h2, h3 {{ margin: 0 0 8px; }}
    h1 {{
      font-size: 24px;
      letter-spacing: 0.2px;
      color: #18365f;
      font-weight: 600;
    }}
    h2 {{
      font-size: 18px;
      color: #1f426f;
      font-weight: 600;
    }}
    h3 {{
      font-size: 14px;
      color: var(--muted);
      text-transform: uppercase;
      letter-spacing: 0.6px;
      font-weight: 500;
    }}
    .meta {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px 14px;
      font-size: 12px;
      color: var(--muted);
    }}
    .meta .mono {{ color: #27466e; }}
    .metrics {{
      margin-top: 10px;
      display: grid;
      grid-template-columns: repeat(9, minmax(130px, 1fr));
      gap: 8px;
    }}
    .metric {{
      border: 1px solid #d8e3f4;
      border-radius: var(--radius-sm);
      background: linear-gradient(180deg, #fcfeff 0%, #f3f8ff 100%);
      padding: 9px 10px;
      box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.88);
    }}
    .metric .k {{
      font-size: 11px;
      color: #607396;
      font-weight: 500;
    }}
    .metric .v {{
      margin-top: 3px;
      font-size: 18px;
      font-weight: 600;
      color: #1d4375;
    }}
    .grid-3 {{
      display: grid;
      grid-template-columns: 1.1fr 1fr 1fr;
      gap: 10px;
    }}
    .hint {{ color: #677d9f; font-size: 12px; }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 12px;
    }}
    th, td {{
      text-align: left;
      vertical-align: top;
      border-bottom: 1px solid #e8eef8;
      padding: 8px 8px;
    }}
    th {{
      position: sticky;
      top: 0;
      background: linear-gradient(180deg, #f7faff 0%, #eef4ff 100%);
      z-index: 1;
      color: #2d4c76;
      font-weight: 700;
    }}
    tbody tr:hover td {{ background: #f4f9ff; }}
    tr.diff-table-row.active td {{
      background: #deecff;
      border-bottom-color: #deecff;
    }}
    .table-wrap {{
      max-height: 520px;
      overflow: auto;
      border: 1px solid #e0e9f8;
      border-radius: 10px;
      background: #fff;
    }}
    .mono {{
      font-family: Consolas, "Courier New", monospace;
      white-space: pre-wrap;
      word-break: break-all;
      line-height: 1.35;
    }}
    /* 差异详情中的内容列：限制宽高，hover 展开查看完整内容 */
    .diff-card td.mono {{
      max-width: 380px;
      max-height: 5.2em;
      overflow: hidden;
      transition: max-height 0.3s ease;
    }}
    .diff-card td.mono:hover {{
      max-height: 60em;
      overflow: auto;
    }}
    .toolbar {{
      display: grid;
      grid-template-columns: 1fr 190px 120px 110px auto;
      gap: 10px;
      margin-bottom: 10px;
      align-items: center;
    }}
    .index-layout {{
      display: grid;
      grid-template-columns: 0.45fr 1fr;
      gap: 10px;
      align-items: start;
    }}
    .tree-scroll {{
      height: 560px;
      padding: 7px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      gap: 6px;
      border: 1px solid #dfe9f9;
      border-radius: 10px;
      background: #fbfdff;
    }}
    .tree-search {{
      display: grid;
      grid-template-columns: 1fr;
      gap: 4px;
      font-size: 11px;
      color: var(--muted);
      font-weight: 500;
    }}
    .tree-body {{
      flex: 1;
      border: 1px solid #deebfb;
      border-radius: 10px;
      overflow: auto;
      padding: 6px;
      background: #fff;
    }}
    .list-scroll {{ height: 560px; }}
    .tree-row {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      padding: 5px 8px;
      border-radius: 8px;
      cursor: pointer;
      font-size: 12px;
      border: 1px solid transparent;
      transition: background-color .14s ease, border-color .14s ease, transform .14s ease;
    }}
    .tree-row:hover {{
      background: #eef5ff;
      transform: translateX(1px);
    }}
    .tree-row.has-diff {{
      background: var(--danger-soft);
      border-color: var(--danger-line);
    }}
    .tree-row.all-ok {{
      background: var(--ok-soft);
      border-color: var(--ok-line);
    }}
    .tree-row.active {{
      background: #deedff;
      border-color: #a8c9f0;
      box-shadow: inset 3px 0 0 #2d74cb;
    }}
    .tree-left {{
      display: flex;
      align-items: center;
      gap: 5px;
      min-width: 0;
      flex: 1;
    }}
    .tree-toggle {{
      min-width: 10px;
      color: #5a7094;
      font-size: 12px;
      line-height: 1;
      padding: 0;
      display: inline-block;
      pointer-events: none;
    }}
    .tree-toggle.empty {{
      visibility: hidden;
      pointer-events: none;
    }}
    .tree-row .name {{ overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
    .tree-row .cnt {{
      display: inline-flex;
      align-items: center;
      gap: 2px;
      font-size: 11px;
      flex-shrink: 0;
      font-weight: 500;
      white-space: nowrap;
    }}
    .tree-row .cnt .diff {{ color: #c33b4b; font-weight: 600; }}
    .tree-row .cnt .same {{ color: #2f8f49; font-weight: 600; }}
    .tree-row .cnt .total {{ color: #5f7498; }}
    .tree-row .cnt .sep {{ color: #9aabc4; }}
    .pill-wrap {{
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      align-items: center;
    }}
    .small {{
      border: 1px solid #bfd3f1;
      border-radius: 9px;
      padding: 5px 9px;
      font-size: 12px;
      background: #f1f7ff;
      color: #235083;
      cursor: pointer;
      font-weight: 400;
      transition: transform .14s ease, box-shadow .14s ease;
    }}
    .small:hover {{
      transform: translateY(-1px);
      box-shadow: var(--card-shadow-soft);
    }}
    .small.ghost {{
      background: #fff;
      border-color: #d9e5fb;
      color: #2d4f82;
    }}
    input[type="text"], select {{
      width: 100%;
      border: 1px solid #cbd9ee;
      border-radius: 10px;
      padding: 8px 10px;
      background: #fbfdff;
      font-size: 12px;
      color: #23416a;
      transition: border-color .16s ease, box-shadow .16s ease, background-color .16s ease;
    }}
    input[type="text"]:focus, select:focus {{
      outline: none;
      border-color: #82aee3;
      box-shadow: 0 0 0 3px rgba(56, 120, 200, 0.14);
      background: #fff;
    }}
    .btn {{
      border: 1px solid #bcd2f2;
      border-radius: 10px;
      padding: 8px 12px;
      background: linear-gradient(145deg, var(--brand), var(--brand-2));
      color: #fff;
      cursor: pointer;
      font-size: 12px;
      font-weight: 400;
      box-shadow: 0 8px 18px rgba(16, 98, 187, 0.26);
      transition: transform .14s ease, box-shadow .14s ease, filter .14s ease;
    }}
    .btn:hover {{
      transform: translateY(-1px);
      box-shadow: 0 10px 20px rgba(16, 98, 187, 0.29);
      filter: saturate(1.04);
    }}
    .pill {{
      border-radius: 999px;
      padding: 3px 9px;
      color: #fff;
      background: #5c6f91;
      font-size: 11px;
      display: inline-block;
      font-weight: 600;
      letter-spacing: .15px;
    }}
    .pill.structured_difference {{ background: #9e5207; }}
    .pill.text_difference {{ background: #115fb7; }}
    .pill.binary_difference {{ background: #7252bf; }}
    .pill.structured_parse_error, .pill.text_decode_error {{ background: #ba3131; }}
    .index-info {{ margin-top: 6px; color: #546a8e; font-size: 12px; }}
    #viewMeta {{
      margin: 0 0 8px;
      border: 1px solid #dde8fa;
      border-radius: 10px;
      background: linear-gradient(180deg, #fafdff 0%, #f6faff 100%);
      padding: 9px;
      max-height: 180px;
      overflow: auto;
    }}
    .diff-card {{
      border: 1px solid #d9e4f8;
      border-radius: 10px;
      background: #fcfeff;
      margin-bottom: 8px;
      overflow: hidden;
      box-shadow: var(--card-shadow-soft);
    }}
    .diff-card > summary {{
      list-style: none;
      cursor: pointer;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      padding: 8px 10px;
      background: linear-gradient(180deg, #f7fbff, #f1f7ff);
      border-bottom: 1px solid #e4ecfb;
    }}
    .summary-left {{
      display: flex;
      align-items: center;
      gap: 8px;
      min-width: 0;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }}
    .summary-right {{ color: #60789f; font-size: 12px; font-weight: 700; }}
    .meta-grid {{
      display: grid;
      grid-template-columns: 1fr;
      gap: 6px;
      padding: 9px 10px;
      border-bottom: 1px dashed #d9e6fb;
      font-size: 12px;
    }}
    .structured-panels {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px;
      margin: 8px 10px;
    }}
    .structured-panel {{
      border: 1px solid #dfe9f8;
      border-radius: 10px;
      background: #fafdff;
      overflow: hidden;
    }}
    .structured-panel .hd {{
      background: linear-gradient(180deg, #edf4ff 0%, #e7f1ff 100%);
      border-bottom: 1px solid #d6e3f8;
      padding: 6px 8px;
      font-size: 12px;
      color: #466595;
      font-weight: 600;
    }}
    .structured-panel pre {{
      margin: 0;
      padding: 8px;
      height: 280px;
      overflow: auto;
      background: #fcfeff;
    }}
    .structured-panel pre .line-hit {{
      display: block;
      margin: 0 -8px;
      padding: 0 8px;
      background: linear-gradient(90deg, #ffd7de, #ffedf0);
      border-left: 5px solid #cf2340;
      box-shadow: inset 0 0 0 1px #ffc8d1;
      animation: lineHitPulse 1s ease-out;
    }}
    .structured-panel pre.focus {{
      outline: 2px solid #9ec2f3;
      box-shadow: inset 0 0 0 1px #d9e8ff;
      background: #f6fbff;
    }}
    .sync-scroll-track {{
      display: flex; align-items: stretch; justify-content: center; align-self: end;
      background: #edf3ff; border-left: 1px solid #d8e3f3; border-right: 1px solid #d8e3f3;
      position: relative; cursor: pointer; padding: 0 2px;
    }}
    .sync-scroll-track-inner {{
      width: 4px; background: #d8e3f4; border-radius: 4px; position: relative; flex: 1; margin: 4px 0;
    }}
    .sync-scroll-thumb {{
      position: absolute; left: 50%; transform: translateX(-50%); width: 10px; min-height: 28px;
      background: linear-gradient(180deg,#bfd1ea,#9db8da); border-radius: 5px; border: 1px solid #edf3ff;
      cursor: pointer; transition: background .12s ease;
    }}
    .sync-scroll-thumb:hover {{ background: linear-gradient(180deg,#a8c0e0,#89a9d1); }}
    .structured-diff-row,
    .text-diff-row {{
      cursor: pointer;
      transition: background-color .12s ease, box-shadow .12s ease;
    }}
    .structured-diff-row:hover,
    .text-diff-row:hover {{
      background: #eef5ff;
    }}
    .structured-diff-row.active,
    .text-diff-row.active {{
      background: #deecff;
      box-shadow: inset 3px 0 0 #2f76d2;
    }}
    .loc-ok {{
      color: #b11e37;
      font-weight: 600;
    }}
    @keyframes lineHitPulse {{
      0% {{ background: #ffb8c5; }}
      100% {{ background: linear-gradient(90deg, #ffd7de, #ffedf0); }}
    }}
    .hunk .ctx {{ background: #f8fbff; }}
    .hunk .del {{ background: #fff1f3; }}
    .hunk .add {{ background: #edf9ef; }}
    .hunk .rep {{ background: #fff8ea; }}
    .char-del {{
      background: #ffdfe2;
      border-bottom: 1px solid #d45768;
      border-radius: 3px;
      padding: 0 1px;
    }}
    .char-add {{
      background: #daf4de;
      border-bottom: 1px solid #1b8a36;
      border-radius: 3px;
      padding: 0 1px;
    }}
    .detail-toolbar {{
      display: flex;
      align-items: center;
      gap: 12px;
      font-size: 12px;
      color: #50688f;
      margin-bottom: 8px;
      font-weight: 600;
    }}
    .detail-toolbar input[type="checkbox"] {{ vertical-align: middle; }}
    .ln {{ width: 62px; color: #6680a6; }}
    pre {{
      margin: 8px 10px;
      border: 1px solid #e7eefc;
      border-radius: 9px;
      background: #fbfdff;
      padding: 8px;
      max-height: 260px;
      overflow: auto;
    }}
    .filters {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 8px 12px;
      font-size: 12px;
      color: #35507b;
    }}
    .filters .mono {{ color: #1f3b66; }}
    /* 滚动条样式（与页面风格一致） */
    .table-wrap,
    .tree-body,
    .tree-scroll,
    pre,
    #viewMeta,
    #viewDetail {{
      scrollbar-width: thin;
      scrollbar-color: #9eb6d8 #edf3ff;
    }}
    .table-wrap::-webkit-scrollbar,
    .tree-body::-webkit-scrollbar,
    .tree-scroll::-webkit-scrollbar,
    pre::-webkit-scrollbar,
    #viewMeta::-webkit-scrollbar,
    #viewDetail::-webkit-scrollbar {{
      width: 10px;
      height: 10px;
    }}
    .table-wrap::-webkit-scrollbar-track,
    .tree-body::-webkit-scrollbar-track,
    .tree-scroll::-webkit-scrollbar-track,
    pre::-webkit-scrollbar-track,
    #viewMeta::-webkit-scrollbar-track,
    #viewDetail::-webkit-scrollbar-track {{
      background: #edf3ff;
      border-radius: 10px;
    }}
    .table-wrap::-webkit-scrollbar-thumb,
    .tree-body::-webkit-scrollbar-thumb,
    .tree-scroll::-webkit-scrollbar-thumb,
    pre::-webkit-scrollbar-thumb,
    #viewMeta::-webkit-scrollbar-thumb,
    #viewDetail::-webkit-scrollbar-thumb {{
      background: linear-gradient(180deg, #bfd1ea 0%, #9db8da 100%);
      border-radius: 10px;
      border: 2px solid #edf3ff;
    }}
    .table-wrap::-webkit-scrollbar-thumb:hover,
    .tree-body::-webkit-scrollbar-thumb:hover,
    .tree-scroll::-webkit-scrollbar-thumb:hover,
    pre::-webkit-scrollbar-thumb:hover,
    #viewMeta::-webkit-scrollbar-thumb:hover,
    #viewDetail::-webkit-scrollbar-thumb:hover {{
      background: linear-gradient(180deg, #a8c0e0 0%, #89a9d1 100%);
    }}
    /* 全局字体/字重统一（更柔和，覆盖按钮、表头、表单标签等） */
    th,
    h1,
    h2,
    h3,
    .summary-right,
    .detail-toolbar,
    .tree-search,
    .metric .k {{
      font-weight: 500;
    }}
    button,
    .btn,
    .small {{
      font-weight: 400;
    }}
    th {{
      font-weight: 700;
    }}
    input[type="text"],
    select,
    td,
    .hint,
    .meta {{
      font-weight: 400;
    }}
    .metric .v {{
      font-weight: 600;
    }}
    @media (max-width: 1600px) {{
      .metrics {{ grid-template-columns: repeat(5, minmax(130px, 1fr)); }}
      .grid-3 {{ grid-template-columns: 1fr; }}
      .index-layout {{ grid-template-columns: 1fr; }}
      .tree-scroll, .list-scroll {{ height: 420px; }}
    }}
    @keyframes panelRise {{
      0% {{ opacity: 0; transform: translateY(6px); }}
      100% {{ opacity: 1; transform: translateY(0); }}
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <nav class="side-nav" id="sideNav">
      <div class="nav-title">目录导航</div>
      <a href="#sec-summary">汇总指标</a>
      <a href="#sec-input">输入与筛选</a>
      <a href="#sec-distribution">类型分布</a>
      <a href="#sec-hotfiles">高频差异文件</a>
      <a href="#sec-index">文件索引</a>
      <a href="#sec-locate">定位详情</a>
      <a href="#sec-details">差异详情</a>
    </nav>
    <div class="main-content">
    <section class="panel" id="sec-summary">
      <h1>A/B 深度比对报告</h1>
      <div class="meta">
        <div>开始: <span class="mono">{html.escape(str(meta.get("started_at", "-")))}</span></div>
        <div>结束: <span class="mono">{html.escape(str(meta.get("finished_at", "-")))}</span></div>
        <div>耗时(秒): <span class="mono">{html.escape(str(meta.get("elapsed_seconds", "-")))}</span></div>
        <div>版本: <span class="mono">{html.escape(str(meta.get("version", "-")))}</span></div>
      </div>
      <div class="metrics">{metric_html}</div>
    </section>

    <section class="panel" id="sec-input">
      <h2>输入与筛选</h2>
      <div class="filters">
        <div>A目录: <span class="mono">{html.escape(str(inp.get("a_dir", "-")))}</span></div>
        <div>B目录: <span class="mono">{html.escape(str(inp.get("b_dir", "-")))}</span></div>
        <div>是否解压压缩包: <span class="mono">{html.escape(str(inp.get("extract_archives", "-")))}</span></div>
        <div>路径关键字: <span class="mono">{html.escape(str(filters.get("path_keyword", "")))}</span></div>
        <div>扩展名白名单: <span class="mono">{html.escape(json.dumps(filters.get("include_extensions", []), ensure_ascii=False))}</span></div>
        <div>文件名前缀白名单: <span class="mono">{html.escape(json.dumps(filters.get("include_prefixes", []), ensure_ascii=False))}</span></div>
        <div>文件名前缀黑名单: <span class="mono">{html.escape(json.dumps(filters.get("exclude_prefixes", []), ensure_ascii=False))}</span></div>
        <div>目录白名单: <span class="mono">{html.escape(json.dumps(filters.get("include_dirs", []), ensure_ascii=False))}</span></div>
        <div>Glob黑名单: <span class="mono">{html.escape(json.dumps(filters.get("exclude_globs", []), ensure_ascii=False))}</span></div>
        <div>目录黑名单: <span class="mono">{html.escape(json.dumps(filters.get("exclude_dirs", []), ensure_ascii=False))}</span></div>
      </div>
    </section>

    <section class="panel grid-3" id="sec-distribution">
      <div>
        <h2>类型分布</h2>
        <div class="table-wrap">{type_breakdown_html}</div>
      </div>
      <div>
        <h2>高频扩展名</h2>
        <div class="table-wrap">{ext_html}</div>
      </div>
      <div>
        <h2>高频差异目录</h2>
        <div class="table-wrap">{dir_html}</div>
      </div>
    </section>

    <section class="panel" id="sec-hotfiles">
      <h2>高频差异文件（按差异强度排序）</h2>
      <div class="table-wrap">{hot_files_html}</div>
    </section>

    <section class="panel" id="sec-index">
      <h2>文件索引</h2>
      <div class="toolbar">
        <input id="idxKw" type="text" placeholder="按路径或定位标识关键字筛选..." />
        <select id="idxType">
          <option value="all">全部状态/类型</option>
          <option value="identical">一致</option>
          <option value="different">存在差异</option>
          <option value="only_in_a">仅A存在</option>
          <option value="only_in_b">仅B存在</option>
          <option value="text_difference">文本差异</option>
          <option value="structured_difference">结构化差异</option>
          <option value="binary_difference">二进制差异</option>
          <option value="structured_parse_error">结构化解析异常</option>
          <option value="text_decode_error">文本解码异常</option>
          <option value="format_only_difference">仅格式差异</option>
        </select>
        <input id="idxExt" type="text" placeholder=".xml" />
        <input id="idxLimit" type="text" value="5000" />
        <button class="btn" id="reloadIdxBtn">刷新索引</button>
      </div>
      <div class="index-layout">
        <div class="tree-scroll">
          <div class="tree-search">
            <input id="dirSearch" type="text" placeholder="目录树搜索，如 tax/monthly 或 invoice" />
            <input id="idxDir" type="text" placeholder="目录前缀过滤（可留空）" />
          </div>
          <div class="tree-body" id="dirTree"></div>
        </div>
        <div class="table-wrap list-scroll">
          <table id="idxTable">
            <thead><tr><th>状态</th><th>路径</th><th>定位/预览</th><th>操作</th></tr></thead>
            <tbody></tbody>
          </table>
        </div>
      </div>
      <div class="index-info" id="idxInfo"></div>
    </section>

    <section class="panel" id="sec-locate">
      <h2>定位详情</h2>
      <div id=”viewMeta” class=”mono”></div>
      <div id=”viewDetail” class=”hint”></div>
    </section>

    <section class="panel" id="sec-details">
      <h2>差异详情</h2>
      <div class="detail-toolbar">
        <button class="small ghost" id="expandBtn">展开全部详情</button>
        <label><input id="onlyChangedRows" type="checkbox" checked /> 仅显示文本分段中的变化行</label>
        <span>替换行已启用行内字符级高亮。</span>
      </div>
      {detail_html}
    </section>
    </div><!-- .main-content -->
  </div>

  <script>
    // -- side navigation --------------------------------------------------
    (function() {{
      const navLinks = document.querySelectorAll(".side-nav a");
      const sections = [];
      for (const link of navLinks) {{
        const id = link.getAttribute("href");
        if (id && id.startsWith("#")) {{
          const el = document.getElementById(id.slice(1));
          if (el) sections.push({{ link, section: el }});
        }}
      }}
      function setActive(id) {{
        for (const link of navLinks) {{
          link.classList.toggle("active", link.getAttribute("href") === "#" + id);
        }}
      }}
      // Click — smooth scroll, lock active to prevent scroll handler override.
      let navLocked = false;
      for (const {{ link, section }} of sections) {{
        link.addEventListener("click", (e) => {{
          e.preventDefault();
          navLocked = true;
          setActive(section.id);
          section.scrollIntoView({{ behavior: "smooth", block: "start" }});
          setTimeout(() => {{ navLocked = false; }}, 800);
        }});
      }}
      // Scroll — update active (skip when locked by click).
      let scrollTicking = false;
      window.addEventListener("scroll", () => {{
        if (scrollTicking || navLocked) return;
        scrollTicking = true;
        requestAnimationFrame(() => {{
          let current = "";
          const viewMiddle = window.scrollY + window.innerHeight * 0.3;
          for (const {{ section }} of sections) {{
            if (section.offsetTop <= viewMiddle) {{
              current = section.id;
            }}
          }}
          if (current) setActive(current);
          scrollTicking = false;
        }});
      }});
    }})();

    const idxKw = document.getElementById("idxKw");
    const idxType = document.getElementById("idxType");
    const idxDir = document.getElementById("idxDir");
    const idxExt = document.getElementById("idxExt");
    const idxLimit = document.getElementById("idxLimit");
    const idxInfo = document.getElementById("idxInfo");
    const idxTableBody = document.querySelector("#idxTable tbody");
    const reloadIdxBtn = document.getElementById("reloadIdxBtn");
    const dirSearch = document.getElementById("dirSearch");
    const dirTree = document.getElementById("dirTree");
    const viewMeta = document.getElementById("viewMeta");
    const viewDetail = document.getElementById("viewDetail");
    const expandBtn = document.getElementById("expandBtn");
    const onlyChangedRows = document.getElementById("onlyChangedRows");
    const detailRows = {rows_json};
    const localFileItems = {file_index_json};
    const diffPathToCard = new Map(detailRows.map(r => [String(r.path || ""), "diff-" + String(r.id || "")]));
    let currentDiffRows = [];
    let currentFilteredTotal = 0;
    let currentTreeData = {{ count: 0, diff_count: 0, ok_count: 0, children: [], files: [] }};
    const expandedTreePaths = new Set();

    function esc(text) {{
      return String(text ?? "")
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;");
    }}

    function typeLabelZh(rawType) {{
      const t = String(rawType || "").toLowerCase();
      const map = {{
        "text_difference": "文本差异",
        "structured_difference": "结构化差异",
        "binary_difference": "二进制差异",
        "structured_parse_error": "结构化解析异常",
        "text_decode_error": "文本解码异常",
        "format_only_difference": "仅格式差异",
        "different": "存在差异",
        "identical": "一致",
        "only_in_a": "仅A存在",
        "only_in_b": "仅B存在",
      }};
      return map[t] || String(rawType || "-");
    }}

    function normalizeDir(text) {{
      return String(text || "").trim().toLowerCase().replaceAll("\\\\", "/").replace(/^\\/+|\\/+$/g, "");
    }}

    function getLimitValue() {{
      const raw = String(idxLimit?.value || "").trim();
      const n = Number(raw);
      if (!Number.isFinite(n) || n <= 0) return 5000;
      return Math.min(200000, Math.max(1, Math.floor(n)));
    }}

    function resolveReportContext() {{
      const q = new URLSearchParams(window.location.search || "");
      const ctx = {{
        outputDir: String(q.get("output_dir") || "").trim(),
        runId: String(q.get("run_id") || "").trim(),
        batchRunId: String(q.get("batch_run_id") || "").trim(),
        sampleId: String(q.get("sample_id") || "").trim(),
        reportHtml: String(q.get("report_html") || "").trim(),
      }};
      if (ctx.reportHtml) {{
        const normalized = ctx.reportHtml.replaceAll("\\\\", "/");
        let m = normalized.match(/^(.*)\\/(batch_[^\\/]+)\\/samples\\/([^\\/]+)\\/report\\.html$/i);
        if (m) {{
          // Prefer path-derived context, because URL query may carry stale output_dir/run_id.
          ctx.outputDir = String(m[1] || "").trim();
          ctx.batchRunId = String(m[2] || "").trim();
          ctx.sampleId = String(m[3] || "").trim();
          ctx.runId = "";
        }} else {{
          m = normalized.match(/^(.*)\\/(run_[^\\/]+)\\/report\\.html$/i);
          if (m) {{
            ctx.outputDir = String(m[1] || "").trim();
            ctx.runId = String(m[2] || "").trim();
            ctx.batchRunId = "";
            ctx.sampleId = "";
          }}
        }}
      }}
      ctx.isBatch = !!(ctx.batchRunId && ctx.sampleId);
      ctx.ready = !!(ctx.outputDir && (ctx.isBatch || ctx.runId));
      return ctx;
    }}

    const reportCtx = resolveReportContext();

    function buildStatusTags(item, status, diffType) {{
      const tags = [];
      const seen = new Set();
      const add = (raw) => {{
        const t = String(raw || "").trim().toLowerCase();
        if (!t || seen.has(t)) return;
        seen.add(t);
        tags.push(t);
      }};
      const rawTags = Array.isArray(item?.status_tags) ? item.status_tags : [];
      for (const t of rawTags) add(t);
      if (diffType && diffType !== "different" && diffType !== status) add(diffType);
      if (diffType === "structured_difference" || diffType === "format_only_difference") add("text_difference");
      if (diffType === "binary_difference") {{
        const h = Number(item?.readable_hunk_count || 0);
        if (Number.isFinite(h) && h > 0) add("text_difference");
      }}
      if (status === "identical" || status === "only_in_a" || status === "only_in_b") add(status);
      const concrete = new Set([
        "text_difference",
        "structured_difference",
        "binary_difference",
        "structured_parse_error",
        "text_decode_error",
        "format_only_difference",
      ]);
      if (status === "different") {{
        if (!tags.some(t => concrete.has(t))) add("different");
      }} else if (status) {{
        add(status);
      }}
      if (!tags.length) add(diffType || status || "different");
      return tags;
    }}

    function normalizeLocalItems(items) {{
      const out = [];
      for (const row of (Array.isArray(items) ? items : [])) {{
        if (!row || typeof row !== "object") continue;
        const status = String(row.status || "different").toLowerCase();
        const diffType = String(row.diff_type || row.type || status || "different").toLowerCase();
        out.push({{
          ...row,
          path: String(row.path || ""),
          status,
          diff_type: diffType,
          type: row.type || diffType,
          quick_locator: String(row.quick_locator || ""),
          status_tags: buildStatusTags(row, status, diffType),
        }});
      }}
      return out;
    }}

    const localItemsNorm = normalizeLocalItems(localFileItems);

    function filterLocalItems(items) {{
      const kw = String(idxKw?.value || "").trim().toLowerCase();
      const dt = String(idxType?.value || "all").trim().toLowerCase();
      let ex = String(idxExt?.value || "").trim().toLowerCase();
      const dirNorm = normalizeDirPath(idxDir?.value || "");
      const rootOnly = dirNorm === "__root__";
      if (ex && !ex.startsWith(".")) ex = "." + ex;
      const out = [];
      for (const item of (items || [])) {{
        const path = String(item.path || "");
        const locator = String(item.quick_locator || "");
        const status = String(item.status || "different").toLowerCase();
        const dtype = String(item.diff_type || item.type || status).toLowerCase();
        const tags = new Set(buildStatusTags(item, status, dtype));
        const suffix = (path.includes(".") ? ("." + path.split(".").pop()) : "").toLowerCase();
        const pathNorm = path.replaceAll("\\\\", "/").toLowerCase();
        if (kw && !path.toLowerCase().includes(kw) && !locator.toLowerCase().includes(kw)) continue;
        if (dt && dt !== "all") {{
          if (["identical", "different", "only_in_a", "only_in_b"].includes(dt)) {{
            if (status !== dt) continue;
          }} else if (!tags.has(dt) && dtype !== dt) {{
            continue;
          }}
        }}
        if (ex && suffix !== ex) continue;
        if (rootOnly) {{
          if (pathNorm.includes("/")) continue;
        }} else if (dirNorm) {{
          if (!(pathNorm === dirNorm || pathNorm.startsWith(dirNorm + "/") || pathNorm.startsWith(dirNorm + "!/"))) {{
            continue;
          }}
        }}
        out.push(item);
      }}
      return out;
    }}

    function buildDirTreeFromItems(items) {{
      const root = {{ name: "", path: "", count: 0, diff_count: 0, ok_count: 0, files: [], children: {{}} }};
      const dirPathOf = (p) => {{
        const s = String(p || "").replaceAll("\\\\", "/");
        if (!s.includes("/")) return "";
        return s.slice(0, s.lastIndexOf("/"));
      }};
      for (const item of (items || [])) {{
        const path = String(item.path || "");
        if (!path) continue;
        const status = String(item.status || "different").toLowerCase();
        const isDiff = status !== "identical";
        const dirPath = dirPathOf(path);
        const fileName = path.includes("/") ? path.slice(path.lastIndexOf("/") + 1) : path;
        root.count += 1;
        if (isDiff) root.diff_count += 1; else root.ok_count += 1;
        let cursor = root;
        const parts = dirPath ? dirPath.split("/").filter(Boolean) : [];
        const acc = [];
        for (const part of parts) {{
          acc.push(part);
          const key = acc.join("/");
          if (!cursor.children[part]) {{
            cursor.children[part] = {{
              name: part, path: key, count: 0, diff_count: 0, ok_count: 0, files: [], children: {{}}
            }};
          }}
          cursor = cursor.children[part];
          cursor.count += 1;
          if (isDiff) cursor.diff_count += 1; else cursor.ok_count += 1;
        }}
        cursor.files.push({{
          name: fileName,
          path,
          count: 1,
          diff_count: isDiff ? 1 : 0,
          ok_count: isDiff ? 0 : 1,
          files: [],
          children: [],
        }});
      }}

      function serialize(node) {{
        const childrenMap = node.children || {{}};
        let children = Object.keys(childrenMap).sort((a, b) => a.localeCompare(b)).map(k => serialize(childrenMap[k]));
        let files = (Array.isArray(node.files) ? node.files : []).slice().sort((a, b) =>
          String(a.name || "").localeCompare(String(b.name || ""), undefined, {{ sensitivity: "base" }})
        );
        if (children.length && files.length) {{
          const byPath = new Map(children.map(c => [String(c.path || ""), c]));
          const merged = [];
          for (const f of files) {{
            const fp = String(f.path || "");
            const target = byPath.get(fp + "!");
            if (!target || byPath.has(fp)) {{
              merged.push(f);
              continue;
            }}
            target.name = f.name || target.name;
            target.path = fp;
            target.count = Number(target.count || 0) + Number(f.count || 0);
            target.diff_count = Number(target.diff_count || 0) + Number(f.diff_count || 0);
            target.ok_count = Number(target.ok_count || 0) + Number(f.ok_count || 0);
            target.has_diff = Number(target.diff_count || 0) > 0;
          }}
          files = merged;
          children = children.slice().sort((a, b) => String(a.name || "").localeCompare(String(b.name || ""), undefined, {{ sensitivity: "base" }}));
        }}
        return {{
          name: node.name || "",
          path: node.path || "",
          count: Number(node.count || 0),
          diff_count: Number(node.diff_count || 0),
          ok_count: Number(node.ok_count || 0),
          files,
          root_files: (String(node.path || "") === "") ? files : [],
          has_diff: Number(node.diff_count || 0) > 0,
          children,
        }};
      }}
      return serialize(root);
    }}

    function itemStates(item) {{
      const status = String(item.status || "").toLowerCase();
      const diffType = String(item.diff_type || item.type || "").toLowerCase();
      const sourceTags = Array.isArray(item.status_tags) && item.status_tags.length
        ? item.status_tags
        : [status, diffType].filter(Boolean);
      const seen = new Set();
      const tags = [];
      for (const tagRaw of sourceTags) {{
        const tag = String(tagRaw || "").toLowerCase();
        if (!tag || seen.has(tag)) continue;
        seen.add(tag);
        tags.push(tag);
      }}
      if (!tags.length) tags.push(diffType || status || "different");
      const concrete = new Set([
        "text_difference",
        "structured_difference",
        "binary_difference",
        "structured_parse_error",
        "text_decode_error",
        "format_only_difference",
      ]);
      const finalTags = (tags.includes("different") && tags.some(tag => concrete.has(tag)))
        ? tags.filter(tag => tag !== "different")
        : tags;
      return finalTags.map(tag => ({{ cls: tag, text: typeLabelZh(tag) }}));
    }}

    function previewText(item) {{
      const status = String(item.status || "").toLowerCase();
      const dtype = String(item.diff_type || item.type || "").toLowerCase();
      if (status === "identical") return "文件内容一致";
      if (status === "only_in_a") return "仅A目录存在该文件";
      if (status === "only_in_b") return "仅B目录存在该文件";
      if (dtype === "text_difference") {{
        return (item.quick_locator || "-") + "\\n" + ((item.diff_preview || [])[0] || "");
      }}
      if (dtype === "structured_difference") {{
        return (item.quick_locator || "-") + "\\n" + "parser=" + (item.parser || "-") + " diff_count=" + (item.diff_count || "-");
      }}
      if (dtype === "binary_difference") {{
        const l = item.readable_first_change_left_line ?? "-";
        const r = item.readable_first_change_right_line ?? "-";
        return (item.quick_locator || "-") + "\\n" + `text:A${{l}} B${{r}}`;
      }}
      return item.quick_locator || "-";
    }}

    function preferredStructuredRow(card) {{
      const rows = Array.from(card.querySelectorAll(".structured-diff-row"));
      if (!rows.length) return null;
      return rows.find(r => {{
        const leftLine = String(r.getAttribute("data-left-line") || "").trim();
        const rightLine = String(r.getAttribute("data-right-line") || "").trim();
        if (leftLine || rightLine) return true;
        const path = String(r.getAttribute("data-path") || "").trim();
        return !!path && path !== "-";
      }}) || rows[0];
    }}

    function preferredTextRow(card) {{
      const rows = Array.from(card.querySelectorAll(".text-diff-row"));
      if (!rows.length) return null;
      return rows.find(r => (r.getAttribute("data-tag") || "") !== "context") || rows[0];
    }}

    function openAndLocateDiff(card, behavior = "smooth") {{
      if (!card) return;
      card.open = true;
      card.scrollIntoView({{ block: "start", behavior }});
      // Auto-enable "仅看变更行" so the user sees changed lines immediately without context noise.
      if (onlyChangedRows && !onlyChangedRows.checked) {{
        onlyChangedRows.checked = true;
        applyOnlyChangedRows();
      }}
      const runLocate = () => {{
        const sRow = preferredStructuredRow(card);
        if (sRow) {{
          sRow.click();
          return;
        }}
        const tRow = preferredTextRow(card);
        if (tRow) tRow.click();
      }};
      requestAnimationFrame(() => requestAnimationFrame(runLocate));
    }}

    function syncStructuredScroll() {{
      for (const container of document.querySelectorAll(".structured-panels")) {{
        const panels = container.querySelectorAll(".structured-panel");
        if (panels.length !== 2) continue;
        const leftPre = panels[0].querySelector("pre");
        const rightPre = panels[1].querySelector("pre");
        if (!leftPre || !rightPre) continue;
        leftPre.style.height = "280px";
        rightPre.style.height = "280px";
        // Inject track if missing and switch to 3-column layout.
        let track = container.querySelector(".sync-scroll-track");
        if (!track) {{
          track = document.createElement("div"); track.className = "sync-scroll-track";
          track.title = "拖动同步滚动 A/B 窗口";
          track.innerHTML = "<div class='sync-scroll-track-inner'><div class='sync-scroll-thumb'></div></div>";
          container.insertBefore(track, panels[1]);
          container.style.gridTemplateColumns = "1fr 20px 1fr";
        }}
        track.style.height = "280px";
        const inner = track.querySelector(".sync-scroll-track-inner");
        const thumb = track.querySelector(".sync-scroll-thumb");
        if (!inner || !thumb) continue;
        const update = () => {{
          const lm = Math.max(1, leftPre.scrollHeight - leftPre.clientHeight);
          const rm = Math.max(1, rightPre.scrollHeight - rightPre.clientHeight);
          const pct = (leftPre.scrollTop/lm + rightPre.scrollTop/rm) / 2;
          const idealH = Math.round(Math.min(1, Math.max(.08, inner.clientHeight / Math.max(1, Math.max(leftPre.scrollHeight, rightPre.scrollHeight)))) * inner.clientHeight);
          const thumbH = Math.min(inner.clientHeight * 0.8, Math.max(20, idealH));
          thumb.style.height = thumbH + "px";
          const maxT = Math.max(0, inner.clientHeight - thumbH);
          thumb.style.top = (pct * maxT) + "px";
        }};
        leftPre.addEventListener("scroll", update, {{passive:true}});
        rightPre.addEventListener("scroll", update, {{passive:true}});
        let d=false, y=0, t=0;
        thumb.addEventListener("mousedown", (e) => {{ d=true; y=e.clientY; t=parseFloat(thumb.style.top)||0; e.preventDefault(); }});
        document.addEventListener("mousemove", (e) => {{
          if (!d) return;
          const maxT = Math.max(0, inner.clientHeight - thumb.clientHeight);
          const nt = Math.max(0, Math.min(maxT, t + e.clientY - y));
          thumb.style.top = nt + "px";
          const pct = maxT>0 ? nt/maxT : 0;
          leftPre.scrollTop = pct * Math.max(0, leftPre.scrollHeight - leftPre.clientHeight);
          rightPre.scrollTop = pct * Math.max(0, rightPre.scrollHeight - rightPre.clientHeight);
        }});
        document.addEventListener("mouseup", () => {{ d=false; }});
        update();
        new ResizeObserver(() => update()).observe(leftPre);
      }}
    }}

    function renderContentView(diff) {{
      const left = diff.left_content || {{}};
      const right = diff.right_content || {{}};
      function modeLabel(side) {{
        const m = String(side.mode || "").toLowerCase();
        if (m === "structured") return "结构化内容";
        if (m === "text") return "文本内容";
        if (m === "binary") return "二进制可读预览";
        return "内容预览";
      }}
      function sideHtml(title, side) {{
        const exists = !!side.exists;
        const content = exists ? (String(side.content || "").trim() || "(空内容)") : "(该侧无文件)";
        return "<div class='structured-panel'>"
          + `<div class='hd'>${{esc(title)}}（${{esc(modeLabel(side))}}）</div>`
          + `<pre class='mono' style='height:280px'>${{esc(content)}}</pre>`
          + "</div>";
      }}
      viewDetail.innerHTML =
        "<div class='structured-panels' style='grid-template-columns:1fr 20px 1fr'>"
        + sideHtml("A 文件内容", left)
        + "<div class='sync-scroll-track' style='height:280px' title='拖动同步滚动 A/B 窗口'><div class='sync-scroll-track-inner'><div class='sync-scroll-thumb'></div></div></div>"
        + sideHtml("B 文件内容", right)
        + "</div>";
      syncStructuredScroll();
    }}

    function normalizeDirPath(value) {{
      return String(value || "")
        .trim()
        .replaceAll("\\\\", "/")
        .replace(/^\\/+|\\/+$/g, "")
        .toLowerCase();
    }}

    function applyDirTreeActive() {{
      const selected = normalizeDirPath(idxDir?.value || "");
      for (const row of dirTree.querySelectorAll(".tree-row[data-dir]")) {{
        const dir = normalizeDirPath(row.getAttribute("data-dir") || "");
        if (dir === selected) row.classList.add("active");
        else row.classList.remove("active");
      }}
    }}

    function isTreeNodeMatched(node, searchKw) {{
      if (!searchKw) return true;
      const name = String(node.name || "").toLowerCase();
      const path = String(node.path || "").toLowerCase();
      if (name.includes(searchKw) || path.includes(searchKw)) return true;
      for (const fileNode of (node.files || [])) {{
        if (isTreeNodeMatched(fileNode, searchKw)) return true;
      }}
      for (const child of (node.children || [])) {{
        if (isTreeNodeMatched(child, searchKw)) return true;
      }}
      return false;
    }}

    function renderDirTree(tree) {{
      currentTreeData = tree || {{ count: 0, diff_count: 0, ok_count: 0, children: [] }};
      dirTree.innerHTML = "";
      const total = (currentTreeData && typeof currentTreeData.count === "number") ? currentTreeData.count : 0;
      const searchKw = normalizeDirPath(dirSearch?.value || "");

      function setExpandedBranch(pathNorm) {{
        expandedTreePaths.clear();
        const norm = String(pathNorm || "").trim();
        if (!norm) return;
        const parts = norm.split("/").filter(Boolean);
        const acc = [];
        for (const part of parts) {{
          acc.push(part);
          expandedTreePaths.add(acc.join("/"));
        }}
      }}

      function makeRow(node, depth, expanded, hasChildren) {{
        const path = String(node.path || "");
        const pathLower = path.toLowerCase();
        const row = document.createElement("div");
        row.className = "tree-row";
        row.setAttribute("data-dir", path);
        const diffCount = Number(node.diff_count || 0);
        const totalCount = Number(node.count || 0);
        const okCount = Number(node.ok_count ?? Math.max(0, totalCount - diffCount));
        const isArchiveLayer = /(\.zip|\.rar|\.7z|\.tar|\.tgz|\.gz)$/i.test(pathLower);
        const showCount = hasChildren || !path || isArchiveLayer;
        if (diffCount > 0) row.classList.add("has-diff");
        else if (totalCount > 0) row.classList.add("all-ok");
        row.style.paddingLeft = `${{6 + depth * 12}}px`;
        const icon = hasChildren ? (expanded ? "v" : ">") : "";
        row.innerHTML =
          `<span class="tree-left">`
          + `<span class="tree-toggle ${{hasChildren ? "" : "empty"}}">${{icon}}</span>`
          + `<span class="name">${{esc(node.name || "")}}</span>`
          + `</span>`
          + (showCount
            ? (`<span class="cnt">`
              + `<span class="diff">${{esc(diffCount)}}</span><span class="sep">/</span>`
              + `<span class="same">${{esc(okCount)}}</span><span class="sep">/</span>`
              + `<span class="total">${{esc(totalCount)}}</span>`
              + `</span>`)
            : "");
        row.addEventListener("click", async () => {{
          const isFileNode = !hasChildren;
          const norm = normalizeDirPath(path);
          if (hasChildren && !searchKw) {{
            if (expandedTreePaths.has(norm)) {{
              expandedTreePaths.clear();
            }} else {{
              setExpandedBranch(norm);
            }}
            renderDirTree(currentTreeData);
          }}
          if (idxDir) idxDir.value = path;
          applyDirTreeActive();
          await loadDiffList();
          // Auto-click the first diff row only when a file node is clicked.
          if (isFileNode && currentDiffRows.length > 0) {{
            const firstDiff = currentDiffRows.find(x => String(x?.status || "").toLowerCase() === "different") || currentDiffRows[0];
            if (firstDiff) {{
              const idx = currentDiffRows.indexOf(firstDiff);
              const btn = idxTableBody.querySelector(`button[data-idx="${{idx}}"]`);
              if (btn) btn.click();
            }}
          }}
        }});
        return row;
      }}

      const rootDiff = Number(currentTreeData.diff_count || 0);
      const rootOk = Number(currentTreeData.ok_count ?? Math.max(0, total - rootDiff));
      dirTree.appendChild(makeRow({{ path: "", name: "(全部目录)", count: total, diff_count: rootDiff, ok_count: rootOk, children: [] }}, 0, true, false));

      function walk(nodes, depth) {{
        for (const node of (nodes || [])) {{
          if (searchKw && !isTreeNodeMatched(node, searchKw)) continue;
          const pathNorm = normalizeDirPath(node.path || "");
          const children = node.children || [];
          const files = node.files || [];
          const hasChildren = children.length + files.length > 0;
          const expanded = hasChildren && (searchKw ? true : expandedTreePaths.has(pathNorm));
          dirTree.appendChild(makeRow(node, depth, expanded, hasChildren));
          if (hasChildren && expanded) {{
            const nextNodes = [...children, ...files].sort((a, b) =>
              String(a.name || "").localeCompare(String(b.name || ""), undefined, {{ sensitivity: "base" }})
            );
            walk(nextNodes, depth + 1);
          }}
        }}
      }}
      const rootChildren = currentTreeData.children || [];
      const rootFileNodes = currentTreeData.files || currentTreeData.root_files || [];
      const rootNodes = [...rootChildren, ...rootFileNodes].sort((a, b) =>
        String(a.name || "").localeCompare(String(b.name || ""), undefined, {{ sensitivity: "base" }})
      );
      walk(rootNodes, 1);
      applyDirTreeActive();
    }}

    function buildUrl(kind) {{
      const keyword = String(idxKw?.value || "").trim();
      const diffType = String(idxType?.value || "all").trim();
      const ext = String(idxExt?.value || "").trim();
      const dirPrefix = String(idxDir?.value || "").trim();
      const limit = getLimitValue();
      if (reportCtx.isBatch) {{
        if (kind === "tree") {{
          return "/api/batch-dir-tree?output_dir=" + encodeURIComponent(reportCtx.outputDir)
            + "&batch_run_id=" + encodeURIComponent(reportCtx.batchRunId)
            + "&sample_id=" + encodeURIComponent(reportCtx.sampleId)
            + "&keyword=" + encodeURIComponent(keyword)
            + "&diff_type=" + encodeURIComponent(diffType)
            + "&ext=" + encodeURIComponent(ext);
        }}
        if (kind === "list") {{
          return "/api/batch-diff-list?output_dir=" + encodeURIComponent(reportCtx.outputDir)
            + "&batch_run_id=" + encodeURIComponent(reportCtx.batchRunId)
            + "&sample_id=" + encodeURIComponent(reportCtx.sampleId)
            + "&limit=" + encodeURIComponent(String(limit))
            + "&keyword=" + encodeURIComponent(keyword)
            + "&diff_type=" + encodeURIComponent(diffType)
            + "&ext=" + encodeURIComponent(ext)
            + "&dir_prefix=" + encodeURIComponent(dirPrefix);
        }}
      }}
      if (kind === "tree") {{
        return "/api/dir-tree?output_dir=" + encodeURIComponent(reportCtx.outputDir)
          + "&run_id=" + encodeURIComponent(reportCtx.runId)
          + "&keyword=" + encodeURIComponent(keyword)
          + "&diff_type=" + encodeURIComponent(diffType)
          + "&ext=" + encodeURIComponent(ext);
      }}
      if (kind === "list") {{
        return "/api/diff-list?output_dir=" + encodeURIComponent(reportCtx.outputDir)
          + "&run_id=" + encodeURIComponent(reportCtx.runId)
          + "&limit=" + encodeURIComponent(String(limit))
          + "&keyword=" + encodeURIComponent(keyword)
          + "&diff_type=" + encodeURIComponent(diffType)
          + "&ext=" + encodeURIComponent(ext)
          + "&dir_prefix=" + encodeURIComponent(dirPrefix);
      }}
      return "";
    }}

    async function renderIndexRows(rows) {{
      currentDiffRows = rows || [];
      idxTableBody.innerHTML = "";
      for (let idx = 0; idx < currentDiffRows.length; idx++) {{
        const item = currentDiffRows[idx];
        const states = itemStates(item);
        const stateHtml = `<div class="pill-wrap">${{states.map(st => `<span class="pill ${{esc(st.cls)}}">${{esc(st.text)}}</span>`).join("")}}</div>`;
        const status = String(item.status || "").toLowerCase();
        const actionText = status === "different" ? "定位" : "查看";
        const tr = document.createElement("tr");
        tr.className = "diff-table-row";
        tr.innerHTML = `
          <td>${{stateHtml}}</td>
          <td class="mono">${{esc(item.path)}}</td>
          <td class="mono">${{esc(previewText(item))}}</td>
          <td><button class="small ghost" data-idx="${{idx}}">${{esc(actionText)}}</button></td>`;
        idxTableBody.appendChild(tr);
      }}
      for (const btn of idxTableBody.querySelectorAll("button[data-idx]")) {{
        btn.addEventListener("click", async () => {{
          const idx = Number(btn.getAttribute("data-idx"));
          const item = currentDiffRows[idx];
          if (!item) return;
          // Highlight the clicked row.
          for (const row of idxTableBody.querySelectorAll("tr.diff-table-row")) {{
            row.classList.remove("active");
          }}
          const clickedRow = btn.closest("tr");
          if (clickedRow) clickedRow.classList.add("active");
          const status = String(item.status || "").toLowerCase();
          const path = String(item.path || "");
          if (status === "different") {{
            const cardId = diffPathToCard.get(path);
            const card = cardId ? document.getElementById(cardId) : null;
            if (card) {{
              viewMeta.textContent =
                "A文件路径: " + (item.left_actual_path || "-") + "\\n"
                + "B文件路径: " + (item.right_actual_path || "-");
              viewDetail.innerHTML = "<div class='hint'>已定位到下方“差异详情”卡片。</div>";
              openAndLocateDiff(card, "smooth");
              return;
            }}
          }}
          await loadFileView(path);
        }});
      }}
      const limitNum = getLimitValue();
      const isTruncated = Number.isFinite(limitNum) && limitNum > 0 && currentFilteredTotal > currentDiffRows.length;
      idxInfo.textContent = isTruncated
        ? `当前显示 ${{currentDiffRows.length}} / ${{currentFilteredTotal}} 条（受上限${{limitNum}}限制）`
        : `当前已显示 ${{currentDiffRows.length}} 条文件（筛选命中 ${{currentFilteredTotal}} 条）`;
    }}

    async function loadDirTree() {{
      const fallback = () => {{
        const filtered = filterLocalItems(localItemsNorm);
        renderDirTree(buildDirTreeFromItems(filtered));
      }};
      if (!reportCtx.ready) {{
        fallback();
        return;
      }}
      try {{
        const resp = await fetch(buildUrl("tree"));
        const data = await resp.json();
        if (!resp.ok) throw new Error(data.error || "load dir tree failed");
        const tree = data.tree || {{ count: 0, diff_count: 0, ok_count: 0, children: [] }};
        const remoteCount = Number(tree.count || 0);
        if (remoteCount <= 0 && (localItemsNorm?.length || 0) > 0) {{
          fallback();
          return;
        }}
        renderDirTree(tree);
      }} catch (_err) {{
        fallback();
      }}
    }}

    async function loadDiffList() {{
      const fallback = async () => {{
        const filtered = filterLocalItems(localItemsNorm);
        currentFilteredTotal = filtered.length;
        await renderIndexRows(filtered.slice(0, getLimitValue()));
      }};
      if (!reportCtx.ready) {{
        await fallback();
        return;
      }}
      try {{
        const resp = await fetch(buildUrl("list"));
        const data = await resp.json();
        if (!resp.ok) throw new Error(data.error || "load diff list failed");
        const remoteItems = Array.isArray(data.items) ? data.items : [];
        const remoteTotal = Number(data.total ?? remoteItems.length);
        if (remoteTotal <= 0 && (localItemsNorm?.length || 0) > 0) {{
          await fallback();
          return;
        }}
        currentFilteredTotal = remoteTotal;
        await renderIndexRows(remoteItems);
      }} catch (_err) {{
        await fallback();
      }}
    }}

    async function loadFileView(path) {{
      const targetPath = String(path || "").trim();
      if (!targetPath) return;
      if (!reportCtx.ready) {{
        const hit = localItemsNorm.find(x => String(x.path || "") === targetPath);
        const statusText = typeLabelZh(hit?.status || hit?.diff_type || hit?.type || "-");
        viewMeta.textContent =
          "A文件路径: " + (hit?.left_actual_path || "-") + "\\n"
          + "B文件路径: " + (hit?.right_actual_path || "-");
        viewDetail.innerHTML = "<div class='hint'>当前报告为静态上下文，无法直接读取A/B原文件内容。请从主页“报告”按钮打开，以启用内容查看。</div>";
        return;
      }}
      const url = reportCtx.isBatch
        ? ("/api/batch-file-diff?output_dir=" + encodeURIComponent(reportCtx.outputDir)
          + "&batch_run_id=" + encodeURIComponent(reportCtx.batchRunId)
          + "&sample_id=" + encodeURIComponent(reportCtx.sampleId)
          + "&path=" + encodeURIComponent(targetPath))
        : ("/api/file-diff?output_dir=" + encodeURIComponent(reportCtx.outputDir)
          + "&run_id=" + encodeURIComponent(reportCtx.runId)
          + "&path=" + encodeURIComponent(targetPath));
      const resp = await fetch(url);
      const data = await resp.json();
      if (!resp.ok) throw new Error(data.error || "load file diff failed");
      const diff = data.diff || {{}};
      viewMeta.textContent =
        "A文件路径: " + (diff.left_actual_path || "-") + "\\n"
        + "B文件路径: " + (diff.right_actual_path || "-");
      renderContentView(diff);
      const locateSection = document.getElementById("sec-locate");
      if (locateSection) locateSection.scrollIntoView({{ behavior: "smooth", block: "start" }});
    }}

    async function refreshIndex() {{
      await loadDirTree();
      await loadDiffList();
    }}

    let refreshTimer = 0;
    function scheduleRefresh() {{
      clearTimeout(refreshTimer);
      refreshTimer = setTimeout(() => {{
        refreshIndex().catch(err => {{
          idxInfo.textContent = "加载索引失败: " + String(err?.message || err);
        }});
      }}, 220);
    }}

    idxKw.addEventListener("input", scheduleRefresh);
    idxType.addEventListener("change", scheduleRefresh);
    idxExt.addEventListener("input", scheduleRefresh);
    idxDir.addEventListener("input", scheduleRefresh);
    idxLimit.addEventListener("input", scheduleRefresh);
    if (dirSearch) {{
      dirSearch.addEventListener("input", () => renderDirTree(currentTreeData));
    }}
    if (reloadIdxBtn) {{
      reloadIdxBtn.addEventListener("click", () => scheduleRefresh());
    }}
    // Force reset filters on open to avoid browser-restored stale values causing empty results.
    if (idxKw) idxKw.value = "";
    if (idxExt) idxExt.value = "";
    if (idxDir) idxDir.value = "";
    if (idxType) idxType.value = "all";
    scheduleRefresh();

    let expandedAll = false;
    expandBtn.addEventListener("click", () => {{
      expandedAll = !expandedAll;
      for (const detail of document.querySelectorAll(".diff-card")) {{
        detail.open = expandedAll;
      }}
      expandBtn.textContent = expandedAll ? "收起全部详情" : "展开全部详情";
    }});

    function applyOnlyChangedRows() {{
      const hideContext = !!(onlyChangedRows && onlyChangedRows.checked);
      for (const tr of document.querySelectorAll(".hunk tr[data-tag='context']")) {{
        tr.style.display = hideContext ? "none" : "";
      }}
    }}
    if (onlyChangedRows) {{
      onlyChangedRows.addEventListener("change", applyOnlyChangedRows);
      applyOnlyChangedRows();
    }}

    function pathTokens(pathText) {{
      const path = String(pathText || "").trim();
      const tokens = [];
      let i = 0;
      while (i < path.length) {{
        const ch = path[i];
        if (ch === "$" || ch === ".") {{
          i += 1;
          continue;
        }}
        if (ch === "[") {{
          const end = path.indexOf("]", i + 1);
          if (end < 0) break;
          let inner = path.slice(i + 1, end).trim();
          if (
            (inner.startsWith('"') && inner.endsWith('"')) ||
            (inner.startsWith("'") && inner.endsWith("'"))
          ) {{
            inner = inner.slice(1, -1);
          }}
          if (inner) tokens.push(inner);
          i = end + 1;
          continue;
        }}
        let j = i;
        while (j < path.length && path[j] !== "." && path[j] !== "[") j += 1;
        const seg = path.slice(i, j).trim();
        if (seg) tokens.push(seg);
        i = j;
      }}
      return tokens.filter(Boolean);
    }}

    function findLineByPath(rawText, pathText, valueHint) {{
      const text = String(rawText || "");
      if (!text) return -1;
      const lines = text.split("\\n");
      const tokens = pathTokens(pathText);
      const keyTokens = tokens.filter(t => !/^\\d+$/.test(t)).map(t => String(t));
      const lastKey = keyTokens.length ? keyTokens[keyTokens.length - 1] : "";

      function escapeRegExp(s) {{
        return String(s).replace(/[.*+?^$()|[\\]\\\\]/g, "\\\\$&");
      }}

      function buildHintCandidates(raw) {{
        const base = String(raw || "").replace(/\\s+/g, " ").trim();
        if (!base || base === "-") return [];
        let plain = base;
        if (
          (plain.startsWith("'") && plain.endsWith("'")) ||
          (plain.startsWith('"') && plain.endsWith('"'))
        ) {{
          plain = plain.slice(1, -1).trim();
        }}
        plain = plain.replace(/\\\\'/g, "'").replace(/\\\\"/g, '"');
        const out = new Set();
        out.add(base);
        if (plain) out.add(plain);
        out.add(`"${{base}}"`);
        out.add(base.replaceAll('"', ""));
        if (plain) {{
          out.add(`"${{plain}}"`);
          out.add(plain.replaceAll('"', ""));
        }}
        try {{
          const escJson = JSON.stringify(base);
          if (escJson.length >= 2) {{
            out.add(escJson.slice(1, -1));
          }}
          if (plain) {{
            const escPlainJson = JSON.stringify(plain);
            if (escPlainJson.length >= 2) {{
              out.add(escPlainJson.slice(1, -1));
            }}
          }}
        }} catch (e) {{}}
        return Array.from(out).filter(Boolean);
      }}

      const hintCandidates = buildHintCandidates(valueHint);

      if (lastKey && hintCandidates.length) {{
        const keyQuoted = `"${{lastKey}}"`;
        for (let i = 0; i < lines.length; i++) {{
          const line = lines[i];
          if (!line.includes(keyQuoted) && !line.includes(lastKey + ":")) continue;
          if (hintCandidates.some(h => line.includes(h))) return i;
        }}
      }}

      if (hintCandidates.length) {{
        const hitIndexes = [];
        for (let i = 0; i < lines.length; i++) {{
          const line = lines[i];
          if (hintCandidates.some(h => line.includes(h))) {{
            hitIndexes.push(i);
          }}
        }}
        if (hitIndexes.length === 1) return hitIndexes[0];
        if (hitIndexes.length > 1 && lastKey) {{
          const keyQuoted = `"${{lastKey}}"`;
          for (const idx of hitIndexes) {{
            const line = lines[idx];
            if (line.includes(keyQuoted) || line.includes(lastKey + ":")) return idx;
            for (let j = Math.max(0, idx - 2); j <= Math.min(lines.length - 1, idx + 2); j++) {{
              if (lines[j].includes(keyQuoted) || lines[j].includes(lastKey + ":")) return j;
            }}
          }}
        }}
      }}

      if (lastKey) {{
        const exactKeyRe = new RegExp(`^\\\\s*"${{escapeRegExp(lastKey)}}"\\\\s*:`);
        const idx = lines.findIndex(line => exactKeyRe.test(line));
        if (idx >= 0) return idx;
      }}

      for (const key of keyTokens.slice().reverse()) {{
        const quoted = `"${{key}}"`;
        const idx = lines.findIndex(line => line.includes(quoted));
        if (idx >= 0) return idx;
      }}

      if (lastKey) {{
        const weakRe = new RegExp(`${{escapeRegExp(lastKey)}}\\\\s*:`);
        const idx = lines.findIndex(line => weakRe.test(line));
        if (idx >= 0) return idx;
      }}

      const candidates = [pathText, ...tokens.slice().reverse()];
      for (const raw of candidates) {{
        const token = String(raw || "").trim();
        if (!token) continue;
        const idx = lines.findIndex(line => line.includes(token));
        if (idx >= 0) return idx;
      }}

      if (hintCandidates.length) {{
        for (const candidate of hintCandidates) {{
          const value = String(candidate || "").trim();
          if (!value) continue;
          const idx = lines.findIndex(line => line.includes(value));
          if (idx >= 0) return idx;
        }}
      }}
      return -1;
    }}

    function scrollPreToLine(preEl, lineNo) {{
      if (!preEl || lineNo < 0) return;
      const hit = preEl.querySelector(".line-hit");
      if (hit) {{
        const targetTop = Math.max(0, hit.offsetTop - Math.floor(preEl.clientHeight * 0.35));
        preEl.scrollTop = targetTop;
        if (typeof hit.scrollIntoView === "function") {{
          hit.scrollIntoView({{ block: "center", inline: "nearest" }});
        }}
      }} else {{
        const lineHeight = parseFloat(getComputedStyle(preEl).lineHeight || "18") || 18;
        preEl.scrollTop = Math.max(0, (lineNo - 4) * lineHeight);
      }}
      preEl.classList.add("focus");
      setTimeout(() => preEl.classList.remove("focus"), 850);
    }}

    function renderPreWithLineHighlight(preEl, rawText, lineNo) {{
      if (!preEl) return;
      const raw = String(rawText ?? "");
      const lines = raw.split("\\n");
      if (!lines.length) {{
        preEl.innerHTML = "";
        return;
      }}
      if (lineNo < 0 || lineNo >= lines.length) {{
        preEl.innerHTML = lines.map(x => esc(x)).join("\\n");
        return;
      }}
      const htmlLines = [];
      for (let i = 0; i < lines.length; i++) {{
        const value = esc(lines[i]);
        if (i === lineNo) {{
          htmlLines.push(`<span class="line-hit">${{value || "&nbsp;"}}</span>`);
        }} else {{
          htmlLines.push(value);
        }}
      }}
      preEl.innerHTML = htmlLines.join("\\n");
    }}

    function activateStructuredRow(row) {{
      const card = row.closest(".diff-card");
      if (!card) return;
      for (const active of card.querySelectorAll(".structured-diff-row.active")) {{
        active.classList.remove("active");
      }}
      row.classList.add("active");
    }}

    function setStructuredLocateHead(headEl, baseLabel, lineNo) {{
      if (!headEl) return;
      if (lineNo >= 0) {{
        headEl.innerHTML = `${{esc(baseLabel)}} <span class='loc-ok'>定位行 ${{lineNo + 1}}</span>`;
        return;
      }}
      headEl.textContent = `${{baseLabel}}（未命中）`;
    }}

    function resolveStructuredLine(rawText, pathText, valueHint, lineAttr) {{
      const raw = String(rawText || "");
      if (!raw) return -1;
      const lines = raw.split("\\n");
      const attrNum = Number(lineAttr);
      const fallback = () => findLineByPath(raw, pathText, valueHint);
      if (!Number.isFinite(attrNum) || attrNum <= 0) {{
        return fallback();
      }}
      const idx = attrNum - 1;
      if (idx < 0 || idx >= lines.length) {{
        return fallback();
      }}
      // If provided line is clearly unrelated to this path/value, fallback to heuristic locate.
      const line = String(lines[idx] || "");
      const hint = String(valueHint || "").trim();
      const tokens = pathTokens(pathText).filter(t => !/^\\d+$/.test(t));
      const lastKey = tokens.length ? String(tokens[tokens.length - 1]) : "";
      const keyQuoted = lastKey ? `"${{lastKey}}"` : "";
      const keyHit = !!(lastKey && (line.includes(keyQuoted) || line.includes(lastKey + ":")));
      const hintHit = !!(hint && line.includes(hint));
      if (hint && !hintHit && lastKey && !keyHit) {{
        const heuristic = fallback();
        if (heuristic >= 0) return heuristic;
      }}
      return idx;
    }}

    const structuredRawMap = new WeakMap();
    for (const pre of document.querySelectorAll("pre[data-structured-side]")) {{
      structuredRawMap.set(pre, String(pre.textContent || ""));
    }}

    for (const row of document.querySelectorAll(".structured-diff-row")) {{
      row.addEventListener("click", () => {{
        const card = row.closest(".diff-card");
        if (!card) return;
        card.open = true;
        const leftPre = card.querySelector("pre[data-structured-side='left']");
        const rightPre = card.querySelector("pre[data-structured-side='right']");
        const leftHead = card.querySelector("[data-structured-title='left']");
        const rightHead = card.querySelector("[data-structured-title='right']");
        const topPanel = card.querySelector(".structured-panels");
        if (topPanel) {{
          topPanel.scrollIntoView({{ block: "start", behavior: "smooth" }});
        }}
        const p = row.getAttribute("data-path") || "";
        const leftHint = row.getAttribute("data-left-hint") || "";
        const rightHint = row.getAttribute("data-right-hint") || "";
        const leftLineAttr = Number(row.getAttribute("data-left-line"));
        const rightLineAttr = Number(row.getAttribute("data-right-line"));
        activateStructuredRow(row);
        const leftLine = resolveStructuredLine(structuredRawMap.get(leftPre), p, leftHint, leftLineAttr);
        const rightLine = resolveStructuredLine(structuredRawMap.get(rightPre), p, rightHint, rightLineAttr);
        renderPreWithLineHighlight(leftPre, structuredRawMap.get(leftPre), leftLine);
        renderPreWithLineHighlight(rightPre, structuredRawMap.get(rightPre), rightLine);
        requestAnimationFrame(() => {{
          if (leftLine >= 0) scrollPreToLine(leftPre, leftLine);
          if (rightLine >= 0) scrollPreToLine(rightPre, rightLine);
        }});
        setStructuredLocateHead(leftHead, "A 结构化内容（格式化）", leftLine);
        setStructuredLocateHead(rightHead, "B 结构化内容（格式化）", rightLine);
      }});
    }}

    function activateTextRow(row) {{
      const card = row.closest(".diff-card");
      if (!card) return;
      for (const active of card.querySelectorAll(".text-diff-row.active")) {{
        active.classList.remove("active");
      }}
      row.classList.add("active");
    }}

    function setTextLocateHead(headEl, baseLabel, lineNo) {{
      if (!headEl) return;
      if (lineNo >= 0) {{
        headEl.innerHTML = `${{esc(baseLabel)}} <span class='loc-ok'>定位片段 ${{lineNo + 1}}</span>`;
        return;
      }}
      headEl.textContent = `${{baseLabel}}（未命中）`;
    }}

    const textSegRawMap = new WeakMap();
    for (const pre of document.querySelectorAll("pre[data-text-seg-side]")) {{
      textSegRawMap.set(pre, String(pre.textContent || ""));
    }}

    for (const row of document.querySelectorAll(".text-diff-row")) {{
      row.addEventListener("click", () => {{
        const card = row.closest(".diff-card");
        if (!card) return;
        card.open = true;
        const leftPre = card.querySelector("pre[data-text-seg-side='left']");
        const rightPre = card.querySelector("pre[data-text-seg-side='right']");
        if (!leftPre || !rightPre) return;
        const leftHead = card.querySelector("[data-text-seg-title='left']");
        const rightHead = card.querySelector("[data-text-seg-title='right']");
        const topPanel = card.querySelector(".structured-panels");
        if (topPanel) {{
          topPanel.scrollIntoView({{ block: "start", behavior: "smooth" }});
        }}
        activateTextRow(row);
        const leftLineAttr = Number(row.getAttribute("data-left-line"));
        const rightLineAttr = Number(row.getAttribute("data-right-line"));
        const leftLine = Number.isFinite(leftLineAttr) && leftLineAttr > 0 ? leftLineAttr - 1 : -1;
        const rightLine = Number.isFinite(rightLineAttr) && rightLineAttr > 0 ? rightLineAttr - 1 : -1;
        const leftRaw = textSegRawMap.get(leftPre) || "";
        const rightRaw = textSegRawMap.get(rightPre) || "";
        renderPreWithLineHighlight(leftPre, leftRaw, leftLine);
        renderPreWithLineHighlight(rightPre, rightRaw, rightLine);
        if (leftLine >= 0) scrollPreToLine(leftPre, leftLine);
        if (rightLine >= 0) scrollPreToLine(rightPre, rightLine);
        setTextLocateHead(leftHead, "A HTML分块内容", leftLine);
        setTextLocateHead(rightHead, "B HTML分块内容", rightLine);
      }});
    }}

    const hashTarget = String(window.location.hash || "").trim();
    if (hashTarget.startsWith("#diff-")) {{
      const card = document.getElementById(hashTarget.slice(1));
      if (card) {{
        setTimeout(() => openAndLocateDiff(card, "auto"), 0);
      }}
    }}
    // Set up sync scrollbars for all existing structured-panels.
    syncStructuredScroll();
    // Re-run when details cards are toggled (expand/collapse).
    for (const card of document.querySelectorAll(".diff-card")) {{
      card.addEventListener("toggle", () => syncStructuredScroll());
    }}
  </script>
</body>
</html>
"""


def _write_trace_csv(report: Dict[str, Any], csv_path: Path) -> None:
    rows = _index_rows(report.get("differences", []) or [])
    fieldnames = [
        "id",
        "type",
        "path",
        "directory",
        "extension",
        "locator",
        "first_point",
        "left_path",
        "right_path",
    ]
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as fp:
        writer = csv.DictWriter(fp, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def _build_final_json_payload(report: Dict[str, Any]) -> Dict[str, Any]:
    analytics = report.get("analytics") or _compute_analytics(report)
    differences = report.get("differences", []) or []
    rows = _index_rows(differences)
    return {
        "meta": report.get("meta", {}),
        "input": report.get("input", {}),
        "summary": report.get("summary", {}),
        "analytics": analytics,
        "difference_index": rows,
        "only_in_a": report.get("only_in_a", []),
        "only_in_b": report.get("only_in_b", []),
        "differences": differences,
        "scan_errors": report.get("scan_errors", []),
    }


def write_reports(report: Dict[str, Any], output_dir: Path) -> Dict[str, str]:
    output_dir.mkdir(parents=True, exist_ok=True)

    analytics = report.get("analytics") or _compute_analytics(report)
    report["analytics"] = analytics

    json_path = output_dir / "report.json"
    final_json_path = output_dir / "final_json.json"
    md_path = output_dir / "report.md"
    html_path = output_dir / "report.html"
    trace_csv_path = output_dir / "report_trace.csv"

    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    final_json_path.write_text(
        json.dumps(_build_final_json_payload(report), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    md_path.write_text(to_markdown(report), encoding="utf-8")
    html_path.write_text(to_html(report), encoding="utf-8")
    _write_trace_csv(report, trace_csv_path)

    # Word report (optional — skipped silently if python-docx is unavailable).
    docx_path = output_dir / f"{output_dir.name}.docx"
    if _HAS_DOCX:
        try:
            _docx_to_docx(report, docx_path)
        except Exception:
            pass

    # Excel report (optional — skipped silently if openpyxl is unavailable).
    xlsx_path = output_dir / f"{output_dir.name}.xlsx"
    if _HAS_EXCEL:
        try:
            _excel_to_excel(report, xlsx_path)
        except Exception:
            pass

    paths = {
        "report_json": str(json_path),
        "final_json": str(final_json_path),
        "report_markdown": str(md_path),
        "report_html": str(html_path),
        "report_trace_csv": str(trace_csv_path),
    }
    if _HAS_DOCX and docx_path.exists():
        paths["report_docx"] = str(docx_path)
    if _HAS_EXCEL and xlsx_path.exists():
        paths["report_xlsx"] = str(xlsx_path)
    return paths
