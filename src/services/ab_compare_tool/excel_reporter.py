"""Excel (.xlsx) report generation for A/B comparison results.

Requires ``openpyxl`` (optional). If not installed, the public functions
raise ``ImportError`` and the caller should handle it gracefully.
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

try:
    from openpyxl import Workbook
    from openpyxl.styles import (
        Alignment,
        Border,
        Font,
        PatternFill,
        Side,
    )
    from openpyxl.utils import get_column_letter

    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

# Lazy imports to avoid circular dependency with reporter.py
_type_label_zh = None
_index_rows = None
_compute_analytics = None


def _import_reporters() -> None:
    global _type_label_zh, _index_rows, _compute_analytics
    if _type_label_zh is None:
        from .reporter import _type_label_zh as _tlz
        from .reporter import _index_rows as _ir
        from .reporter import _compute_analytics as _ca

        _type_label_zh = _tlz
        _index_rows = _ir
        _compute_analytics = _ca


# ---------------------------------------------------------------------------
# helpers shared across single / batch reports
# ---------------------------------------------------------------------------

_FONT_NAME = "Microsoft YaHei"
_HEADER_FONT = Font(name=_FONT_NAME, bold=True, size=10, color="FFFFFF")
_HEADER_FILL = PatternFill(start_color="2F5496", end_color="2F5496", fill_type="solid")
_HEADER_ALIGNMENT = Alignment(horizontal="center", vertical="center", wrap_text=True)
_CELL_FONT = Font(name=_FONT_NAME, size=9)
_CELL_ALIGNMENT = Alignment(vertical="top", wrap_text=True)
_MERGE_ALIGNMENT = Alignment(horizontal="center", vertical="center", wrap_text=True)
_TITLE_FONT = Font(name=_FONT_NAME, bold=True, size=14, color="1F3864")
_SUBTITLE_FONT = Font(name=_FONT_NAME, bold=True, size=11, color="2F5496")
_THIN_BORDER = Border(
    left=Side(style="thin", color="BFBFBF"),
    right=Side(style="thin", color="BFBFBF"),
    top=Side(style="thin", color="BFBFBF"),
    bottom=Side(style="thin", color="BFBFBF"),
)
_ALT_FILL = PatternFill(start_color="F2F7FB", end_color="F2F7FB", fill_type="solid")
_SUMMARY_LABEL_FONT = Font(name=_FONT_NAME, bold=True, size=9, color="50698F")
_SUMMARY_VALUE_FONT = Font(name=_FONT_NAME, size=9, color="1F3864")
_SUMMARY_FILL = PatternFill(start_color="F8FAFD", end_color="F8FAFD", fill_type="solid")
_DIFF_FILE_FILL = PatternFill(start_color="EAF0F8", end_color="EAF0F8", fill_type="solid")

_MAX_DETAIL_ROWS_PER_FILE = 500

# Sheet name constraints
_MAX_SHEET_NAME_LEN = 31
_INVALID_SHEET_CHARS = set("\\/*?:[]")


def _ensure_openpyxl_available() -> None:
    if not HAS_OPENPYXL:
        raise ImportError(
            "openpyxl is required for Excel export.  Install with: pip install openpyxl"
        )


def _sanitize_sheet_name(name: str) -> str:
    """Clean a string to be a valid Excel sheet name (max 31 chars, no \\/*?:[])."""
    cleaned = "".join(ch for ch in str(name) if ch not in _INVALID_SHEET_CHARS)
    if not cleaned:
        cleaned = "Sheet"
    return cleaned[:_MAX_SHEET_NAME_LEN]


def _truncate(value: Any, max_len: int = 160) -> str:
    text = str(value or "")
    if len(text) <= max_len:
        return text
    return text[:max_len] + "...(truncated)"


def _apply_header_style(ws, row: int, col_count: int) -> None:
    """Apply header styling to a row."""
    for col in range(1, col_count + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = _HEADER_FONT
        cell.fill = _HEADER_FILL
        cell.alignment = _HEADER_ALIGNMENT


def _apply_data_style(ws, row: int, col_count: int, is_alt: bool) -> None:
    """Apply data cell styling to a row."""
    for col in range(1, col_count + 1):
        cell = ws.cell(row=row, column=col)
        cell.font = _CELL_FONT
        cell.alignment = _CELL_ALIGNMENT
        cell.border = _THIN_BORDER
        if is_alt:
            cell.fill = _ALT_FILL


def _build_diff_rows_for_item(item: Dict[str, Any]) -> List[Tuple[str, str, str, str]]:
    """Build detail rows for a single diff item.

    Each row is: (locator_path, type_label, A_value, B_value).
    The locator_path is the contrast location within the file.
    """
    dtype = str(item.get("type", "unknown"))
    type_label = _type_label_zh(dtype)
    all_rows: List[Tuple[str, str, str, str]] = []

    def _add(locator: str, left_val: str, right_val: str, label: str = "") -> None:
        if len(all_rows) >= _MAX_DETAIL_ROWS_PER_FILE:
            if len(all_rows) == _MAX_DETAIL_ROWS_PER_FILE:
                all_rows.append((locator, label or type_label, "…", "…（已截断）"))
            return
        all_rows.append(
            (
                _truncate(locator, 160),
                label or type_label,
                _truncate(left_val, 8000),
                _truncate(right_val, 8000),
            )
        )

    if dtype == "text_difference":
        for hunk in (item.get("hunks") or []):
            hunk_loc = (
                f"hunk#{hunk.get('index')} "
                f"A[{hunk.get('old_start')}-{hunk.get('old_end')}] "
                f"B[{hunk.get('new_start')}-{hunk.get('new_end')}]"
            )
            for row in (hunk.get("rows") or []):
                tag = row.get("tag")
                if tag == "context":
                    continue
                left_no = row.get("left_no")
                right_no = row.get("right_no")
                loc = f"{hunk_loc} | A{left_no or '-'} B{right_no or '-'}"
                _add(loc, str(row.get("left_text") or ""), str(row.get("right_text") or ""))

    elif dtype == "structured_difference":
        for diff in (item.get("diffs") or []):
            field_path = str(diff.get("path", "$"))
            kind_raw = str(diff.get("kind", ""))
            kind_label = _structured_kind_label(kind_raw)
            left_val: str
            right_val: str
            if kind_raw == "list_length_mismatch":
                # When one side is empty, full content is embedded in left_value/right_value
                embedded_left = diff.get("left_value")
                embedded_right = diff.get("right_value")
                if embedded_left or embedded_right:
                    left_val = str(embedded_left) if embedded_left else "（空列表）"
                    right_val = str(embedded_right) if embedded_right else "（空列表）"
                else:
                    left_val = f"长度={diff.get('left_length', '?')}"
                    right_val = f"长度={diff.get('right_length', '?')}"
            elif kind_raw in ("type_mismatch",):
                left_val = str(diff.get("left_value") or diff.get("left_type", "?"))
                right_val = str(diff.get("right_value") or diff.get("right_type", "?"))
            elif kind_raw in ("missing_in_left", "added", "add", "missing_left"):
                left_val = "（无）"
                right_val = str(diff.get("right_value") or "-")
            elif kind_raw in ("missing_in_right", "removed", "remove", "missing_right"):
                left_val = str(diff.get("left_value") or "-")
                right_val = "（无）"
            else:
                left_val = str(diff.get("left_value") or "-")
                right_val = str(diff.get("right_value") or "-")
            _add(field_path, left_val, right_val, label=kind_label)

    elif dtype == "binary_difference":
        offset = item.get("first_diff_offset")
        loc = f"byte@{offset}" if offset is not None else "byte@?"
        hint_a = str(item.get("left_binary_hint", ""))
        hint_b = str(item.get("right_binary_hint", ""))
        left_ctx = item.get("left_binary_context", {}) or {}
        right_ctx = item.get("right_binary_context", {}) or {}
        left_hex = str(left_ctx.get("hex", ""))
        right_hex = str(right_ctx.get("hex", ""))
        _add(
            loc,
            f"{hint_a}\n{left_hex}" if left_hex else hint_a or "-",
            f"{hint_b}\n{right_hex}" if right_hex else hint_b or "-",
        )
        # Readable hunks
        for hunk in (item.get("readable_hunks") or []):
            rh_loc = (
                f"可读 hunk#{hunk.get('index')} "
                f"A[{hunk.get('old_start')}-{hunk.get('old_end')}] "
                f"B[{hunk.get('new_start')}-{hunk.get('new_end')}]"
            )
            for row in (hunk.get("rows") or []):
                tag = row.get("tag")
                if tag == "context":
                    continue
                left_no = row.get("left_no")
                right_no = row.get("right_no")
                loc = f"{rh_loc} | A{left_no or '-'} B{right_no or '-'}"
                _add(
                    loc,
                    str(row.get("left_text") or ""),
                    str(row.get("right_text") or ""),
                    label="文本差异(可读)",
                )

    elif dtype == "format_only_difference":
        _add("format_only", str(item.get("detail", "语义等价但原始字节不同。")), "-")

    elif dtype in ("structured_parse_error", "text_decode_error"):
        _add("parse_error", str(item.get("left_error", "-")), str(item.get("right_error", "-")))

    else:
        _add(dtype, str(item)[:200], "-")

    return all_rows


def _structured_kind_label(kind: Any) -> str:
    mapping = {
        "value_mismatch": "值不一致",
        "type_mismatch": "类型不一致",
        "missing_in_left": "仅B存在",
        "missing_in_right": "仅A存在",
        "list_length_mismatch": "列表长度不一致",
        "missing_left": "仅B存在字段",
        "missing_right": "仅A存在字段",
        "added": "新增字段",
        "add": "新增字段",
        "removed": "删除字段",
        "remove": "删除字段",
    }
    return mapping.get(str(kind or "").lower(), str(kind or "-"))


# ---------------------------------------------------------------------------
# single-report Excel
# ---------------------------------------------------------------------------

_SINGLE_HEADERS = ["差异文件", "差异路径", "类型", "A", "B"]
_SINGLE_COL_WIDTHS = [36, 42, 16, 42, 42]


def _write_single_diff_sheet(
    ws,
    differences: List[Dict[str, Any]],
    only_in_a: List[str],
    only_in_b: List[str],
    start_row: int = 1,
    a_dir: str = "",
    b_dir: str = "",
) -> None:
    """Populate a worksheet with diff data for a single comparison."""
    row = start_row

    # Directory info block (optional)
    if a_dir or b_dir:
        dir_font = Font(name=_FONT_NAME, size=9, color="50698F")
        if a_dir:
            c1 = ws.cell(row=row, column=1, value="A 目录:")
            c1.font = Font(name=_FONT_NAME, bold=True, size=9, color="50698F")
            c2 = ws.cell(row=row, column=2, value=a_dir)
            c2.font = dir_font
            ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=5)
            row += 1
        if b_dir:
            c1 = ws.cell(row=row, column=1, value="B 目录:")
            c1.font = Font(name=_FONT_NAME, bold=True, size=9, color="50698F")
            c2 = ws.cell(row=row, column=2, value=b_dir)
            c2.font = dir_font
            ws.merge_cells(start_row=row, start_column=2, end_row=row, end_column=5)
            row += 1
        # Spacer
        row += 1

    header_row = row
    # Headers
    for col_idx, header in enumerate(_SINGLE_HEADERS, start=1):
        ws.cell(row=header_row, column=col_idx, value=header)
    _apply_header_style(ws, row=header_row, col_count=len(_SINGLE_HEADERS))

    # Column widths
    for col_idx, width in enumerate(_SINGLE_COL_WIDTHS, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    # Freeze header row
    ws.freeze_panes = f"A{header_row + 1}"

    row = header_row + 1
    alt_counter = 0
    max_detail_files = 500

    # Helper: write a set of detail rows with a merged file-name cell
    def _write_file_block(
        file_path: str, detail_rows: List[Tuple[str, str, str, str]], file_label: str = ""
    ) -> int:
        nonlocal row, alt_counter
        if not detail_rows:
            # File with differences but no detail rows → write a single row
            _apply_data_style(ws, row, len(_SINGLE_HEADERS), alt_counter % 2 == 1)
            ws.cell(row=row, column=1, value=file_path)
            ws.cell(row=row, column=1).font = Font(name=_FONT_NAME, bold=True, size=9)
            ws.cell(row=row, column=1).fill = _DIFF_FILE_FILL
            ws.cell(row=row, column=1).alignment = _MERGE_ALIGNMENT
            ws.cell(row=row, column=2, value=file_label or "差异")
            ws.cell(row=row, column=3, value=file_label or "差异")
            row += 1
            alt_counter += 1
            return 1

        start_row = row
        for idx, (loc, typ, a_val, b_val) in enumerate(detail_rows):
            _apply_data_style(ws, row, len(_SINGLE_HEADERS), alt_counter % 2 == 1)
            ws.cell(row=row, column=2, value=loc)
            ws.cell(row=row, column=3, value=typ)
            ws.cell(row=row, column=4, value=a_val)
            ws.cell(row=row, column=5, value=b_val)
            row += 1
        end_row = row - 1

        if end_row > start_row:
            # Merge file name cells
            ws.merge_cells(start_row=start_row, start_column=1, end_row=end_row, end_column=1)
        # Apply merged cell styling
        merge_cell = ws.cell(row=start_row, column=1)
        merge_cell.value = file_path
        merge_cell.font = Font(name=_FONT_NAME, bold=True, size=9)
        merge_cell.fill = _DIFF_FILE_FILL
        merge_cell.alignment = _MERGE_ALIGNMENT
        # Apply border to all cells in merged range
        for r in range(start_row, end_row + 1):
            ws.cell(row=r, column=1).border = _THIN_BORDER

        alt_counter += 1
        return end_row - start_row + 1

    # Write content diff files
    diff_count = 0
    for item in differences:
        if diff_count >= max_detail_files:
            _apply_data_style(ws, row, len(_SINGLE_HEADERS), alt_counter % 2 == 1)
            ws.cell(row=row, column=1, value=f"…（其余 {len(differences) - diff_count} 个差异文件已省略）")
            ws.cell(row=row, column=1).font = Font(name=_FONT_NAME, italic=True, size=9, color="808080")
            row += 1
            break

        file_path = str(item.get("path", "-"))
        detail_rows = _build_diff_rows_for_item(item)
        _write_file_block(file_path, detail_rows)
        diff_count += 1

    # Write only_in_a files
    for path in only_in_a:
        file_path = str(path)
        _write_file_block(
            file_path,
            [("—", "仅A存在", file_path, "（无对应文件）")],
            file_label="仅A存在",
        )

    # Write only_in_b files
    for path in only_in_b:
        file_path = str(path)
        _write_file_block(
            file_path,
            [("—", "仅B存在", "（无对应文件）", file_path)],
            file_label="仅B存在",
        )

    # Auto-filter
    if row > header_row + 1:
        ws.auto_filter.ref = f"A{header_row}:E{row - 1}"


def _add_summary_block(ws, start_row: int, summary: Dict[str, Any], analytics: Dict[str, Any]) -> int:
    """Add a summary info block and return the next available row."""
    row = start_row

    # Title
    ws.cell(row=row, column=1, value="A/B 深度比对报告")
    ws.cell(row=row, column=1).font = _TITLE_FONT
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=5)
    row += 2

    # Summary section
    ws.cell(row=row, column=1, value="汇总统计")
    ws.cell(row=row, column=1).font = _SUBTITLE_FONT
    row += 1

    summary_pairs: List[Tuple[str, str]] = [
        ("A 文件数", str(summary.get("a_file_count", 0))),
        ("B 文件数", str(summary.get("b_file_count", 0))),
        ("共同文件数", str(summary.get("common_file_count", 0))),
        ("相同文件数", str(summary.get("identical_file_count", 0))),
        ("差异文件数", str(summary.get("different_file_count", 0))),
        ("仅 A 存在", str(summary.get("only_in_a_count", 0))),
        ("仅 B 存在", str(summary.get("only_in_b_count", 0))),
        ("扫描异常", str(summary.get("scan_error_count", 0))),
    ]
    for label, value in summary_pairs:
        c1 = ws.cell(row=row, column=1, value=label)
        c1.font = _SUMMARY_LABEL_FONT
        c2 = ws.cell(row=row, column=2, value=value)
        c2.font = _SUMMARY_VALUE_FONT
        row += 1

    row += 1

    # Analytics section
    ws.cell(row=row, column=1, value="统计分析")
    ws.cell(row=row, column=1).font = _SUBTITLE_FONT
    row += 1

    analytics_pairs: List[Tuple[str, str]] = [
        ("对比样本数", str(analytics.get("sample_compared_count", 0))),
        ("差异占比", f"{analytics.get('difference_ratio_percent', 0)}%"),
        ("结构化差异文件数", str(analytics.get("structured_diff_file_count", 0))),
        ("结构化字段差异数", str(analytics.get("structured_field_diff_count", 0))),
        ("文本差异文件数", str(analytics.get("text_diff_file_count", 0))),
        ("文本差异分段数", str(analytics.get("text_hunk_count", 0))),
        ("文本变化行数", str(analytics.get("text_changed_line_count", 0))),
        ("二进制差异文件数", str(analytics.get("binary_diff_file_count", 0))),
        ("解析异常文件数", str(analytics.get("parse_error_file_count", 0))),
    ]
    for label, value in analytics_pairs:
        c1 = ws.cell(row=row, column=1, value=label)
        c1.font = _SUMMARY_LABEL_FONT
        c2 = ws.cell(row=row, column=2, value=value)
        c2.font = _SUMMARY_VALUE_FONT
        for col in (1, 2):
            ws.cell(row=row, column=col).fill = _SUMMARY_FILL
        row += 1

    row += 1
    return row


def to_excel(report: Dict[str, Any], output_path: Path) -> Path:
    """Generate a single-report Excel (.xlsx) file.

    The report should follow the structure produced by
    :func:`ab_compare_tool.comparator.compare_directories`.

    Sheet layout:
      - "汇总统计": summary + analytics block
      - "差异明细": diff detail table
    """
    _ensure_openpyxl_available()
    _import_reporters()

    summary = report.get("summary", {}) or {}
    analytics = report.get("analytics") or _compute_analytics(report)
    inp = report.get("input", {}) or {}
    a_dir = str(inp.get("a_dir", "") or "")
    b_dir = str(inp.get("b_dir", "") or "")
    differences = report.get("differences", []) or []
    only_in_a = report.get("only_in_a", []) or []
    only_in_b = report.get("only_in_b", []) or []

    wb = Workbook()

    # ---- Sheet 1: 汇总统计 ----
    ws_summary = wb.active
    ws_summary.title = "汇总统计"
    _add_summary_block(ws_summary, start_row=1, summary=summary, analytics=analytics)
    # Set column widths for summary sheet
    ws_summary.column_dimensions["A"].width = 20
    ws_summary.column_dimensions["B"].width = 22

    # ---- Sheet 2: 差异明细 ----
    ws_diff = wb.create_sheet(title="差异明细")
    _write_single_diff_sheet(
        ws_diff,
        differences=differences,
        only_in_a=only_in_a,
        only_in_b=only_in_b,
        start_row=1,
        a_dir=a_dir,
        b_dir=b_dir,
    )

    wb.save(str(output_path))
    return output_path


# ---------------------------------------------------------------------------
# batch-report Excel
# ---------------------------------------------------------------------------


def to_batch_excel(batch_report: Dict[str, Any], output_path: Path) -> Path:
    """Generate a batch-report Excel (.xlsx) file with multiple sheets.

    - Sheet 1 "总报告": batch-level summary and sample list
    - Subsequent sheets: one per sample with diff details

    The report should follow the structure produced by
    :func:`ab_compare_tool.comparator.compare_samples_in_root`.
    """
    _ensure_openpyxl_available()
    _import_reporters()

    meta = batch_report.get("meta", {}) or {}
    summary = batch_report.get("summary", {}) or {}
    samples = batch_report.get("samples", []) or []

    wb = Workbook()

    # ------------------------------------------------------------------
    # Sheet 1: 总报告
    # ------------------------------------------------------------------
    ws_summary = wb.active
    ws_summary.title = "总报告"

    row = 1
    # Title
    ws_summary.cell(row=row, column=1, value="批量 A/B 比对总报告")
    ws_summary.cell(row=row, column=1).font = _TITLE_FONT
    ws_summary.merge_cells(start_row=row, start_column=1, end_row=row, end_column=7)
    row += 2

    # Meta
    ws_summary.cell(row=row, column=1, value="元数据")
    ws_summary.cell(row=row, column=1).font = _SUBTITLE_FONT
    row += 1
    meta_pairs: List[Tuple[str, str]] = [
        ("开始时间", str(meta.get("started_at", "-"))),
        ("结束时间", str(meta.get("finished_at", "-"))),
        ("耗时(秒)", str(meta.get("elapsed_seconds", "-"))),
        ("工具版本", f"{meta.get('tool', 'ab_compare_tool')} v{meta.get('version', '-')}"),
    ]
    for label, value in meta_pairs:
        c1 = ws_summary.cell(row=row, column=1, value=label)
        c1.font = _SUMMARY_LABEL_FONT
        c2 = ws_summary.cell(row=row, column=2, value=value)
        c2.font = _SUMMARY_VALUE_FONT
        row += 1
    row += 1

    # Overall summary
    ws_summary.cell(row=row, column=1, value="总体统计")
    ws_summary.cell(row=row, column=1).font = _SUBTITLE_FONT
    row += 1
    overall_pairs: List[Tuple[str, str]] = [
        ("样本总数", str(summary.get("total_samples", 0))),
        ("成功样本数", str(summary.get("success_samples", 0))),
        ("失败样本数", str(summary.get("failed_samples", 0))),
        ("有差异样本数", str(summary.get("samples_with_diff", 0))),
        ("差异文件总数", str(summary.get("total_different_files", 0))),
    ]
    for label, value in overall_pairs:
        c1 = ws_summary.cell(row=row, column=1, value=label)
        c1.font = _SUMMARY_LABEL_FONT
        c2 = ws_summary.cell(row=row, column=2, value=value)
        c2.font = _SUMMARY_VALUE_FONT
        row += 1
    row += 1

    # Sample detail table
    ws_summary.cell(row=row, column=1, value="样本明细")
    ws_summary.cell(row=row, column=1).font = _SUBTITLE_FONT
    row += 1

    sample_headers = ["样本ID", "状态", "差异文件数", "共同文件数", "备注"]
    sample_col_widths = [22, 10, 14, 14, 40]
    for col_idx, header in enumerate(sample_headers, start=1):
        ws_summary.cell(row=row, column=col_idx, value=header)
    _apply_header_style(ws_summary, row=row, col_count=len(sample_headers))
    row += 1

    if samples:
        for s_idx, sample_item in enumerate(samples):
            is_alt = s_idx % 2 == 1
            sample_id = str(sample_item.get("sample_id", "-"))
            status = str(sample_item.get("status", "-"))
            note = str(sample_item.get("note", "") or sample_item.get("error", "") or "")

            values = [
                sample_id,
                status,
                str(sample_item.get("different_file_count", 0)),
                str(sample_item.get("common_file_count", 0)),
                _truncate(note, 80) if note else "-",
            ]
            for col_idx, val in enumerate(values, start=1):
                cell = ws_summary.cell(row=row, column=col_idx, value=val)
                cell.font = _CELL_FONT
                cell.border = _THIN_BORDER
                if is_alt:
                    cell.fill = _ALT_FILL
                # Color-code status
                if col_idx == 2:
                    if status == "ok":
                        cell.font = Font(name=_FONT_NAME, size=9, color="1F8A43")
                    elif status == "failed":
                        cell.font = Font(name=_FONT_NAME, size=9, color="C23A3A")
            row += 1

    # Column widths for summary sheet
    for col_idx, width in enumerate(sample_col_widths, start=1):
        ws_summary.column_dimensions[get_column_letter(col_idx)].width = width
    # Also widen columns A and B for meta/summary sections
    ws_summary.column_dimensions["A"].width = 18
    ws_summary.column_dimensions["B"].width = 20

    ws_summary.freeze_panes = "A2"

    # ------------------------------------------------------------------
    # Per-sample sheets
    # ------------------------------------------------------------------
    # Sort: ok samples first (by diff count desc), then failed
    ok_samples: List[Dict[str, Any]] = []
    failed: List[Dict[str, Any]] = []
    for s in samples:
        sid = str(s.get("sample_id", "")).strip()
        if not sid:
            continue
        st = str(s.get("status", "")).lower()
        if st != "ok":
            failed.append(s)
        else:
            ok_samples.append(s)
    ok_samples.sort(key=lambda x: -int(x.get("different_file_count", 0)))

    ordered_samples = ok_samples + failed
    seen_names: Set[str] = set()

    for sample_item in ordered_samples:
        sample_id = str(sample_item.get("sample_id", "")).strip()
        if not sample_id:
            continue

        status = str(sample_item.get("status", "")).lower()
        sheet_name = _sanitize_sheet_name(sample_id)

        # Ensure unique sheet names
        base_name = sheet_name
        counter = 2
        while sheet_name.lower() in seen_names:
            suffix = f"_{counter}"
            max_base = _MAX_SHEET_NAME_LEN - len(suffix)
            sheet_name = base_name[:max_base] + suffix
            counter += 1
        seen_names.add(sheet_name.lower())

        ws_sample = wb.create_sheet(title=sheet_name)

        # Set column widths for sample sheet
        for col_idx, width in enumerate(_SINGLE_COL_WIDTHS, start=1):
            ws_sample.column_dimensions[get_column_letter(col_idx)].width = width

        if status != "ok":
            # Failed sample: write error info
            ws_sample.cell(row=1, column=1, value=f"样本 {sample_id} 比对失败")
            ws_sample.cell(row=1, column=1).font = Font(name=_FONT_NAME, bold=True, size=11, color="C23A3A")
            ws_sample.cell(
                row=3, column=1,
                value=str(sample_item.get("error", "") or sample_item.get("note", "") or "未知错误"),
            )
            ws_sample.cell(row=3, column=1).font = _CELL_FONT
            continue

        # Load sample report.json for detailed diffs (always load for ok samples;
        # only_in_a/b files are not counted in different_file_count).
        report_json_path_str = str(sample_item.get("report_json", ""))
        if not report_json_path_str:
            ws_sample.cell(row=1, column=1, value=f"样本 {sample_id} — 报告缺失")
            ws_sample.cell(row=1, column=1).font = Font(name=_FONT_NAME, bold=True, size=11, color="C23A3A")
            continue

        report_json_path = Path(report_json_path_str)
        if not report_json_path.exists():
            ws_sample.cell(row=1, column=1, value=f"样本 {sample_id} — 报告文件不存在")
            ws_sample.cell(row=1, column=1).font = Font(name=_FONT_NAME, bold=True, size=11, color="C23A3A")
            continue

        try:
            sample_report = json.loads(report_json_path.read_text(encoding="utf-8"))
        except Exception as exc:
            ws_sample.cell(row=1, column=1, value=f"样本 {sample_id} — 报告读取失败: {exc}")
            ws_sample.cell(row=1, column=1).font = Font(name=_FONT_NAME, bold=True, size=11, color="C23A3A")
            continue

        sample_diffs = sample_report.get("differences", []) or []
        sample_only_a = sample_report.get("only_in_a", []) or []
        sample_only_b = sample_report.get("only_in_b", []) or []

        diff_count = len(sample_diffs)
        has_any_diff = bool(sample_diffs or sample_only_a or sample_only_b)
        if not has_any_diff:
            # Truly no differences at all (content + presence)
            ws_sample.cell(row=1, column=1, value=f"样本 {sample_id} — 无差异")
            ws_sample.cell(row=1, column=1).font = Font(name=_FONT_NAME, bold=True, size=11, color="1F8A43")
            ws_sample.cell(row=3, column=1, value="该样本的 A/B 目录文件内容完全一致，无差异项。")
            ws_sample.cell(row=3, column=1).font = _CELL_FONT
            continue

        # Brief header
        ws_sample.cell(row=1, column=1, value=f"样本: {sample_id}")
        ws_sample.cell(row=1, column=1).font = Font(name=_FONT_NAME, bold=True, size=10, color="2F5496")
        ws_sample.cell(
            row=2, column=1,
            value=f"差异文件: {diff_count}   |   仅A: {len(sample_only_a)}   |   仅B: {len(sample_only_b)}",
        )
        ws_sample.cell(row=2, column=1).font = Font(name=_FONT_NAME, size=9, color="808080")

        # Extract A/B directories from sample item
        sample_a_dir = str(sample_item.get("a_dir", "") or "")
        sample_b_dir = str(sample_item.get("b_dir", "") or "")

        # Diff detail table starting from row 4
        _write_single_diff_sheet(
            ws_sample,
            differences=sample_diffs,
            only_in_a=sample_only_a,
            only_in_b=sample_only_b,
            start_row=4,
            a_dir=sample_a_dir,
            b_dir=sample_b_dir,
        )

    wb.save(str(output_path))
    return output_path
