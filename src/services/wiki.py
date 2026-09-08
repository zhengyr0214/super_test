from flask import Flask, request, jsonify, render_template,send_file,Response
from flask_cors import CORS
import json
import os
import re
from io import BytesIO
from datetime import datetime
import logging
import uuid
import html
import hashlib
from urllib.parse import quote

from config.logging_config import setup_logging

# 在程序最开始配置日志
setup_logging(
    log_level=logging.DEBUG,
    log_dir="logs",
    console_output=True,
    file_output=True
)

logger = logging.getLogger(__name__)

file_path = "D:\\zhengyr\\super_test_new\\src\\file\\order.txt"

word = {
  "success": True,
  "document": {
    "id": 1,
    "title": "新文档",
    "content": "<h1>新文档</h1><p>这里是新文档的内容，您可以在这里开始编辑...</p>",
    "lastEdited": "2025-05-28T12:00:00Z"
  }
}

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_DOCUMENT_FILE = os.path.join(BASE_DIR, "file", "word.txt")
DOCUMENT_FILE = os.environ.get("SUPER_TEST_WIKI_FILE", DEFAULT_DOCUMENT_FILE)

word = DOCUMENT_FILE

WIKI_IMAGE_REL_DIR = os.path.join('uploads', 'wiki')
WIKI_IMAGE_DIR = os.path.join(BASE_DIR, 'static', 'uploads', 'wiki')
WIKI_IMAGE_URL_PREFIX = '/static/uploads/wiki/'
IMAGE_SRC_PATTERN = re.compile(r"<img[^>]+src=['\"]([^'\"]+)['\"]", re.IGNORECASE)


def _ensure_wiki_image_dir():
    os.makedirs(WIKI_IMAGE_DIR, exist_ok=True)


def _guess_image_ext(part):
    content_type = str(getattr(part, 'content_type', '') or '').lower()
    if content_type.endswith('png'):
        return '.png'
    if content_type.endswith('jpeg') or content_type.endswith('jpg'):
        return '.jpg'
    if content_type.endswith('gif'):
        return '.gif'
    if content_type.endswith('bmp'):
        return '.bmp'
    if content_type.endswith('webp'):
        return '.webp'

    part_name = str(getattr(part, 'partname', '') or '')
    ext = os.path.splitext(part_name)[1].lower()
    return ext if ext else '.png'


def _save_docx_image_part(part, image_cache):
    try:
        blob = bytes(getattr(part, 'blob', b'') or b'')
    except Exception:
        blob = b''
    if not blob:
        return ''

    digest = hashlib.sha1(blob).hexdigest()
    if digest in image_cache:
        return image_cache[digest]

    _ensure_wiki_image_dir()
    ext = _guess_image_ext(part)
    filename = 'wiki_{}{}'.format(digest[:16], ext)
    abs_path = os.path.join(WIKI_IMAGE_DIR, filename)

    if not os.path.exists(abs_path):
        with open(abs_path, 'wb') as f:
            f.write(blob)

    url = WIKI_IMAGE_URL_PREFIX + filename
    image_cache[digest] = url
    return url


def _extract_local_wiki_image_files(content):
    html_text = str(content or '')
    file_paths = set()
    for src in IMAGE_SRC_PATTERN.findall(html_text):
        value = str(src or '').strip()
        if not value.startswith(WIKI_IMAGE_URL_PREFIX):
            continue

        # 去掉 query/hash
        normalized = value.split('?', 1)[0].split('#', 1)[0]
        filename = os.path.basename(normalized)
        if not filename:
            continue

        safe_name = os.path.basename(filename)
        file_paths.add(os.path.join(WIKI_IMAGE_DIR, safe_name))

    return file_paths


def _cleanup_unused_images(removed_content, docs):
    candidates = _extract_local_wiki_image_files(removed_content)
    if not candidates:
        return

    still_used = set()
    for doc in docs or []:
        if not isinstance(doc, dict):
            continue
        still_used.update(_extract_local_wiki_image_files(doc.get('content') or ''))

    for file_path in (candidates - still_used):
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception as e:
            logger.warning('删除WIKI图片失败: %s', e)


def get_banklist():
    logger.info("获取登记项目-开始处理")
    try:
        with open(file_path,'r',encoding='utf-8') as file:
            txt = file.read()
            logger.debug("登记项目：%s", txt)
        data = json.loads(txt)
        # 提取 projects 列表
        projects = data.get('projects', [])
        response = jsonify({
                "success": True,
                "projects": projects
            })
        logger.info("获取登记项目-处理完成！响应内容如下：%s",response)
        return response
    except Exception as e:
        logger.error("获取登记项目-捕获异常！异常原因为：%s", e)
        return "程序出错了！"



def add_banklist():
    logger.info("新增登记项目-开始处理")
    try:
        data = request.get_json()
        json_data = json.dumps(data, ensure_ascii=False, indent=4)
        with open(file_path,'w',encoding='utf-8') as file:
            file.write(json_data)
        response = jsonify({
            "success": True,
            "message": "提交订单成功"
        })
        logger.info("新增登记项目-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("新增登记项目-捕获异常！异常原因为：%s", e)
        return "程序出错了！"



# 添加新文档
def add_word():
    logger.info("新增WIKI文档-开始处理")
    try:
        data = request.get_json()
        doc_id = data.get('id')
        title = data.get('title')
        content = data.get('content')
        lastEdited = data.get('lastEdited')
        response = jsonify({
            "success": True,
            "document": {"id": doc_id, "title": title, "content": content, "lastEdited": lastEdited},
            "message": "文档已添加！"
        })
        logger.info("新增WIKI文档-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("新增WIKI文档-捕获异常！异常原因为：%s", e)
        return "程序出错了！"



def get_documents():
    logger.info("获取WIKI文档列表-开始处理")
    try:
        docs = _load_documents_store()

        response =  {
            "success": True,
            "documents": docs
        }
        logger.info("获取WIKI文档列表-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("获取WIKI文档列表-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def get_document(number,data):
    logger.info("保存WIKI文档-开始处理")
    try:
        json_data = json.dumps(data, ensure_ascii=False, indent=4)
        with open(word,'a',encoding='utf-8') as file:
            file.seek(0, 2)  # 移动到文件末尾
            if file.tell() != 0:
                file.write(',\n')  # 如果文件不是空的，写入换行和逗号
            file.write(json_data)
        response = jsonify({
            "success": True,
            "number": number,
            "message": "文档已保存！"
        })
        logger.info("保存WIKI文档-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("保存WIKI文档-捕获异常！异常原因为：%s", e)
        return "程序出错了！"






# 更新文档
def update_document(doc_id, data):
    logger.info("更新WIKI文档-开始处理")
    try:
        title = data.get('title')
        content = data.get('content')
        lastEdited = data.get('lastEdited')

        docs = _load_documents_store()
        target_id = str(doc_id)

        updated_doc = None
        old_content = ''
        for doc in docs:
            if str(doc.get("id")) == target_id:
                old_content = str(doc.get('content') or '')
                doc["title"] = title
                doc["content"] = content
                doc["lastEdited"] = lastEdited
                updated_doc = doc
                break

        if updated_doc is not None:
            _save_documents_store(docs)
            _cleanup_unused_images(old_content, docs)

            response = jsonify({
                "success": True,
                "document": updated_doc,
                "message": "文档已更新！"
            })
            logger.info("更新WIKI文档-处理完成！响应内容如下：%s", response)
            return response

        new_doc = {
            "id": data.get('id') or doc_id,
            "title": title,
            "content": content,
            "lastEdited": lastEdited
        }
        docs.append(new_doc)
        _save_documents_store(docs)

        response = jsonify({
            "success": True,
            "document": new_doc,
            "message": "文档已创建！"
        })
        logger.info("更新WIKI文档-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("更新WIKI文档-捕获异常！异常原因为：%s", e)
        return jsonify({"success": False, "message": "更新失败"}), 500


def delete_document(doc_id):
    logger.info("删除WIKI文档-开始处理")
    try:
        docs = _load_documents_store()
        target_id = str(doc_id)

        removed_doc = None
        remained = []
        for doc in docs:
            if removed_doc is None and str(doc.get('id')) == target_id:
                removed_doc = doc
            else:
                remained.append(doc)

        if removed_doc is None:
            return jsonify({"success": False, "message": "文档不存在"}), 404

        _save_documents_store(remained)
        _cleanup_unused_images(removed_doc.get('content') or '', remained)

        response = jsonify({
            "success": True,
            "id": removed_doc.get('id'),
            "message": "文档已删除！"
        })
        logger.info("删除WIKI文档-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("删除WIKI文档-捕获异常！异常原因为：%s", e)
        return jsonify({"success": False, "message": "删除失败"}), 500


def _safe_export_filename(name, default='wiki_document'):
    raw = str(name or '').strip()
    if not raw:
        raw = default
    sanitized = re.sub(r'[\\/:*?"<>|]+', '_', raw)
    sanitized = re.sub(r'\s+', ' ', sanitized).strip(' .')
    return sanitized or default


def _html_to_plain_text(content):
    html_text = str(content or '')
    html_text = re.sub(r'(?i)<br\s*/?>', '\n', html_text)
    html_text = re.sub(r'(?i)</(p|div|h[1-6]|tr)>', '\n', html_text)
    html_text = re.sub(r'(?i)</li>', '\n', html_text)
    html_text = re.sub(r'(?i)<li[^>]*>', '- ', html_text)
    html_text = re.sub(r'(?i)</table>', '\n', html_text)
    html_text = re.sub(r'<[^>]+>', '', html_text)
    html_text = html.unescape(html_text)
    html_text = re.sub(r'\n{3,}', '\n\n', html_text)
    return html_text.strip()


def _html_to_docx_bytes(title, content):
    from docx import Document
    from docx.shared import Inches

    html_text = str(content or '')
    doc = Document()
    if str(title or '').strip():
        doc.add_heading(str(title).strip(), level=1)

    block_pattern = re.compile(r'(?is)<h([1-6])[^>]*>(.*?)</h\1>|<p[^>]*>(.*?)</p>|<li[^>]*>(.*?)</li>|<img[^>]*src=["\']([^"\']+)["\'][^>]*>|(<table[^>]*>.*?</table>)')
    blocks = list(block_pattern.finditer(html_text))

    def clean_text(fragment):
        value = str(fragment or '')
        value = re.sub(r'(?i)<br\s*/?>', '\n', value)
        value = re.sub(r'<[^>]+>', '', value)
        return html.unescape(value).strip()

    def add_images_from_fragment(fragment, target_paragraph=None, width=None):
        fragment_text = str(fragment or '')
        src_list = re.findall(r'(?is)<img[^>]*src=["\']([^"\']+)["\'][^>]*>', fragment_text)
        picture_width = width if width is not None else Inches(5.8)
        for src in src_list:
            normalized = str(src).split('?', 1)[0].split('#', 1)[0].strip()
            if not normalized:
                continue

            static_index = normalized.find(WIKI_IMAGE_URL_PREFIX)
            if static_index >= 0:
                normalized = normalized[static_index:]

            if not normalized.startswith(WIKI_IMAGE_URL_PREFIX):
                continue

            filename = os.path.basename(normalized)
            abs_path = os.path.join(WIKI_IMAGE_DIR, filename)
            if os.path.exists(abs_path):
                try:
                    if target_paragraph is not None:
                        target_paragraph.add_run().add_picture(abs_path, width=picture_width)
                    else:
                        doc.add_picture(abs_path, width=picture_width)
                except Exception:
                    pass

    def add_table_from_fragment(fragment):
        fragment_text = str(fragment or '')
        row_fragments = re.findall(r'(?is)<tr[^>]*>(.*?)</tr>', fragment_text)
        parsed_rows = []
        max_cols = 0

        for row_html in row_fragments:
            cell_fragments = re.findall(r'(?is)<t[hd][^>]*>(.*?)</t[hd]>', row_html)
            if not cell_fragments:
                continue
            parsed_rows.append(cell_fragments)
            max_cols = max(max_cols, len(cell_fragments))

        if not parsed_rows or max_cols <= 0:
            table_text = clean_text(fragment_text)
            if table_text:
                doc.add_paragraph(table_text)
            return

        table = doc.add_table(rows=len(parsed_rows), cols=max_cols)
        try:
            table.style = 'Table Grid'
        except Exception:
            pass

        for row_index, cell_list in enumerate(parsed_rows):
            for col_index in range(max_cols):
                cell = table.cell(row_index, col_index)
                cell_fragment = cell_list[col_index] if col_index < len(cell_list) else ''
                cell_text = clean_text(cell_fragment)

                cell.text = ''
                paragraph = cell.paragraphs[0] if cell.paragraphs else cell.add_paragraph()
                if cell_text:
                    paragraph.add_run(cell_text)

                if re.search(r'(?is)<img[^>]*src=["\']', cell_fragment):
                    image_paragraph = cell.add_paragraph() if cell_text else paragraph
                    add_images_from_fragment(cell_fragment, target_paragraph=image_paragraph, width=Inches(2.2))

    if not blocks:
        plain = _html_to_plain_text(html_text)
        if plain:
            doc.add_paragraph(plain)
    else:
        for match in blocks:
            heading_level, heading_body, p_body, li_body, img_src, table_html = match.groups()

            if heading_level and heading_body is not None:
                text = clean_text(heading_body)
                if text:
                    level = max(1, min(6, int(heading_level)))
                    doc.add_heading(text, level=level)
                add_images_from_fragment(heading_body)
                continue

            if p_body is not None:
                text = clean_text(p_body)
                if text:
                    doc.add_paragraph(text)
                add_images_from_fragment(p_body)
                continue

            if li_body is not None:
                text = clean_text(li_body)
                if text:
                    doc.add_paragraph(text, style='List Bullet')
                add_images_from_fragment(li_body)
                continue

            if img_src:
                add_images_from_fragment('<img src="{}" />'.format(img_src))
                continue

            if table_html:
                add_table_from_fragment(table_html)

    buffer = BytesIO()
    doc.save(buffer)
    return buffer.getvalue()


def export_document(doc_id):
    logger.info("导出WIKI文档-开始处理")
    try:
        docs = _load_documents_store()
        target_id = str(doc_id)
        target_doc = None

        for doc in docs:
            if str(doc.get('id')) == target_id:
                target_doc = doc
                break

        if target_doc is None:
            return jsonify({'success': False, 'message': '文档不存在'}), 404

        doc_title = str(target_doc.get('title') or '未命名文档')
        doc_content = str(target_doc.get('content') or '')
        format_type = str(request.args.get('format', 'html') or 'html').strip().lower()
        filename_base = _safe_export_filename(doc_title)

        if format_type == 'txt':
            text_body = _html_to_plain_text(doc_content)
            response = Response(text_body, mimetype='text/plain; charset=utf-8')
            response.headers['Content-Disposition'] = "attachment; filename*=UTF-8''{}.txt".format(quote(filename_base))
            logger.info("导出WIKI文档-处理完成，格式=txt")
            return response

        if format_type == 'json':
            body = json.dumps(target_doc, ensure_ascii=False, indent=2)
            response = Response(body, mimetype='application/json; charset=utf-8')
            response.headers['Content-Disposition'] = "attachment; filename*=UTF-8''{}.json".format(quote(filename_base))
            logger.info("导出WIKI文档-处理完成，格式=json")
            return response

        if format_type == 'docx':
            body = _html_to_docx_bytes(doc_title, doc_content)
            response = Response(body, mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
            response.headers['Content-Disposition'] = "attachment; filename*=UTF-8''{}.docx".format(quote(filename_base))
            logger.info("导出WIKI文档-处理完成，格式=docx")
            return response

        html_doc = """<!DOCTYPE html>
<html lang=\"zh-CN\">
<head>
  <meta charset=\"UTF-8\" />
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\" />
  <title>{title}</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, 'PingFang SC', 'Microsoft YaHei', sans-serif; margin: 24px; color: #111827; line-height: 1.65; }}
    img {{ max-width: 100%; height: auto; }}
    table {{ width: 100%; border-collapse: collapse; margin: 12px 0; }}
    th, td {{ border: 1px solid #e5e7eb; padding: 8px 10px; text-align: left; vertical-align: top; }}
    h1, h2, h3, h4, h5, h6 {{ margin: 16px 0 10px; }}
    p {{ margin: 10px 0; }}
  </style>
</head>
<body>
{content}
</body>
</html>
""".format(title=html.escape(doc_title), content=doc_content)

        if format_type == 'doc':
            response = Response(html_doc, mimetype='application/msword; charset=utf-8')
            response.headers['Content-Disposition'] = "attachment; filename*=UTF-8''{}.doc".format(quote(filename_base))
            logger.info("导出WIKI文档-处理完成，格式=doc")
            return response

        response = Response(html_doc, mimetype='text/html; charset=utf-8')
        response.headers['Content-Disposition'] = "attachment; filename*=UTF-8''{}.html".format(quote(filename_base))

        logger.info("导出WIKI文档-处理完成，格式=html")
        return response
    except Exception as e:
        logger.error("导出WIKI文档-捕获异常！异常原因为：%s", e)
        return jsonify({'success': False, 'message': '导出失败'}), 500


def _now_iso():
    return datetime.now().isoformat()


def _gen_doc_id(prefix='doc'):
    return '{}_{}'.format(prefix, uuid.uuid4().hex[:12])


def _load_documents_store():
    try:
        folder = os.path.dirname(DOCUMENT_FILE)
        if folder and not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)

        if not os.path.exists(DOCUMENT_FILE):
            with open(DOCUMENT_FILE, 'w', encoding='utf-8') as f:
                json.dump([], f, ensure_ascii=False, indent=2)
            return []

        with open(DOCUMENT_FILE, 'r', encoding='utf-8') as file:
            raw = file.read().strip()
        if not raw:
            return []

        docs = json.loads(raw)

        if isinstance(docs, list):
            return docs

        if isinstance(docs, dict):
            if isinstance(docs.get('documents'), list):
                return docs.get('documents')

            if docs.get('id') is not None or docs.get('title') is not None or docs.get('content') is not None:
                return [docs]

        return []
    except Exception as e:
        logger.error('读取WIKI文档存储失败: %s', e)
        return []

def _save_documents_store(docs):
    folder = os.path.dirname(DOCUMENT_FILE)
    if folder and not os.path.exists(folder):
        os.makedirs(folder, exist_ok=True)
    with open(DOCUMENT_FILE, 'w', encoding='utf-8') as file:
        json.dump(docs, file, ensure_ascii=False, indent=2)


def _decode_bytes(raw):
    for enc in ('utf-8', 'utf-8-sig', 'gbk', 'gb2312', 'latin1'):
        try:
            return raw.decode(enc)
        except Exception:
            continue
    return raw.decode('utf-8', errors='ignore')


def _looks_like_html(text):
    return bool(re.search(r'<[a-zA-Z/][^>]*>', str(text or '')))


def _to_html_content(text):
    src = str(text or '').strip()
    if not src:
        return '<p></p>'
    if _looks_like_html(src):
        return src

    escaped_lines = [html.escape(line) for line in src.splitlines()]
    if not escaped_lines:
        return '<p></p>'
    return '<p>' + '<br>'.join(escaped_lines) + '</p>'


def _normalize_import_doc(title, content):
    return {
        'id': _gen_doc_id('imp'),
        'title': str(title or '导入文档').strip() or '导入文档',
        'content': _to_html_content(content),
        'lastEdited': _now_iso()
    }


def _parse_json_documents(text, fallback_title='导入文档'):
    parsed = json.loads(text)

    if isinstance(parsed, dict) and isinstance(parsed.get('documents'), list):
        parsed = parsed.get('documents')

    docs = []
    if isinstance(parsed, list):
        for idx, item in enumerate(parsed, 1):
            if not isinstance(item, dict):
                continue
            title = item.get('title') or '{}{}'.format(fallback_title, idx)
            content = item.get('content') or item.get('body') or ''
            docs.append(_normalize_import_doc(title, content))
    elif isinstance(parsed, dict):
        title = parsed.get('title') or fallback_title
        content = parsed.get('content') or parsed.get('body') or json.dumps(parsed, ensure_ascii=False, indent=2)
        docs.append(_normalize_import_doc(title, content))

    return docs


def _docx_run_to_html(run, doc=None, image_cache=None):
    fragments = []

    value = str(getattr(run, 'text', '') or '')
    if value:
        fragment = html.escape(value).replace('\n', '<br>')

        if getattr(run, 'bold', False):
            fragment = '<strong>{}</strong>'.format(fragment)
        if getattr(run, 'italic', False):
            fragment = '<em>{}</em>'.format(fragment)
        if getattr(run, 'underline', False):
            fragment = '<u>{}</u>'.format(fragment)

        fragments.append(fragment)

    if doc is not None:
        cache = image_cache if isinstance(image_cache, dict) else {}
        try:
            blips = run._element.xpath('.//a:blip')
        except Exception:
            blips = []

        for blip in blips:
            rid = blip.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
            if not rid:
                continue
            try:
                part = doc.part.related_parts.get(rid)
            except Exception:
                part = None
            if not part:
                continue

            img_url = _save_docx_image_part(part, cache)
            if img_url:
                fragments.append('<img src="{}" alt="文档图片" />'.format(img_url))

    return ''.join(fragments)


def _docx_paragraph_to_html(paragraph, doc=None, image_cache=None):
    style_name = ''
    try:
        style_name = str(paragraph.style.name or '')
    except Exception:
        style_name = ''

    fragments = []
    for run in getattr(paragraph, 'runs', []):
        run_html = _docx_run_to_html(run, doc=doc, image_cache=image_cache)
        if run_html:
            fragments.append(run_html)

    inner = ''.join(fragments).strip()
    if not inner:
        fallback = html.escape(str(getattr(paragraph, 'text', '') or '').strip())
        inner = fallback.replace('\n', '<br>') if fallback else ''

    if not inner:
        return 'empty', ''

    style_lower = style_name.lower()

    if style_lower.startswith('heading'):
        level = 2
        match = re.search(r'(\d+)', style_lower)
        if match:
            level = max(1, min(6, int(match.group(1))))
        return 'block', '<h{}>{}</h{}>'.format(level, inner, level)

    if style_lower.startswith('title'):
        return 'block', '<h1>{}</h1>'.format(inner)

    if style_lower.startswith('subtitle'):
        return 'block', '<h2>{}</h2>'.format(inner)

    is_list = False
    try:
        ppr = paragraph._p.pPr
        is_list = bool(ppr is not None and ppr.numPr is not None)
    except Exception:
        is_list = False

    if is_list or 'list' in style_lower or '列表' in style_name:
        list_kind = 'ol' if ('number' in style_lower or '编号' in style_name or '序号' in style_name) else 'ul'
        return list_kind, '<li>{}</li>'.format(inner)

    return 'block', '<p>{}</p>'.format(inner)


def _extract_docx_html(raw):
    from docx import Document
    from io import BytesIO
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    doc = Document(BytesIO(raw))

    blocks = []
    image_cache = {}
    pending_list_kind = None
    pending_list_items = []

    def flush_list():
        nonlocal pending_list_kind, pending_list_items
        if pending_list_kind and pending_list_items:
            blocks.append('<{k}>{items}</{k}>'.format(k=pending_list_kind, items=''.join(pending_list_items)))
        pending_list_kind = None
        pending_list_items = []

    for child in doc.element.body.iterchildren():
        tag = str(child.tag or '').lower()

        if tag.endswith('}p'):
            paragraph = Paragraph(child, doc)
            kind, snippet = _docx_paragraph_to_html(paragraph, doc=doc, image_cache=image_cache)
            if not snippet:
                continue

            if kind in ('ul', 'ol'):
                if pending_list_kind != kind:
                    flush_list()
                    pending_list_kind = kind
                pending_list_items.append(snippet)
            else:
                flush_list()
                blocks.append(snippet)

        elif tag.endswith('}tbl'):
            flush_list()
            table = Table(child, doc)
            row_html = []
            for row in table.rows:
                cell_html = []
                for cell in row.cells:
                    cell_blocks = []
                    cell_list_kind = None
                    cell_list_items = []

                    def flush_cell_list():
                        nonlocal cell_list_kind, cell_list_items
                        if cell_list_kind and cell_list_items:
                            cell_blocks.append('<{k}>{items}</{k}>'.format(k=cell_list_kind, items=''.join(cell_list_items)))
                        cell_list_kind = None
                        cell_list_items = []

                    for paragraph in cell.paragraphs:
                        kind, snippet = _docx_paragraph_to_html(paragraph, doc=doc, image_cache=image_cache)
                        if not snippet:
                            continue

                        if kind in ('ul', 'ol'):
                            if cell_list_kind != kind:
                                flush_cell_list()
                                cell_list_kind = kind
                            cell_list_items.append(snippet)
                        else:
                            flush_cell_list()
                            cell_blocks.append(snippet)

                    flush_cell_list()

                    if cell_blocks:
                        cell_inner = ''.join(cell_blocks)
                    else:
                        fallback = '\n'.join([
                            str(p.text or '').strip() for p in cell.paragraphs if str(p.text or '').strip()
                        ])
                        cell_inner = html.escape(fallback).replace('\n', '<br>')

                    cell_html.append('<td>{}</td>'.format(cell_inner))
                row_html.append('<tr>{}</tr>'.format(''.join(cell_html)))

            if row_html:
                blocks.append('<table><tbody>{}</tbody></table>'.format(''.join(row_html)))

    flush_list()

    compact = []
    previous = None
    for block in blocks:
        if block != previous:
            compact.append(block)
        previous = block

    return ''.join(compact).strip()


def import_word():
    logger.info('导入WIKI文档-开始处理')
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': '请先选择导入文件'}), 400

        upload = request.files.get('file')
        filename = str(upload.filename or '').strip()
        if not filename:
            return jsonify({'success': False, 'message': '文件名为空'}), 400

        ext = os.path.splitext(filename)[1].lower()
        supported = {'.txt', '.md', '.html', '.htm', '.json', '.docx'}
        if ext not in supported:
            return jsonify({'success': False, 'message': '仅支持 txt/md/html/json/docx 导入'}), 400

        raw = upload.read()
        imported_docs = []
        base_title = os.path.splitext(os.path.basename(filename))[0] or '导入文档'

        if ext in ('.txt', '.md', '.html', '.htm'):
            text = _decode_bytes(raw)
            imported_docs = [_normalize_import_doc(base_title, text)]
        elif ext == '.json':
            text = _decode_bytes(raw)
            imported_docs = _parse_json_documents(text, base_title)
            if not imported_docs:
                imported_docs = [_normalize_import_doc(base_title, text)]
        elif ext == '.docx':
            try:
                html_content = _extract_docx_html(raw)
                if not html_content:
                    return jsonify({'success': False, 'message': 'DOCX中未解析到可读内容（可能主要是图片/形状）'}), 400
                imported_docs = [_normalize_import_doc(base_title, html_content)]
            except Exception as e:
                logger.error('解析DOCX失败: %s', e)
                return jsonify({'success': False, 'message': 'DOCX解析失败，请确认文件内容有效'}), 400

        if not imported_docs:
            return jsonify({'success': False, 'message': '未解析到可导入内容'}), 400

        docs = _load_documents_store()
        docs.extend(imported_docs)
        _save_documents_store(docs)

        response = jsonify({
            'success': True,
            'documents': imported_docs,
            'count': len(imported_docs),
            'message': '导入成功'
        })
        logger.info('导入WIKI文档-处理完成，导入数量=%s', len(imported_docs))
        return response
    except Exception as e:
        logger.error('导入WIKI文档-捕获异常！异常原因为：%s', e)
        return jsonify({'success': False, 'message': '导入失败: {}'.format(e)}), 500






