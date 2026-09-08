"""Word (.docx) report generation for A/B comparison results.

Requires ``python-docx`` (optional). If not installed, the public functions
raise ``ImportError`` and the caller should handle it gracefully.
"""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    from docx import Document
    from docx.shared import Inches, Pt, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml.ns import qn
    from docx.oxml import parse_xml

    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False

# Lazy imports to avoid circular dependency with reporter.py
_type_label_zh = None
_index_rows = None
_top_diff_files = None
_compute_analytics = None


def _import_reporters() -> None:
    global _type_label_zh, _index_rows, _top_diff_files, _compute_analytics
    if _type_label_zh is None:
        from .reporter import _type_label_zh as _tlz
        from .reporter import _index_rows as _ir
        from .reporter import _top_diff_files as _tdf
        from .reporter import _compute_analytics as _ca

        _type_label_zh = _tlz
        _index_rows = _ir
        _top_diff_files = _tdf
        _compute_analytics = _ca


# ---------------------------------------------------------------------------
# helpers shared across single / batch reports
# ---------------------------------------------------------------------------

_FONT_NAME = "Microsoft YaHei"
_FONT_SIZE_NORMAL = Pt(10)
_FONT_SIZE_HEADING = Pt(14)
_TABLE_STYLE = "Light Shading Accent 1"


def _ensure_docx_available() -> None:
    if not HAS_DOCX:
        raise ImportError("python-docx is required for Word export.  Install with: pip install python-docx")


def _set_run_font(run, *, name: str = _FONT_NAME, size: Any = _FONT_SIZE_NORMAL, bold: bool = False, color: Optional[Tuple[int, int, int]] = None) -> None:
    """Apply font family (Western + East-Asian) and size to a run."""
    run.font.name = name
    run.font.size = size
    run.bold = bold
    rpr = run._element.get_or_add_rPr()
    rFonts = rpr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = parse_xml(f'<w:rFonts {qn("w:eastAsia")}="{name}"/>')
        rpr.insert(0, rFonts)
    else:
        rFonts.set(qn("w:eastAsia"), name)
    if color:
        run.font.color.rgb = RGBColor(*color)


def _add_heading(doc, text: str, level: int = 1) -> None:
    """Add a heading with the project's default font applied."""
    heading = doc.add_heading(text, level=level)
    for run in heading.runs:
        _set_run_font(run, bold=True, size=Pt(22) if level == 1 else Pt(14))


def _add_paragraph(doc, text: str, *, bold: bool = False, alignment: Any = None, size: Any = _FONT_SIZE_NORMAL) -> None:
    para = doc.add_paragraph()
    if alignment is not None:
        para.alignment = alignment
    run = para.add_run(str(text))
    _set_run_font(run, bold=bold, size=size)


def _set_cell_shading(cell, color_hex: str) -> None:
    """Apply background shading to a table cell."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shading_elm = parse_xml(
        f'<w:shd xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
        f'w:fill="{color_hex}" w:val="clear"/>'
    )
    tcPr.append(shading_elm)


def _add_table(
    doc,
    headers: List[str],
    rows: List[List[str]],
    col_widths: Optional[List[float]] = None,
    header_color: str = "D9E2F3",
) -> None:
    """Create a styled table with bold header row and optional column widths."""
    if not headers:
        return
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = _TABLE_STYLE
    table.alignment = WD_TABLE_ALIGNMENT.LEFT

    # Header row
    for col_idx, header_text in enumerate(headers):
        cell = table.rows[0].cells[col_idx]
        cell.text = ""
        run = cell.paragraphs[0].add_run(str(header_text))
        _set_run_font(run, bold=True, size=Pt(9))
        _set_cell_shading(cell, header_color)

    # Data rows
    for row_idx, row_data in enumerate(rows):
        for col_idx, cell_text in enumerate(row_data):
            cell = table.rows[row_idx + 1].cells[col_idx]
            cell.text = ""
            run = cell.paragraphs[0].add_run(str(cell_text) if cell_text is not None else "")
            _set_run_font(run, size=Pt(9))

    # Column widths (approximate inches)
    if col_widths:
        for row in table.rows:
            for col_idx, width in enumerate(col_widths):
                if col_idx < len(row.cells):
                    row.cells[col_idx].width = Inches(width)

    doc.add_paragraph()  # spacer


def _kv_table(doc, pairs: List[Tuple[str, str]]) -> None:
    """Render a borderless two-column label:value table."""
    if not pairs:
        return
    table = doc.add_table(rows=len(pairs), cols=2)
    table.autofit = True
    for idx, (label, value) in enumerate(pairs):
        # Label cell
        cell_label = table.rows[idx].cells[0]
        cell_label.text = ""
        run = cell_label.paragraphs[0].add_run(str(label))
        _set_run_font(run, bold=True, size=Pt(9), color=(0x50, 0x69, 0x8F))
        cell_label.width = Inches(1.6)
        # Value cell
        cell_value = table.rows[idx].cells[1]
        cell_value.text = ""
        run = cell_value.paragraphs[0].add_run(str(value))
        _set_run_font(run, size=Pt(9))
    doc.add_paragraph()


def _truncate_docx(value: Any, max_len: int = 160) -> str:
    text = str(value or "")
    if len(text) <= max_len:
        return text
    return text[:max_len] + "... (truncated)"


def _bool_label(value: Any) -> str:
    try:
        return "是" if value else "否"
    except Exception:
        return str(value)


# ---------------------------------------------------------------------------
# single-run report
# ---------------------------------------------------------------------------


def to_docx(report: Dict[str, Any], output_path: Path) -> Path:
    """Generate a Word (.docx) report from a single-comparison ``report`` dict.

    The report should follow the structure produced by
    :func:`ab_compare_tool.comparator.compare_directories`.
    """
    _ensure_docx_available()
    _import_reporters()

    meta = report.get("meta", {}) or {}
    inp = report.get("input", {}) or {}
    summary = report.get("summary", {}) or {}
    analytics = report.get("analytics") or _compute_analytics(report)
    differences = report.get("differences", []) or []
    filters = inp.get("filters", {}) or {}

    doc = Document()

    # -- default section margins -------------------------------------------------
    section = doc.sections[0]
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

    # -- title -------------------------------------------------------------------
    title_para = doc.add_paragraph()
    title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title_para.add_run("A/B 深度比对报告")
    _set_run_font(title_run, bold=True, size=Pt(18))

    # -- metadata ----------------------------------------------------------------
    _add_heading(doc, "元数据", level=2)
    _kv_table(
        doc,
        [
            ("开始时间", str(meta.get("started_at", "-"))),
            ("结束时间", str(meta.get("finished_at", "-"))),
            ("耗时(秒)", str(meta.get("elapsed_seconds", "-"))),
            ("工具版本", str(meta.get("tool", "ab_compare_tool")) + " v" + str(meta.get("version", "-"))),
        ],
    )

    # -- input parameters --------------------------------------------------------
    _add_heading(doc, "输入参数", level=2)
    _kv_table(
        doc,
        [
            ("A 目录", str(inp.get("a_dir", "-"))),
            ("B 目录", str(inp.get("b_dir", "-"))),
            ("是否解压压缩包", _bool_label(inp.get("extract_archives"))),
            ("路径关键字", str(filters.get("path_keyword", "") or "-")),
            ("扩展名白名单", ", ".join(filters.get("include_extensions", []) or []) or "-"),
            ("Glob 白名单", ", ".join(filters.get("include_globs", []) or []) or "-"),
            ("Glob 黑名单", ", ".join(filters.get("exclude_globs", []) or []) or "-"),
        ],
    )

    # -- summary -----------------------------------------------------------------
    _add_heading(doc, "汇总统计", level=2)
    _add_table(
        doc,
        ["指标", "数值"],
        [
            ["A 文件数", str(summary.get("a_file_count", 0))],
            ["B 文件数", str(summary.get("b_file_count", 0))],
            ["共同文件数", str(summary.get("common_file_count", 0))],
            ["相同文件数", str(summary.get("identical_file_count", 0))],
            ["差异文件数", str(summary.get("different_file_count", 0))],
            ["仅 A 存在", str(summary.get("only_in_a_count", 0))],
            ["仅 B 存在", str(summary.get("only_in_b_count", 0))],
            ["扫描异常", str(summary.get("scan_error_count", 0))],
        ],
        col_widths=[2.2, 1.2],
    )

    # -- analytics ---------------------------------------------------------------
    _add_heading(doc, "统计分析", level=2)
    _add_table(
        doc,
        ["指标", "数值"],
        [
            ["对比样本数", str(analytics.get("sample_compared_count", 0))],
            ["参与范围文件数(A∪ B)", str(analytics.get("scoped_file_total", 0))],
            ["差异占比", f"{analytics.get('difference_ratio_percent', 0)}%"],
            ["结构化差异文件数", str(analytics.get("structured_diff_file_count", 0))],
            ["结构化字段差异数", str(analytics.get("structured_field_diff_count", 0))],
            ["文本差异文件数", str(analytics.get("text_diff_file_count", 0))],
            ["文本差异分段数(Hunks)", str(analytics.get("text_hunk_count", 0))],
            ["文本变化行数", str(analytics.get("text_changed_line_count", 0))],
            ["二进制差异文件数", str(analytics.get("binary_diff_file_count", 0))],
            ["解析/解码异常文件数", str(analytics.get("parse_error_file_count", 0))],
            ["仅格式差异文件数", str(analytics.get("format_only_file_count", 0))],
        ],
        col_widths=[2.2, 1.2],
    )

    # -- difference type breakdown ------------------------------------------------
    type_breakdown = summary.get("difference_type_breakdown", {}) or {}
    _add_heading(doc, "差异类型分布", level=2)
    if type_breakdown:
        _add_table(
            doc,
            ["差异类型", "数量"],
            [[_type_label_zh(k), str(v)] for k, v in sorted(type_breakdown.items(), key=lambda x: -x[1])],
            col_widths=[2.2, 1.2],
        )
    else:
        _add_paragraph(doc, "无差异类型分布数据。")

    # -- hot files ---------------------------------------------------------------
    hot_files = _top_diff_files(differences, limit=30)
    _add_heading(doc, "高频差异文件（按差异强度排序，Top 30）", level=2)
    if hot_files:
        hot_rows: List[List[str]] = []
        for idx, item in enumerate(hot_files, start=1):
            metric = item.get("metric", {}) or {}
            metric_text = "; ".join([f"{k}={v}" for k, v in metric.items()]) if metric else "-"
            hot_rows.append(
                [
                    str(idx),
                    _truncate_docx(item.get("path", "-"), 120),
                    str(item.get("type_zh", item.get("type", "-"))),
                    str(item.get("score", 0)),
                    _truncate_docx(metric_text, 120),
                ]
            )
        _add_table(
            doc,
            ["#", "路径", "差异类型", "差异强度", "指标"],
            hot_rows,
            col_widths=[0.4, 2.4, 1.0, 0.7, 1.6],
        )
    else:
        _add_paragraph(doc, "无高频差异文件。")

    # -- file index --------------------------------------------------------------
    index_rows = _index_rows(differences)
    _add_heading(doc, "文件索引", level=2)
    max_index = 500
    if index_rows:
        index_data: List[List[str]] = []
        for row in index_rows[:max_index]:
            index_data.append(
                [
                    str(row["id"]),
                    _type_label_zh(str(row["type"])),
                    _truncate_docx(row["path"], 100),
                    _truncate_docx(row["locator"], 80),
                    _truncate_docx(row["first_point"], 80),
                ]
            )
        _add_table(
            doc,
            ["ID", "差异类型", "路径", "定位标识", "首个差异点"],
            index_data,
            col_widths=[0.4, 1.0, 2.4, 1.6, 1.4],
        )
        if len(index_rows) > max_index:
            _add_paragraph(doc, f"...（其余 {len(index_rows) - max_index} 条已省略）", size=Pt(9))
    else:
        _add_paragraph(doc, "无差异文件索引。")

    # -- difference details (all differences, unified table) ---------------------
    _render_diff_details(doc, differences)

    doc.save(str(output_path))
    return output_path


# ---------------------------------------------------------------------------
# difference details — per-file sections with unified table
# ---------------------------------------------------------------------------

_MAX_DETAIL_FILES = 500
_MAX_DETAIL_ROWS_PER_FILE = 500


def _structured_kind_label(kind: Any) -> str:
    mapping = {
        "value_mismatch": "值不一致",
        "type_mismatch": "类型不一致",
        "missing_in_left": "仅B存在",
        "missing_in_right": "仅A存在",
        "list_length_mismatch": "列表长度不一致",
    }
    return mapping.get(str(kind or "").lower(), str(kind or "-"))


def _render_diff_details(doc, differences: List[Dict[str, Any]]) -> None:
    """Render each diff file as its own section: heading + paths + unified table."""
    if not differences:
        return

    _add_heading(doc, "差异详情", level=2)

    total_rows = 0
    for idx, item in enumerate(differences):
        if idx >= _MAX_DETAIL_FILES:
            _add_paragraph(doc, f"…（其余 {len(differences) - idx} 个差异文件已省略）", size=Pt(9))
            break

        path = str(item.get("path", "-"))
        dtype = str(item.get("type", "unknown"))
        type_label = _type_label_zh(dtype)

        # --- file heading ---
        _add_heading(doc, f"{idx + 1}. {_truncate_docx(path, 120)}（{type_label}）", level=3)

        # --- A / B paths ---
        _kv_table(
            doc,
            [
                ("A 文件路径", str(item.get("left_actual_path", "-"))),
                ("B 文件路径", str(item.get("right_actual_path", "-"))),
            ],
        )

        # --- per-type rows ---
        rows = _build_diff_rows_for_item(item)
        if not rows:
            _add_paragraph(doc, "(无明细)", size=Pt(9))
            continue

        total_rows += len(rows)
        _add_table(
            doc,
            ["路径", "类型", "A", "B"],
            rows,
            col_widths=[2.4, 1.0, 2.0, 2.0],
        )

    _add_paragraph(doc, f"以上共 {min(len(differences), _MAX_DETAIL_FILES)} 个差异文件，{total_rows} 行明细。", size=Pt(9))


def _build_diff_rows_for_item(item: Dict[str, Any]) -> List[List[str]]:
    """Build detail rows for a single diff item.

    Each row is: [locator_path, type_label, A_value, B_value]
    The locator_path is the *contrast location* within the file, e.g.:
      - text: hunk#1 A[30-54] B[30-55]
      - structured: $.Response.RequestId
      - binary: byte@12345
    """
    dtype = str(item.get("type", "unknown"))
    type_label = _type_label_zh(dtype)
    all_rows: List[List[str]] = []

    def _add(locator: str, left_val: str, right_val: str, label: str = "") -> None:
        if len(all_rows) >= _MAX_DETAIL_ROWS_PER_FILE:
            if len(all_rows) == _MAX_DETAIL_ROWS_PER_FILE:
                all_rows.append([locator, label or type_label, "…", "…（已截断）"])
            return
        all_rows.append([
            _truncate_docx(locator, 120),
            label or type_label,
            _truncate_docx(left_val, 200),
            _truncate_docx(right_val, 200),
        ])

    if dtype == "text_difference":
        for hunk in (item.get("hunks") or []):
            hunk_loc = f"hunk#{hunk.get('index')} A[{hunk.get('old_start')}-{hunk.get('old_end')}] B[{hunk.get('new_start')}-{hunk.get('new_end')}]"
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
            kind = _structured_kind_label(diff.get("kind", "-"))
            left_val = str(diff.get("left_value") or diff.get("left_type", ""))
            right_val = str(diff.get("right_value") or diff.get("right_type", ""))
            _add(field_path, left_val, right_val, label=kind)

    elif dtype == "binary_difference":
        offset = item.get("first_diff_offset")
        loc = f"byte@{offset}" if offset is not None else "byte@?"
        hint_a = str(item.get("left_binary_hint", ""))
        hint_b = str(item.get("right_binary_hint", ""))
        left_ctx = item.get("left_binary_context", {}) or {}
        right_ctx = item.get("right_binary_context", {}) or {}
        left_hex = str(left_ctx.get("hex", ""))
        right_hex = str(right_ctx.get("hex", ""))
        _add(loc, f"{hint_a}\n{left_hex}" if left_hex else hint_a or "-",
             f"{hint_b}\n{right_hex}" if right_hex else hint_b or "-")
        # Readable hunks
        for hunk in (item.get("readable_hunks") or []):
            rh_loc = f"可读 hunk#{hunk.get('index')} A[{hunk.get('old_start')}-{hunk.get('old_end')}] B[{hunk.get('new_start')}-{hunk.get('new_end')}]"
            for row in (hunk.get("rows") or []):
                tag = row.get("tag")
                if tag == "context":
                    continue
                left_no = row.get("left_no")
                right_no = row.get("right_no")
                loc = f"{rh_loc} | A{left_no or '-'} B{right_no or '-'}"
                _add(loc, str(row.get("left_text") or ""), str(row.get("right_text") or ""),
                     label="文本差异(可读)")

    elif dtype == "format_only_difference":
        _add("format_only", str(item.get("detail", "语义等价但原始字节不同。")), "-")

    elif dtype in ("structured_parse_error", "text_decode_error"):
        _add("parse_error", str(item.get("left_error", "-")), str(item.get("right_error", "-")))

    else:
        _add(dtype, str(item)[:200], "-")

    return all_rows


# ---------------------------------------------------------------------------
# batch report
# ---------------------------------------------------------------------------


def to_batch_docx(batch_report: Dict[str, Any], output_path: Path) -> Path:
    """Generate a Word (.docx) report from a batch-comparison ``batch_report`` dict.

    The report should follow the structure produced by
    :func:`ab_compare_tool.comparator.compare_samples_in_root`.
    """
    _ensure_docx_available()
    _import_reporters()

    meta = batch_report.get("meta", {}) or {}
    summary = batch_report.get("summary", {}) or {}
    samples = batch_report.get("samples", []) or []

    doc = Document()

    section = doc.sections[0]
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

    # -- title -------------------------------------------------------------------
    title_para = doc.add_paragraph()
    title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title_run = title_para.add_run("批量A/B比对总报告")  # 批量A/B比对总报告
    _set_run_font(title_run, bold=True, size=Pt(18))

    # -- metadata ----------------------------------------------------------------
    _add_heading(doc, "元数据", level=2)
    _kv_table(
        doc,
        [
            ("开始时间", str(meta.get("started_at", "-"))),
            ("结束时间", str(meta.get("finished_at", "-"))),
            ("耗时(秒)", str(meta.get("elapsed_seconds", "-"))),
            ("工具版本", str(meta.get("tool", "ab_compare_tool")) + " v" + str(meta.get("version", "-"))),
        ],
    )

    # -- overall summary ---------------------------------------------------------
    _add_heading(doc, "总体统计", level=2)
    _add_table(
        doc,
        ["指标", "数值"],
        [
            ["样本总数", str(summary.get("total_samples", 0))],
            ["成功样本数", str(summary.get("success_samples", 0))],
            ["失败样本数", str(summary.get("failed_samples", 0))],
            ["有差异样本数", str(summary.get("samples_with_diff", 0))],
            ["差异文件总数", str(summary.get("total_different_files", 0))],
        ],
        col_widths=[2.2, 1.2],
    )

    # -- sample detail table -----------------------------------------------------
    _add_heading(doc, "样本明细", level=2)
    if samples:
        sample_rows: List[List[str]] = []
        for item in samples:
            status = str(item.get("status", "-"))
            note = str(item.get("note", "") or item.get("error", "") or "")
            sample_rows.append(
                [
                    str(item.get("sample_id", "-")),
                    status,
                    str(item.get("different_file_count", 0)),
                    str(item.get("common_file_count", 0)),
                    _truncate_docx(str(item.get("a_dir", "-")), 60),
                    _truncate_docx(str(item.get("b_dir", "-")), 60),
                    _truncate_docx(note, 80) if note else "-",
                ]
            )
        table = doc.add_table(rows=1 + len(sample_rows), cols=7)
        table.style = _TABLE_STYLE
        headers = ["样本ID", "状态", "差异文件数", "共同文件数", "A目录", "B目录", "备注"]
        for col_idx, header_text in enumerate(headers):
            cell = table.rows[0].cells[col_idx]
            cell.text = ""
            run = cell.paragraphs[0].add_run(header_text)
            _set_run_font(run, bold=True, size=Pt(9))
            _set_cell_shading(cell, "D9E2F3")

        for row_idx, row_data in enumerate(sample_rows):
            for col_idx, cell_text in enumerate(row_data):
                cell = table.rows[row_idx + 1].cells[col_idx]
                cell.text = ""
                run = cell.paragraphs[0].add_run(str(cell_text))
                _set_run_font(run, size=Pt(9))
                # Color-code status column
                if col_idx == 1:
                    if cell_text == "ok":
                        _set_run_font(run, size=Pt(9), color=(0x1F, 0x8A, 0x43))  # green
                    elif cell_text == "failed":
                        _set_run_font(run, size=Pt(9), color=(0xC2, 0x3A, 0x3A))  # red
        doc.add_paragraph()
    else:
        _add_paragraph(doc, "无样本数据。")

    # -- per-sample diff details -------------------------------------------------
    _add_heading(doc, "各样本差异详情", level=1)
    max_sample_details = 30
    shown = 0
    for item in samples:
        if shown >= max_sample_details:
            _add_paragraph(
                doc,
                f"…（其余 {len(samples) - shown} 个样本的详情已省略，请参见单个报告文件。）",
                size=Pt(9),
            )
            break
        sample_id = str(item.get("sample_id", "-"))
        status = str(item.get("status", "-")).lower()
        if status != "ok":
            _add_heading(doc, f"{sample_id}（失败）", level=2)
            _add_paragraph(doc, str(item.get("error", "") or item.get("note", "") or "未知错误"))
            shown += 1
            continue

        # Load sample report.json for detailed diffs (always load for ok samples;
        # only_in_a/b files are not counted in different_file_count).
        report_json_path_str = str(item.get("report_json", ""))
        if not report_json_path_str:
            _add_heading(doc, f"{sample_id}（报告缺失）", level=2)
            shown += 1
            continue
        report_json_path = Path(report_json_path_str)
        if not report_json_path.exists():
            _add_heading(doc, f"{sample_id}（报告文件不存在）", level=2)
            shown += 1
            continue
        try:
            sample_report = json.loads(report_json_path.read_text(encoding="utf-8"))
        except Exception:
            _add_heading(doc, f"{sample_id}（报告读取失败）", level=2)
            shown += 1
            continue

        sample_diffs = sample_report.get("differences", []) or []
        sample_only_a = sample_report.get("only_in_a", []) or []
        sample_only_b = sample_report.get("only_in_b", []) or []

        diff_count = len(sample_diffs)
        has_any_diff = bool(sample_diffs or sample_only_a or sample_only_b)
        if not has_any_diff:
            _add_heading(doc, f"{sample_id}（无差异）", level=2)
            _add_paragraph(doc, "该样本 A/B 目录文件内容完全一致，无差异项。")
            shown += 1
            continue

        _add_heading(doc, sample_id, level=2)
        _kv_table(
            doc,
            [
                ("A 目录", str(item.get("a_dir", "-"))),
                ("B 目录", str(item.get("b_dir", "-"))),
                ("差异文件数", str(diff_count)),
                ("仅A存在", str(len(sample_only_a))),
                ("仅B存在", str(len(sample_only_b))),
                ("共同文件数", str(item.get("common_file_count", 0))),
            ],
        )
        _render_diff_details(doc, sample_diffs)
        shown += 1

    doc.save(str(output_path))
    return output_path
