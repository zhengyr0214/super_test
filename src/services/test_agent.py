# -*- coding: utf-8 -*-
"""测试Agent服务：输入需求 → 检索知识库 → 生成版本/需求/计划/案例/回归脚本"""
import json
import os
import shutil
from config.config import Config
import re
import uuid
import logging
import html
from collections import Counter
from difflib import SequenceMatcher
from datetime import datetime
import requests
from flask import request, jsonify, Response

from config.logging_config import setup_logging

setup_logging(log_level=logging.INFO, log_dir="logs", console_output=True, file_output=True)
logger = logging.getLogger(__name__)

# ===== DeepSeek 配置 =====
DEEPSEEK_URL = "https://api.deepseek.com/v1/chat/completions"
DEEPSEEK_KEY = "sk-30b411bab266427598e2cbf82e251b8e"

# ===== 数据文件路径（与 testjih.py 一致）=====
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILE_DIR = os.path.join(BASE_DIR, 'file')
VERSIONS_FILE = os.path.join(FILE_DIR, 'versions.txt')
REQUIREMENTS_FILE = os.path.join(FILE_DIR, 'requirements.txt')
PLAN_FILE = os.path.join(FILE_DIR, 'plan.txt')
WIKI_FILE = os.path.join(FILE_DIR, 'word.txt')
_DEFAULT_NAOTU_DIR = os.path.join(BASE_DIR, 'naotu-file')
# 与案例仓库(anli.py)保持一致：优先环境变量，避免写入/读取目录不一致
NAOTU_DIR = os.environ.get('SUPER_TEST_NAOTU_DIR', _DEFAULT_NAOTU_DIR)
TEST_CASE_DIR = os.path.join(FILE_DIR, 'test_case')
AGENT_IMPORT_DIR = os.path.join(FILE_DIR, 'uploads', 'agent_requirement')
REQUIREMENT_ATTACHMENTS_DIR = os.path.join(FILE_DIR, 'requirements')
os.makedirs(AGENT_IMPORT_DIR, exist_ok=True)
os.makedirs(REQUIREMENT_ATTACHMENTS_DIR, exist_ok=True)


# ========== AI 调用 ==========
def call_deepseek(system_prompt, user_prompt, max_tokens=4000, temperature=0.5, timeout_sec=180):
    """调用 DeepSeek，返回文本内容（失败时返回None，不抛异常）"""
    headers = {"Authorization": f"Bearer {DEEPSEEK_KEY}", "Content-Type": "application/json"}
    payload = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
        "stream": False
    }
    try:
        resp = requests.post(DEEPSEEK_URL, headers=headers, data=json.dumps(payload), timeout=timeout_sec)
    except Exception as exc:
        logger.error("DeepSeek网络异常: %s", exc)
        return None

    if resp.status_code != 200:
        logger.error("DeepSeek调用失败: %s %s", resp.status_code, resp.text[:300])
        return None

    try:
        data = resp.json()
        choices = data.get("choices") or []
        if choices and isinstance(choices[0], dict):
            message = choices[0].get("message") or {}
            content = message.get("content")
            if content:
                return content
    except Exception as exc:
        logger.error("DeepSeek响应解析失败: %s", exc)
    return None



def extract_json(text):
    """从AI返回文本中提取JSON（支持对象和数组）"""
    if not text:
        return None
    # 尝试直接解析
    try:
        return json.loads(text)
    except Exception:
        pass
    # 提取 ```json ... ``` 块
    m = re.search(r'```json\s*(.*?)\s*```', text, re.S)
    if m:
        try:
            return json.loads(m.group(1))
        except Exception:
            pass
    # 提取第一个 { ... } 对象
    m = re.search(r'\{.*\}', text, re.S)
    if m:
        try:
            return json.loads(m.group(0))
        except Exception:
            pass
    # 提取第一个 [ ... ] 数组
    m = re.search(r'\[.*\]', text, re.S)
    if m:
        try:
            return json.loads(m.group(0))
        except Exception:
            pass
    return None


# ========== 知识库检索 ==========
def search_wiki(keywords, limit=5, max_chars=2000):
    """按关键词检索wiki文档标题和正文"""
    if not os.path.exists(WIKI_FILE):
        return [], []
    try:
        with open(WIKI_FILE, 'r', encoding='utf-8') as f:
            content = f.read().strip()
        if not content:
            return [], []
        docs = json.loads(content)
        if not isinstance(docs, list):
            return [], []
    except Exception as e:
        logger.error("读取wiki文件失败: %s", e)
        return [], []

    kw_list = [k.strip() for k in keywords if k and len(k.strip()) >= 2]
    matched = []
    for doc in docs:
        title = str(doc.get('title', ''))
        body = str(doc.get('content', ''))
        hit = []
        for kw in kw_list:
            if kw in title or kw in body:
                hit.append(kw)
        if hit:
            snippet = body[:max_chars]
            matched.append({'title': title, 'hit': hit, 'snippet': snippet})

    # 按命中关键词数量排序
    matched.sort(key=lambda d: len(d['hit']), reverse=True)
    return matched[:limit], kw_list



# ========== 导入需求解析 ==========
def _decode_upload_bytes(raw):
    for enc in ('utf-8', 'utf-8-sig', 'gbk', 'gb2312', 'latin1'):
        try:
            return raw.decode(enc)
        except Exception:
            continue
    return raw.decode('utf-8', errors='ignore')


def _strip_html_to_text(html_content):
    body = str(html_content or '')
    if not body:
        return ''
    body = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', '\n', body)
    body = re.sub(r'(?i)<br\s*/?>', '\n', body)
    body = re.sub(r'(?i)</(p|div|li|tr|h[1-6]|table|section|article)>', '\n', body)
    body = re.sub(r'<[^>]+>', ' ', body)
    body = html.unescape(body)
    body = re.sub(r'\r\n?', '\n', body)
    body = re.sub(r'[ \t]+\n', '\n', body)
    body = re.sub(r'\n{3,}', '\n\n', body)
    return body.strip()


def _extract_docx_requirement_text(raw):
    try:
        from docx import Document
        from io import BytesIO
    except Exception as exc:
        raise RuntimeError('当前环境缺少 python-docx 依赖') from exc

    doc = Document(BytesIO(raw))
    lines = []

    def _push(value):
        txt = str(value or '').strip()
        if txt:
            lines.append(txt)

    for paragraph in doc.paragraphs:
        _push(paragraph.text)

    for table in doc.tables:
        for row in table.rows:
            cells = [str(cell.text or '').strip() for cell in row.cells]
            cells = [x for x in cells if x]
            if cells:
                _push(' | '.join(cells))

    if not lines:
        return ''

    text = '\n'.join(lines)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()




def _safe_attachment_name(filename):
    raw = str(filename or '').strip()
    if not raw:
        return 'agent_requirement.txt'
    raw = os.path.basename(raw)
    raw = re.sub(r'[\/:*?"<>|]+', '_', raw)
    raw = re.sub(r'\s+', '_', raw)
    return raw[:120] or 'agent_requirement.txt'


def _format_file_size(file_path):
    try:
        size = float(os.path.getsize(file_path))
    except Exception:
        return '未知'
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024.0:
            return '{:.1f} {}'.format(size, unit)
        size /= 1024.0
    return '{:.1f} TB'.format(size)


def _save_agent_import_file(filename, raw):
    original_name = str(filename or '').strip() or 'agent_requirement.txt'
    safe_name = _safe_attachment_name(original_name)
    ext = os.path.splitext(safe_name)[1].lower() or '.txt'
    stamp = datetime.now().strftime('%Y%m%d%H%M%S')
    temp_filename = 'agent_import_{}_{}{}'.format(stamp, uuid.uuid4().hex[:8], ext)
    temp_path = os.path.join(AGENT_IMPORT_DIR, temp_filename)
    with open(temp_path, 'wb') as fp:
        fp.write(raw)

    return {
        'type': 'agent_import',
        'temp_filename': temp_filename,
        'original_name': original_name,
        'ext': ext,
        'size': _format_file_size(temp_path)
    }


def _materialize_requirement_attachment(imported_meta):
    meta = imported_meta if isinstance(imported_meta, dict) else {}
    attachment = meta.get('imported_attachment') if isinstance(meta.get('imported_attachment'), dict) else meta
    if not isinstance(attachment, dict):
        return None

    temp_filename = str(attachment.get('temp_filename') or '').strip()
    if not temp_filename:
        return None

    src_path = os.path.normpath(os.path.join(AGENT_IMPORT_DIR, temp_filename))
    base_dir = os.path.normpath(AGENT_IMPORT_DIR)
    try:
        if os.path.commonpath([src_path, base_dir]) != base_dir:
            logger.warning('Agent附件挂载跳过：临时文件路径非法(%s)', temp_filename)
            return None
    except Exception:
        logger.warning('Agent附件挂载跳过：临时文件路径校验失败(%s)', temp_filename)
        return None

    if not os.path.exists(src_path) or not os.path.isfile(src_path):
        logger.warning('Agent附件挂载跳过：临时文件不存在(%s)', temp_filename)
        return None

    original_name = str(attachment.get('original_name') or temp_filename).strip() or temp_filename
    safe_name = _safe_attachment_name(original_name)
    unique_name = 'req_agent_{}_{}_{}'.format(datetime.now().strftime('%Y%m%d%H%M%S'), uuid.uuid4().hex[:6], safe_name)
    dest_path = os.path.join(REQUIREMENT_ATTACHMENTS_DIR, unique_name)

    try:
        shutil.copy2(src_path, dest_path)
    except Exception as exc:
        logger.warning('Agent附件挂载失败：复制文件异常(%s)', exc)
        return None

    return {
        'id': 1,
        'name': original_name,
        'size': _format_file_size(dest_path),
        'filename': unique_name
    }
def _parse_requirement_upload(filename, raw):
    if not raw:
        raise ValueError('上传文件为空')

    name = str(filename or '').strip()
    ext = os.path.splitext(name)[1].lower()

    if ext in ('.txt', '.md', '.markdown'):
        content = _decode_upload_bytes(raw)
    elif ext in ('.html', '.htm'):
        content = _strip_html_to_text(_decode_upload_bytes(raw))
    elif ext == '.json':
        decoded = _decode_upload_bytes(raw)
        try:
            parsed = json.loads(decoded)
            if isinstance(parsed, dict):
                candidate = parsed.get('requirement') or parsed.get('content') or parsed.get('desc') or parsed.get('description')
                if isinstance(candidate, (dict, list)):
                    content = json.dumps(candidate, ensure_ascii=False, indent=2)
                elif candidate is not None:
                    content = str(candidate)
                else:
                    content = json.dumps(parsed, ensure_ascii=False, indent=2)
            elif isinstance(parsed, list):
                if all(not isinstance(x, (dict, list)) for x in parsed):
                    content = '\n'.join([str(x) for x in parsed])
                else:
                    content = json.dumps(parsed, ensure_ascii=False, indent=2)
            else:
                content = str(parsed)
        except Exception:
            content = decoded
    elif ext == '.docx':
        content = _extract_docx_requirement_text(raw)
    elif ext == '.doc':
        raise ValueError('暂不支持 .doc，请先另存为 .docx 后再导入')
    else:
        raise ValueError('仅支持 docx/txt/md/html/json 文件导入')

    content = str(content or '').strip()
    content = re.sub(r'\r\n?', '\n', content)
    content = re.sub(r'\n{3,}', '\n\n', content).strip()
    if not content:
        raise ValueError('未解析到可用内容，请检查文件是否为文本内容')

    original_len = len(content)
    max_chars = 300000
    truncated = False
    if original_len > max_chars:
        content = content[:max_chars].rstrip()
        truncated = True

    meta = {
        'filename': name,
        'ext': ext,
        'chars': len(content),
        'original_chars': original_len,
        'truncated': truncated,
        'limit_chars': max_chars
    }
    return content, meta


def test_agent_parse_requirement():
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': '请先选择导入文件'}), 400

        upload = request.files.get('file')
        filename = str(upload.filename or '').strip()
        if not filename:
            return jsonify({'success': False, 'error': '文件名不能为空'}), 400

        raw = upload.read()
        requirement_text, meta = _parse_requirement_upload(filename, raw)
        selected_type = ''
        try:
            selected_type = str((request.form or {}).get('doc_type') or '').strip()
        except Exception:
            selected_type = ''
        resolved_type = normalize_doc_type(selected_type, requirement_text)
        meta = dict(meta or {})
        meta['doc_type'] = resolved_type
        try:
            meta['imported_attachment'] = _save_agent_import_file(filename, raw)
        except Exception as save_exc:
            logger.warning('保存Agent导入原文件失败: %s', save_exc)
            meta['attachment_error'] = str(save_exc)

        return jsonify({'success': True, 'requirement': requirement_text, 'meta': meta, 'doc_type': resolved_type})
    except ValueError as exc:
        return jsonify({'success': False, 'error': str(exc)}), 400
    except Exception as exc:
        logger.exception('解析导入需求失败')
        return jsonify({'success': False, 'error': '导入解析失败: {}'.format(exc)}), 500


# ========== 阶段实现 ==========
def sse_event(event, data):
    """构造SSE消息"""
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


def infer_doc_type_from_text(text):
    raw = str(text or '').strip().lower()
    if not raw:
        return 'requirement'

    api_hits = 0
    biz_hits = 0

    api_patterns = [
        r'\b(get|post|put|delete|patch)\b',
        r'/[a-z0-9_\-/]{3,}',
        r'\bhttp[s]?://',
        r'\bswagger\b',
        r'\bopenapi\b',
        r'\bjson\b',
        r'\bheader\b',
        r'\btoken\b',
        r'\bpayload\b',
        r'接口',
        r'报文',
        r'字段',
        r'参数',
        r'状态码',
        r'错误码'
    ]
    biz_patterns = [
        r'需求', r'业务', r'流程', r'页面', r'按钮', r'角色', r'审批', r'订单', r'用户', r'配置', r'策略'
    ]

    for p in api_patterns:
        if re.search(p, raw):
            api_hits += 1
    for p in biz_patterns:
        if re.search(p, raw):
            biz_hits += 1

    if api_hits >= 3 and biz_hits <= 1:
        return 'api'
    if api_hits >= 2 and biz_hits >= 2:
        return 'mixed'
    return 'requirement'


def normalize_doc_type(value, requirement_text=''):
    raw = str(value or '').strip().lower()
    mapping = {
        'req': 'requirement',
        'requirement': 'requirement',
        '需求': 'requirement',
        'api': 'api',
        'interface': 'api',
        '接口': 'api',
        'mixed': 'mixed',
        'hybrid': 'mixed',
        '混合': 'mixed'
    }

    if raw in ('', 'auto', '自动', '自动识别'):
        return infer_doc_type_from_text(requirement_text)
    return mapping.get(raw, infer_doc_type_from_text(requirement_text))


def stage_understand_requirement(requirement, doc_type='requirement'):
    """阶段1：理解需求/接口（按文档类型分流提示词）"""
    mode = normalize_doc_type(doc_type, requirement)

    prompt_map = {
        'requirement': "你是一个资深的软件测试架构师。请分析用户输入的需求，提取：业务模块、核心功能点、关键流程、验收标准、测试重点。只输出JSON，格式：{\"module\":\"模块名\",\"features\":[\"功能点1\",...],\"flow\":[\"流程1\",...],\"acceptance\":[\"验收标准1\",...],\"focus\":[\"测试重点1\",...]}",
        'api': "你是接口测试专家。请从接口文档中提取：接口模块、关键接口能力点、调用链路、接口验收标准（状态码/响应结构/错误码）、测试重点（鉴权/边界/幂等/异常）。只输出JSON，格式：{\"module\":\"接口模块\",\"features\":[\"接口能力点1\",...],\"flow\":[\"调用链路1\",...],\"acceptance\":[\"接口验收标准1\",...],\"focus\":[\"接口测试重点1\",...]}",
        'mixed': "你是测试分析专家。输入可能同时包含需求与接口信息。请提取：业务模块、核心功能点、关键流程、验收标准、测试重点（需覆盖业务+接口）。只输出JSON，格式：{\"module\":\"模块名\",\"features\":[\"功能点1\",...],\"flow\":[\"流程1\",...],\"acceptance\":[\"验收标准1\",...],\"focus\":[\"测试重点1\",...]}"
    }

    sys_prompt = prompt_map.get(mode, prompt_map['requirement'])
    result = call_deepseek(sys_prompt, requirement, max_tokens=2200, temperature=0.25)
    parsed = extract_json(result) or {}
    if isinstance(parsed, dict):
        parsed['doc_type'] = mode
    return parsed



def _split_to_items(value):
    if value is None:
        return []
    if isinstance(value, list):
        raw_list = value
    else:
        raw_list = [value]

    out = []
    for entry in raw_list:
        txt = str(entry or "").strip()
        if not txt:
            continue
        parts = re.split(r"[\n\r,;|]+", txt)
        for part in parts:
            item = str(part or "").strip(" \t.")
            if item:
                out.append(item)
    return out


def _unique_items(items, limit=12):
    result = []
    seen = set()
    for item in items:
        norm = str(item or "").strip()
        if not norm:
            continue
        key = norm.lower()
        if key in seen:
            continue
        seen.add(key)
        result.append(norm)
        if len(result) >= limit:
            break
    return result


def _split_requirement_chunks(requirement_text, chunk_size=7000):
    text = str(requirement_text or '').strip()
    if not text:
        return []

    text = re.sub(r'\r\n?', '\n', text)
    text = re.sub(r'\n{3,}', '\n\n', text)

    chunks = []
    current = []
    current_len = 0

    for line in text.split('\n'):
        unit = line + '\n'
        if len(unit) > chunk_size:
            if current:
                block = ''.join(current).strip()
                if block:
                    chunks.append(block)
                current = []
                current_len = 0
            start = 0
            while start < len(unit):
                part = unit[start:start + chunk_size].strip()
                if part:
                    chunks.append(part)
                start += chunk_size
            continue

        if current_len + len(unit) > chunk_size and current:
            block = ''.join(current).strip()
            if block:
                chunks.append(block)
            current = [unit]
            current_len = len(unit)
        else:
            current.append(unit)
            current_len += len(unit)

    if current:
        block = ''.join(current).strip()
        if block:
            chunks.append(block)

    return chunks


def _merge_understanding_parts(parts, requirement, doc_type='requirement'):
    mode = normalize_doc_type(doc_type, requirement)
    part_list = [p for p in (parts or []) if isinstance(p, dict)]

    module = ''
    features_raw, flow_raw, acceptance_raw, focus_raw = [], [], [], []

    for item in part_list:
        if not module:
            module = str(item.get('module') or '').strip()
        features_raw.extend(_split_to_items(item.get('features')))
        flow_raw.extend(_split_to_items(item.get('flow')))
        acceptance_raw.extend(_split_to_items(item.get('acceptance')))
        focus_raw.extend(_split_to_items(item.get('focus')))

    req_text = str(requirement or '').strip()
    if not module:
        module = (req_text.splitlines()[0].strip() if req_text else 'GeneralModule')[:30] or 'GeneralModule'

    merged = {
        'module': module,
        'features': _unique_items(features_raw, limit=40),
        'flow': _unique_items(flow_raw, limit=24),
        'acceptance': _unique_items(acceptance_raw, limit=24),
        'focus': _unique_items(focus_raw, limit=24),
        'doc_type': mode
    }

    return merged


def stage_understand_requirement_chunked(requirement, doc_type='requirement', chunk_size=7000, max_chunks=12):
    source = str(requirement or '').strip()
    mode = normalize_doc_type(doc_type, source)

    if not source:
        return {}, {'chunked': False, 'used_chunks': 0, 'total_chunks': 0, 'omitted_chunks': 0}

    all_chunks = _split_requirement_chunks(source, chunk_size=chunk_size)
    if not all_chunks:
        one = stage_understand_requirement(source, doc_type=mode)
        return one, {'chunked': False, 'used_chunks': 1, 'total_chunks': 1, 'omitted_chunks': 0}

    total = len(all_chunks)
    used_chunks = all_chunks[:max_chunks]
    omitted = max(0, total - len(used_chunks))

    if len(used_chunks) == 1:
        one = stage_understand_requirement(used_chunks[0], doc_type=mode)
        return one, {'chunked': False, 'used_chunks': 1, 'total_chunks': total, 'omitted_chunks': omitted}

    parts = []
    for chunk in used_chunks:
        part = stage_understand_requirement(chunk, doc_type=mode)
        if isinstance(part, dict):
            parts.append(part)

    merged = _merge_understanding_parts(parts, source, doc_type=mode)
    return merged, {
        'chunked': True,
        'used_chunks': len(used_chunks),
        'total_chunks': total,
        'omitted_chunks': omitted
    }


def normalize_understanding_payload(understanding, requirement, doc_type='requirement'):
    payload = understanding if isinstance(understanding, dict) else {}
    req_text = str(requirement or "").strip()
    mode = normalize_doc_type(payload.get("doc_type") or doc_type, req_text)

    module = str(payload.get("module") or "").strip()
    if not module:
        module = (req_text.splitlines()[0].strip() if req_text else "GeneralModule")[:30] or "GeneralModule"

    features = _unique_items(_split_to_items(payload.get("features")), limit=20)
    if not features and req_text:
        guessed = []
        for line in req_text.splitlines()[:20]:
            line = line.strip(" -	")
            if len(line) >= 4:
                guessed.append(line[:24])
        features = _unique_items(guessed, limit=8)
    if not features:
        features = [module]

    flow = _unique_items(_split_to_items(payload.get("flow")), limit=12)
    if not flow:
        flow = [
            "Enter {} flow".format(module),
            "Execute key operation and submit",
            "Verify response and persistence"
        ]

    acceptance = _unique_items(_split_to_items(payload.get("acceptance")), limit=12)
    if not acceptance:
        acceptance = ["Main flow success", "Clear error message on invalid inputs", "Critical data state is correct"]

    focus = _unique_items(_split_to_items(payload.get("focus")), limit=12)
    if not focus:
        focus = ["Main flow stability", "Boundary and error paths", "API response consistency"]

    source_text = " ".join([module, " ".join(features), req_text, " ".join(focus)])
    risk_rules = [
        ("security", ["permission", "auth", "token", "login", "security", "鉴权", "越权"]),
        ("boundary", ["boundary", "max", "min", "length", "empty", "invalid", "边界", "长度"]),
        ("exception", ["error", "exception", "fail", "timeout", "retry", "rollback", "异常", "错误码"]),
        ("performance", ["performance", "concurrency", "throughput", "latency", "并发", "耗时"]),
        ("compatibility", ["compat", "browser", "platform", "version", "兼容"]),
        ("api", ["api", "http", "schema", "payload", "field", "接口", "报文", "字段", "状态码"])
    ]
    risk_tags = []
    lower = source_text.lower()
    for tag, keywords in risk_rules:
        if any(kw.lower() in lower for kw in keywords):
            risk_tags.append(tag)

    if mode == 'api':
        for t in ("api", "boundary", "exception", "security"):
            if t not in risk_tags:
                risk_tags.append(t)
    elif mode == 'mixed':
        for t in ("api", "boundary", "exception"):
            if t not in risk_tags:
                risk_tags.append(t)

    if not risk_tags:
        risk_tags = ["exception", "boundary", "api"]

    return {
        "module": module,
        "features": features,
        "flow": flow,
        "acceptance": acceptance,
        "focus": focus,
        "risk_tags": risk_tags,
        "doc_type": mode
    }

def stage_generate_meta(understanding):
    """阶段3：生成版本/需求/计划"""
    sys_prompt = """你是软件测试平台管理员，基于需求理解结果生成以下三条记录，只输出JSON：
{"version":{"name":"版本标题（体现需求概要，不要使用纯日期或V+日期）","date":"预计上线日期(YYYY-MM-DD)","desc":"版本说明"},
"requirement":{"name":"需求名称","type":"需求类型","desc":"需求描述","priority":"高/中/低"},
"plan":{"name":"测试计划名称","total":"总用例数","date":"计划日期","desc":"测试计划说明"}}
要求：版本标题应是可读的需求摘要，计划名称应能体现业务模块与测试范围。"""
    understanding_json = json.dumps(understanding, ensure_ascii=False)
    result = call_deepseek(sys_prompt, understanding_json, max_tokens=1500, temperature=0.3)
    return extract_json(result) or {}


def stage_generate_cases(understanding, wiki_snippets, plan_total=20, doc_type='requirement'):
    """按文档类型分流生成测试用例"""
    mode = normalize_doc_type(doc_type, json.dumps(understanding or {}, ensure_ascii=False))
    if mode in ('api', 'mixed'):
        return stage_generate_cases_fallback(understanding, wiki_snippets, plan_total, doc_type=mode)

    try:
        from services.deepseek_service import Promptcontent
    except Exception as e:
        logger.warning("导入Promptcontent失败，使用内置提示词: %s", e)
        return stage_generate_cases_fallback(understanding, wiki_snippets, plan_total, doc_type=mode)

    requirement_text = json.dumps(understanding, ensure_ascii=False)
    wiki_text = "\\n".join([
        "[{}]命中:{}\\n{}".format(d['title'], ','.join(d['hit']), d['snippet'][:500])
        for d in wiki_snippets
    ])

    prompt_builder = Promptcontent(custom_prompt=requirement_text)
    if wiki_text:
        prompt_builder.promt += "\\n\\n## 知识库参考资料\\n{}".format(wiki_text[:2000])

    result = call_deepseek(
        "你是一个专业的软件测试助手，擅长生成结构良好、覆盖全面的测试用例。",
        prompt_builder.promt,
        max_tokens=6000,
        temperature=0.5
    )
    if not result:
        return []

    cases = []
    for line in result.splitlines():
        line = line.strip()
        if line.startswith('|') and line.endswith('|'):
            cells = [c.strip() for c in line.split('|')[1:-1]]
            if len(cells) >= 4 and not all(re.fullmatch(r':?-+:?', c) for c in cells):
                if cells[0].isdigit():
                    cases.append({
                        'title': cells[1] if len(cells) > 1 else '',
                        'steps': cells[2] if len(cells) > 2 else '',
                        'expected': cells[3] if len(cells) > 3 else '',
                        'type': '功能'
                    })
    return cases


def stage_generate_cases_fallback(understanding, wiki_snippets, plan_total=20, doc_type='requirement'):
    """内置提示词兜底（按文档类型分流）"""
    wiki_text = "\\n".join(["[{}]命中关键词:{}".format(d['title'], ','.join(d['hit'])) for d in wiki_snippets])
    mode = normalize_doc_type(doc_type, json.dumps(understanding or {}, ensure_ascii=False))

    if mode == 'api':
        sys_prompt = """你是资深接口测试工程师。根据接口文档理解与知识库信息，生成接口测试用例JSON数组。
输出要求：仅输出JSON数组；每项字段为 {\"title\":\"\",\"steps\":\"\",\"expected\":\"\",\"type\":\"接口\"}。
覆盖要求：正常流程、必填缺失、字段类型错误、字段边界值、枚举非法值、鉴权失败、重复提交幂等、超时重试、错误码校验。
数量要求：约""" + str(plan_total) + """条，且接口类(type=接口)占比不少于70%。"""
    elif mode == 'mixed':
        sys_prompt = """你是资深测试工程师。输入包含需求与接口内容，请生成测试用例JSON数组。
输出要求：仅输出JSON数组；每项字段 {\"title\":\"\",\"steps\":\"\",\"expected\":\"\",\"type\":\"功能/接口/回归\"}。
覆盖要求：业务主流程与关键分支 + 接口字段与错误码校验并重，接口类占比建议40%~60%。
数量要求：约""" + str(plan_total) + """条。"""
    else:
        sys_prompt = """你是资深测试工程师，根据需求理解和知识库资料，生成测试用例。只输出JSON数组，每条：{\"title\":\"用例标题\",\"steps\":\"测试步骤（用分号分隔）\",\"expected\":\"预期结果\",\"type\":\"功能/接口/回归\"}。生成""" + str(plan_total) + """条左右。"""

    user_prompt = "【文档类型】{}\\n\\n【需求理解】\\n{}\\n\\n【知识库参考】\\n{}\\n\\n".format(
        mode,
        json.dumps(understanding, ensure_ascii=False),
        wiki_text[:3000]
    )
    result = call_deepseek(sys_prompt, user_prompt, max_tokens=6000, temperature=0.45)
    cases = extract_json(result)
    if isinstance(cases, dict) and 'cases' in cases:
        cases = cases['cases']
    return cases if isinstance(cases, list) else []


def cases_to_markdown(cases):
    """将案例列表转为 markdown 表格，供 parse_table_to_excel 使用"""
    lines = ['| 序号 | 案例标题 | 操作步骤 | 预期结果 |', '| --- | --- | --- | --- |']
    for i, c in enumerate(cases, 1):
        if isinstance(c, dict):
            lines.append("| {} | {} | {} | {} |".format(
                i, c.get('title', ''), c.get('steps', ''), c.get('expected', '')))
    return '\n'.join(lines)


def estimate_version_and_schedule(understanding, meta, cases, plan_total=20):
    """版本排期估算：
    - 输出“版本标题(需求概要)”与“预计上线日期”
    - 不再使用 V+日期 作为版本名称
    返回 (version_name, version_desc, schedule_date)
    """
    today = datetime.now().strftime('%Y-%m-%d')

    req = meta.get('requirement') or {}

    # 当前测试中(状态3)的需求数量
    testing_count = 0
    try:
        with open(REQUIREMENTS_FILE, 'r', encoding='utf-8') as f:
            req_data = json.load(f)
        if isinstance(req_data, list):
            testing_count = len([r for r in req_data if r.get('status') == 3])
    except Exception as e:
        logger.warning("读取需求文件失败: %s", e)

    # 工作量估算
    case_count = len(cases) if cases else plan_total
    workload_days = max(1, (case_count + 4) // 5)
    load_factor = 1.0 + 0.3 * testing_count
    estimated_days = max(1, int(workload_days * load_factor))

    from datetime import timedelta
    completion = datetime.now() + timedelta(days=estimated_days)
    schedule_date = completion.strftime('%Y-%m-%d')

    req_name = str(req.get('name') or req.get('title') or '').strip()
    module_name = str((understanding or {}).get('module') or '').strip()
    version_name = req_name or module_name or '测试版本'
    version_name = re.sub(r'\s+', ' ', version_name).strip()[:40] or '测试版本'

    # 若外部显式指定了非日期型版本名，则保留
    specified_version = str(req.get('version') or '').strip()
    if specified_version and not re.fullmatch(r'V\d{8}', specified_version):
        version_name = specified_version

    version_desc = '排期估算：案例{}条，当前测试中需求{}个，预计{}天完成（{}）'.format(
        case_count, testing_count, estimated_days, schedule_date)
    return version_name, version_desc, schedule_date
def _sanitize_generated_script_text(text):
    script_text = str(text or '').replace('\ufeff', '').strip()
    if script_text.startswith("```"):
        lines = script_text.splitlines()
        if len(lines) >= 2 and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        script_text = "\n".join(lines).strip() or str(text or '').strip()
    script_text = re.sub(r'^```[a-zA-Z0-9_-]*\s*', '', script_text)
    script_text = re.sub(r'\s*```$', '', script_text)
    script_text = "\n".join([line for line in script_text.splitlines() if line.strip() != '```']).strip()
    if script_text:
        script_text += "\n"
    return script_text


def _is_executable_agent_script(script_text):
    text = str(script_text or '')
    lowered = text.lower()
    has_requests = ('requests.' in lowered) or ('import requests' in lowered)
    has_run_entry = bool(re.search(r'def\s+run_[\w]+_test\s*\(', text))
    has_assert = ('assert ' in lowered) or ('self.assert' in lowered)
    looks_template = ('test_generated_cases' in lowered) and ('requests.' not in lowered)
    return has_requests and has_run_entry and has_assert and (not looks_template)


def build_script_fallback(module, cases):
    """本地兜底脚本：生成可执行骨架（需补齐接口地址），避免“空断言秒过”"""
    safe_module = re.sub(r'[^\w]', '_', str(module or 'agent'))[:30] or 'agent'
    preview_cases = cases[:8] if isinstance(cases, list) else []

    case_specs = []
    for idx, item in enumerate(preview_cases, 1):
        if not isinstance(item, dict):
            continue
        case_specs.append({
            'id': idx,
            'title': str(item.get('title') or '').strip() or '案例{}'.format(idx),
            'method': 'POST',
            'endpoint': '',
            'payload': {
                'steps': str(item.get('steps') or ''),
                'expected': str(item.get('expected') or '')
            },
            'expected_status': 200
        })

    case_doc = json.dumps(case_specs, ensure_ascii=False, indent=2)

    return f"""# -*- coding: utf-8 -*-
import os
import unittest
import requests
import time
from datetime import datetime

# AGENT_TEMPLATE_SCRIPT: 需补齐 CASE_SPECS 中 endpoint 后再执行
BASE_URL = os.environ.get("SUPER_TEST_AGENT_BASE_URL", "{Config.AGENT_BASE_URL}")

CASE_SPECS = {case_doc}


class TestAgent_{safe_module}(unittest.TestCase):
    def setUp(self):
        self.session = requests.Session()
        self.session.headers.update({{"Content-Type": "application/json"}})

    def tearDown(self):
        self.session.close()

    def test_case_specs_ready(self):
        for spec in CASE_SPECS:
            self.assertTrue(str(spec.get('endpoint') or '').strip(), f"未配置接口地址: {{spec.get('title')}}")

    def test_execute_cases(self):
        for spec in CASE_SPECS:
            endpoint = str(spec.get('endpoint') or '').strip()
            method = str(spec.get('method') or 'POST').upper()
            payload = spec.get('payload') or {{}}
            expected_status = int(spec.get('expected_status') or 200)
            url = endpoint if endpoint.startswith('http') else (BASE_URL.rstrip('/') + '/' + endpoint.lstrip('/'))

            if method == 'GET':
                resp = self.session.get(url, params=payload, timeout=15)
            else:
                resp = self.session.request(method, url, json=payload, timeout=15)

            self.assertEqual(resp.status_code, expected_status, f"{{spec.get('title')}} 状态码异常: {{resp.status_code}}")


def run_{safe_module}_test():
    start = time.time()
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestAgent_{safe_module})
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    elapsed = time.time() - start
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    if result.wasSuccessful():
        return {{
            "title": "agent_{safe_module}",
            "duanyan": "回归脚本执行通过",
            "success": "true",
            "oktime": f"{{elapsed:.2f}}",
            "datetime": now,
            "message": "通过"
        }}

    failed = len(result.failures) + len(result.errors)
    return {{
        "title": "agent_{safe_module}",
        "duanyan": f"回归脚本执行失败，失败数: {{failed}}",
        "success": "false",
        "oktime": f"{{elapsed:.2f}}",
        "datetime": now,
        "message": "不通过"
    }}


if __name__ == '__main__':
    print(run_{safe_module}_test())
"""


def stage_generate_script(understanding, cases):
    """阶段6：生成Python回归脚本（必须可执行，避免模板空跑）"""
    script_example = ""
    if os.path.exists(TEST_CASE_DIR):
        for f in os.listdir(TEST_CASE_DIR):
            if f.endswith('_test.py'):
                with open(os.path.join(TEST_CASE_DIR, f), 'r', encoding='utf-8') as fh:
                    script_example = fh.read()[:3000]
                    break

    module = understanding.get('module', '未知模块')
    safe_module = re.sub(r'[^\w]', '_', str(module or 'agent'))[:30] or 'agent'
    case_text = json.dumps(cases[:10] if isinstance(cases, list) else [], ensure_ascii=False)

    sys_prompt = f"""你是Python自动化测试开发工程师。根据测试用例生成“可直接执行”的接口回归脚本，只输出Python代码。
强制要求：
1) 必须包含函数 def run_{safe_module}_test(): 并返回dict: title/duanyan/success/oktime/datetime/message
2) 必须使用 requests 发起真实HTTP请求，并做状态码或响应字段断言
3) 不要只做“列表/标题存在”这类空断言
4) 使用 unittest 风格，可包含 TestCase
5) 输出不要包含 markdown 代码围栏```"""

    user_prompt = f"""【模块】{module}
【测试用例】{case_text[:2600]}
【现有脚本参考】
{script_example}"""

    case_count = len(cases) if isinstance(cases, list) else 0
    ai_timeout_sec = 20
    if case_count >= 120:
        logger.warning("回归脚本阶段案例数量过多(%s)，直接使用本地兜底骨架", case_count)
        return build_script_fallback(module, cases)

    result = None
    try:
        result = call_deepseek(sys_prompt, user_prompt, max_tokens=2600, temperature=0.2, timeout_sec=ai_timeout_sec)
    except Exception as exc:
        logger.warning("回归脚本AI调用异常，转本地兜底骨架: %s", exc)
        result = None

    if result and isinstance(result, str) and result.strip():
        script_text = _sanitize_generated_script_text(result)
        if _is_executable_agent_script(script_text):
            return script_text
        logger.warning("AI脚本不满足可执行要求，转本地兜底骨架")

    logger.warning("回归脚本AI生成失败或超时(>%ss)，使用本地兜底骨架", ai_timeout_sec)
    return build_script_fallback(module, cases)


def _split_case_text_for_execution(text):
    raw = str(text or '').replace('\r\n', '\n').replace('\r', '\n').strip()
    if not raw:
        return ['无']

    marker_re = re.compile(r'^\s*(?:\d+[\.、\)]|[（(]?\d+[）)]|第?\d+步[:：]?|第?[一二三四五六七八九十]+步[:：]?|[-*•])\s*')
    cleaned = []

    # 优先按分号分步；没有分号时，按“行首步骤标记”切分，避免换行导致误切。
    if ';' in raw or '；' in raw:
        parts = re.split(r'[;；]+', raw)
        for part in parts:
            line = marker_re.sub('', str(part or '').strip())
            if line:
                cleaned.append(line)
    else:
        lines = [str(x).strip() for x in raw.split('\n') if str(x).strip()]
        current = ''
        for line in lines:
            if marker_re.match(line):
                if current:
                    cleaned.append(current.strip())
                current = marker_re.sub('', line).strip()
            else:
                if current:
                    current = (current + ' ' + line).strip()
                else:
                    current = line
        if current:
            cleaned.append(current.strip())

    return cleaned or ['无']
def _build_execution_project_from_cases(project_name, cases, repo_case_path=''):
    """将测试Agent生成的案例同步为案例执行项目。"""
    try:
        from services import xmind as xmind_service
    except Exception as exc:
        return False, '加载案例执行服务失败: {}'.format(exc), ''

    try:
        projects = xmind_service.load_projects()
        if not isinstance(projects, list):
            projects = []

        now_iso = datetime.now().isoformat()
        name = str(project_name or '测试案例').strip() or '测试案例'
        source_cases = cases if isinstance(cases, list) else []

        module_node_id = 'MOD_AGENT_{}'.format(uuid.uuid4().hex[:12])
        module_node = {
            'id': module_node_id,
            'type': 'module',
            'name': '测试场景',
            'full_path': '{} > 测试场景'.format(name),
            'description': '',
            'children': [],
            'expanded': True,
            'depth': 1
        }

        for idx, case in enumerate(source_cases, 1):
            if not isinstance(case, dict):
                continue
            title = str(case.get('title') or '').strip() or '测试案例{}'.format(idx)
            preconditions = _split_case_text_for_execution(case.get('precondition'))
            steps = _split_case_text_for_execution(case.get('steps'))
            expected_results = _split_case_text_for_execution(case.get('expected'))

            module_node['children'].append({
                'id': 'TC_AGENT_{}'.format(uuid.uuid4().hex[:16]),
                'type': 'test_case',
                'title': title,
                'full_path': '{} > 测试场景 > {}'.format(name, title),
                'description': '',
                'preconditions': preconditions,
                'steps': steps,
                'expected_results': expected_results,
                'priority': '中',
                'creator': '测试Agent',
                'status': 'pending',
                'execution_notes': '',
                'last_executed': None,
                'attachments': [],
                'expanded': True,
                'depth': 2
            })

        project_data = {
            'name': name,
            'description': '测试Agent自动生成',
            'modules': [module_node],
            'created_at': now_iso,
            'updated_at': now_iso,
            'filename': '{}.xmind'.format(name),
            'original_filename': '{}.xmind'.format(name),
            'source': 'agent',
            'repo_case_path': str(repo_case_path or '')
        }

        existing = None
        for project in projects:
            if not isinstance(project, dict):
                continue
            if repo_case_path and str(project.get('repo_case_path') or '').strip() == str(repo_case_path).strip():
                existing = project
                break
        if existing is None:
            for project in projects:
                if not isinstance(project, dict):
                    continue
                if str(project.get('source') or '') == 'agent' and str(project.get('name') or '').strip() == name:
                    existing = project
                    break

        if existing is not None:
            project_id = str(existing.get('id') or '').strip() or xmind_service.generate_project_id()
            project_data['id'] = project_id
            if not xmind_service.save_project(project_id, project_data):
                return False, '保存案例执行项目失败', ''

            existing['id'] = project_id
            existing['name'] = name
            existing['description'] = project_data.get('description', '')
            existing['updated_at'] = now_iso
            existing['filename'] = project_data['filename']
            existing['original_filename'] = project_data['original_filename']
            existing['source'] = 'agent'
            existing['repo_case_path'] = str(repo_case_path or '')
        else:
            project_id = xmind_service.generate_project_id()
            project_data['id'] = project_id
            if not xmind_service.save_project(project_id, project_data):
                return False, '保存案例执行项目失败', ''

            projects.append({
                'id': project_id,
                'name': name,
                'description': project_data.get('description', ''),
                'created_at': now_iso,
                'updated_at': now_iso,
                'original_filename': project_data['original_filename'],
                'filename': project_data['filename'],
                'source': 'agent',
                'repo_case_path': str(repo_case_path or '')
            })

        if not xmind_service.save_projects(projects):
            return False, '保存案例执行项目列表失败', ''

        return True, '', project_id
    except Exception as exc:
        return False, str(exc), ''


def stage_write(result, source='agent'):
    """写入确认后的数据到各文件（字段结构与页面一致，带source标注）"""
    written = {'version': False, 'requirement': False, 'plan': False, 'cases': 0, 'script': False, 'errors': []}
    today = datetime.now().strftime('%Y-%m-%d')
    module_name = result.get('module', 'agent')
    safe_module = re.sub(r'[\/:*?"<>|]+', '_', str(module_name or 'agent')).strip('_') or 'agent'
    write_stamp = datetime.now().strftime('%Y%m%d%H%M%S')
    case_link_name = '{}_测试案例_{}'.format(safe_module, write_stamp)

    def _err(msg):
        written['errors'].append(msg)
        logger.error(msg)

    # ===== 版本 =====
    version = result.get('version')
    if version:
        try:
            with open(VERSIONS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            if not isinstance(data, list):
                data = []
            # id 用整数（现有记录为 int，路由 <int:id> 要求）
            max_id = max([d.get('id', 0) for d in data if isinstance(d.get('id'), int)] or [0])
            plan_obj = result.get('plan') if isinstance(result.get('plan'), dict) else {}
            version_title = str(version.get('name') or version.get('title') or '').strip()
            if re.fullmatch(r'V?\d{8}', version_title, flags=re.IGNORECASE) or re.fullmatch(r'\d{4}-\d{2}-\d{2}', version_title):
                req_obj = result.get('requirement') if isinstance(result.get('requirement'), dict) else {}
                req_fallback = str(req_obj.get('name') or req_obj.get('title') or result.get('module') or '').strip()
                if req_fallback:
                    version_title = req_fallback
            version_desc_text = str(version.get('desc') or version.get('content') or '').strip()
            desc_date_match = re.search(r'(\d{4}-\d{2}-\d{2})', version_desc_text)
            desc_date = desc_date_match.group(1) if desc_date_match else ''
            version_date_raw = version.get('date') or version.get('release_date') or desc_date or plan_obj.get('date') or today
            version_date = str(version_date_raw or '').strip()
            if re.fullmatch(r'\d{8}', version_date):
                version_date = '{}-{}-{}'.format(version_date[:4], version_date[4:6], version_date[6:8]);
            if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', version_date):
                version_date = today
            data.append({
                'id': max_id + 1,
                'title': version_title,
                'date': version_date,
                'content': version.get('desc') or version.get('content') or '',
                'checklist': '',
                'checklistadd': '',
                'attachments': [],
                'source': source,
                'created': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            with open(VERSIONS_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            written['version'] = True
        except Exception as e:
            _err("写入版本失败: %s" % e)

    # ===== 需求 =====
    requirement = result.get('requirement')
    if requirement:
        try:
            with open(REQUIREMENTS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            if not isinstance(data, list):
                data = []
            max_id = max([d.get('id', 0) for d in data if isinstance(d.get('id'), int)] or [0])
            # priority: 页面用 0/1/2（高/中/低）
            pri_map = {'高': 0, '中': 1, '低': 2, 'high': 0, 'medium': 1, 'low': 2}
            pri = requirement.get('priority', '中')
            pri_num = pri_map.get(str(pri).lower() if isinstance(pri, str) else pri, 1)
            requirement_attachment = _materialize_requirement_attachment(result.get('imported_file_meta'))
            attachments = [requirement_attachment] if requirement_attachment else []

            data.append({
                'id': max_id + 1,
                'title': requirement.get('name') or requirement.get('title') or '',
                'content': requirement.get('desc') or requirement.get('content') or '',
                'priority': pri_num,
                'status': 0,
                'attachments': attachments,
                'source': source,
                'created': today
            })
            if requirement_attachment:
                written['requirement_attachment'] = requirement_attachment.get('name')
            with open(REQUIREMENTS_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            written['requirement'] = True
        except Exception as e:
            _err("写入需求失败: %s" % e)

    # ===== 计划 =====
    plan = result.get('plan')
    if plan:
        try:
            with open(PLAN_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            if isinstance(data, dict) and 'list' in data:
                data = data['list']
            if not isinstance(data, list):
                data = []
            # 关联版本 / 需求 / 用例
            requirement_obj = result.get('requirement') if isinstance(result.get('requirement'), dict) else {}
            req_name = str(requirement_obj.get('name') or requirement_obj.get('title') or '').strip()
            if not req_name:
                req_name = str(result.get('module') or '测试需求').strip() or '测试需求'
            version_obj = result.get('version') if isinstance(result.get('version'), dict) else {}
            ver_name = str(version_obj.get('name') or version_obj.get('title') or '').strip()
            if (
                (not ver_name)
                or re.fullmatch(r'V?\d{8}', ver_name, flags=re.IGNORECASE)
                or re.fullmatch(r'\d{4}-\d{2}-\d{2}', ver_name)
            ):
                ver_name = req_name
            plan_name = str(plan.get('name') or plan.get('title') or '').strip() or '{}测试计划'.format(req_name)

            case_str = ''
            if result.get('cases'):
                # 计划中关联“案例文件名（不含后缀）”，与测试计划-用例下拉保持一致
                case_str = case_link_name
            if not case_str:
                case_titles = []
                for c in (result.get('cases') or []):
                    if isinstance(c, dict) and c.get('title'):
                        case_titles.append(c['title'])
                case_str = '、'.join(case_titles[:5])
            data.append({
                'id': 'plan_agent_{}'.format(int(datetime.now().timestamp() * 1000)),
                'planName': plan_name,
                'version': ver_name,
                'demand': req_name,
                'case': case_str,
                'user': '郑扬瑞',
                'creator': '测试Agent',
                'createTime': today,
                'source': source,
                'created': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            with open(PLAN_FILE, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            written['plan'] = True
        except Exception as e:
            _err("写入计划失败: %s" % e)

    # ===== 案例（生成 xlsx 到 naotu-file/在线案例/{日期}/，案例仓库只展示"在线案例"分类）=====
    cases = result.get('cases', [])
    if cases:
        try:
            cat_dir = os.path.join(NAOTU_DIR, '在线案例')
            date_dir = os.path.join(cat_dir, today)
            os.makedirs(date_dir, exist_ok=True)

            xlsx_name = '{}.xlsx'.format(case_link_name)
            xlsx_path = os.path.join(date_dir, xlsx_name)
            rel_case_file = '在线案例/{}/{}'.format(today, xlsx_name)

            saved_ok = False
            try:
                from services.deepseek_service import parse_table_to_excel
                md = cases_to_markdown(cases)
                parse_table_to_excel(md, filepath=xlsx_path)
                if not os.path.exists(xlsx_path):
                    raise Exception('xlsx未生成')
                saved_ok = True
            except Exception as e:
                logger.error('parse_table_to_excel生成xlsx失败，退回内置openpyxl: %s', e)
                try:
                    from openpyxl import Workbook
                    wb = Workbook()
                    ws = wb.active
                    ws.title = '测试案例'
                    ws.append(['序号', '用例标题', '操作步骤', '预期结果', '用例类型'])
                    for i, c in enumerate(cases, 1):
                        if isinstance(c, dict):
                            ws.append([i, c.get('title', ''), c.get('steps', ''), c.get('expected', ''), c.get('type', '功能')])
                    wb.save(xlsx_path)
                    saved_ok = True
                except Exception as e2:
                    logger.error('openpyxl生成xlsx失败，退回txt: %s', e2)
                    txt_name = '{}.txt'.format(case_link_name)
                    txt_path = os.path.join(date_dir, txt_name)
                    with open(txt_path, 'w', encoding='utf-8') as f:
                        json.dump(cases, f, ensure_ascii=False, indent=2)
                    rel_case_file = '在线案例/{}/{}'.format(today, txt_name)
                    saved_ok = True

            if saved_ok:
                written['cases'] = len(cases)
                written['cases_file'] = rel_case_file
                written['case_link_name'] = case_link_name

                sync_ok, sync_err, sync_project_id = _build_execution_project_from_cases(
                    case_link_name,
                    cases,
                    rel_case_file
                )
                if sync_ok:
                    written['execution_project_id'] = sync_project_id
                else:
                    _err('同步案例执行项目失败: {}'.format(sync_err or '未知错误'))
            else:
                _err('写入案例失败: 未生成任何文件')
        except Exception as e:
            _err('写入案例失败: %s' % e)

    # ===== 脚本 =====
    script = result.get('script')
    if script:
        try:
            if not os.path.exists(TEST_CASE_DIR):
                os.makedirs(TEST_CASE_DIR)
            module = result.get('module', 'agent')
            test_type = re.sub(r'[^\w]', '_', module)[:30]
            script_file = os.path.join(TEST_CASE_DIR, 'agent_{}_test.py'.format(test_type))

            script_text = str(script or '').replace('\ufeff', '').strip()
            script_text = re.sub(r'^```[a-zA-Z0-9_-]*\s*', '', script_text)
            script_text = re.sub(r'\s*```$', '', script_text)
            script_text = '\n'.join([line for line in script_text.splitlines() if line.strip() != '```']).strip() + '\n'

            with open(script_file, 'w', encoding='utf-8') as f:
                f.write(script_text)
            written['script'] = True
        except Exception as e:
            _err("写入脚本失败: %s" % e)

    return written


def safe_int(value, default=20, minimum=6, maximum=80):
    try:
        num = int(value)
    except Exception:
        num = default
    return max(minimum, min(maximum, num))


def normalize_case_style(value):
    text = str(value or 'balanced').strip().lower()
    if text not in ('balanced', 'strict', 'smoke'):
        return 'balanced'
    return text


def infer_case_type(title, steps):
    source = '{} {}'.format(title or '', steps or '')
    if any(k in source for k in ['接口', 'API', '/']):
        return '接口'
    if any(k in source for k in ['回归', '重跑', '复测']):
        return '回归'
    if any(k in source for k in ['权限', '鉴权', '安全', '越权']):
        return '安全'
    return '功能'


def infer_design_method(title, steps='', expected=''):
    text = '{} {} {}'.format(title or '', steps or '', expected or '').lower()
    if any(k in text for k in ['边界', '最大', '最小', 'max', 'min', '长度', '超长', '空值']):
        return '边界值'
    if any(k in text for k in ['枚举', '类型', '格式', '非法', '合法', '字段校验', '必填']):
        return '等价类'
    if any(k in text for k in ['状态', '迁移', '幂等', '重复提交', '重试']):
        return '状态迁移'
    if any(k in text for k in ['权限', '鉴权', '越权', 'auth', 'token', '安全']):
        return '安全测试'
    if any(k in text for k in ['异常', '错误', '失败', 'timeout', 'error', '回滚', '降级']):
        return '异常流'
    if any(k in text for k in ['组合', '条件组合', '决策', '开关', '策略']):
        return '判定表'
    if any(k in text for k in ['接口', 'api', 'http', '报文', '响应字段', '状态码']):
        return '接口契约'
    return '场景法'


def estimate_target_case_count(understanding, doc_type='requirement', requested=None, plan_suggest=None):
    if requested not in (None, ''):
        return safe_int(requested, default=16, minimum=4, maximum=60), 'manual'

    features = [str(x).strip() for x in (understanding or {}).get('features', []) if str(x).strip()]
    flow = [str(x).strip() for x in (understanding or {}).get('flow', []) if str(x).strip()]
    acceptance = [str(x).strip() for x in (understanding or {}).get('acceptance', []) if str(x).strip()]
    risk_tags = [str(x).strip() for x in (understanding or {}).get('risk_tags', []) if str(x).strip()]

    complexity = len(features) * 1.4 + len(flow) * 1.1 + len(acceptance) * 0.8 + len(risk_tags) * 1.0
    mode = normalize_doc_type(doc_type, json.dumps(understanding or {}, ensure_ascii=False))
    if mode == 'api':
        complexity += 3
    elif mode == 'mixed':
        complexity += 2

    if complexity <= 4:
        auto_target = 8
    elif complexity <= 8:
        auto_target = 12
    elif complexity <= 14:
        auto_target = 16
    elif complexity <= 22:
        auto_target = 22
    elif complexity <= 32:
        auto_target = 30
    else:
        auto_target = 36

    plan_hint = None
    try:
        if plan_suggest not in (None, ''):
            plan_hint = int(plan_suggest)
    except Exception:
        plan_hint = None

    if plan_hint is not None:
        plan_hint = max(6, min(60, plan_hint))
        auto_target = min(40, max(auto_target, min(plan_hint, auto_target + 6)))

    return safe_int(auto_target, default=16, minimum=6, maximum=40), 'auto'


def _case_risk_hit_count(item, risk_tags):
    risk_keywords = {
        'security': ['permission', 'auth', 'token', 'security', '权限', '鉴权', '越权'],
        'boundary': ['boundary', 'max', 'min', 'empty', 'invalid', '边界', '最大', '最小', '长度'],
        'exception': ['error', 'exception', 'fail', 'timeout', 'rollback', '异常', '失败', '错误'],
        'performance': ['performance', 'load', 'latency', '并发', '耗时', '压测'],
        'compatibility': ['compat', 'browser', 'platform', '兼容', '版本'],
        'api': ['api', 'http', 'schema', 'payload', 'field', '接口', '报文', '字段']
    }
    txt = '{} {} {}'.format(item.get('title') or '', item.get('steps') or '', item.get('expected') or '').lower()
    hit = 0
    for tag in (risk_tags or []):
        keys = risk_keywords.get(tag, [str(tag or '').lower()])
        if any(str(k).lower() in txt for k in keys):
            hit += 1
    return hit


def _case_feature_hit_count(item, features):
    txt = '{} {} {}'.format(item.get('title') or '', item.get('steps') or '', item.get('expected') or '').lower()
    hit = 0
    for feature in (features or []):
        token = str(feature or '').strip().lower()
        if token and token in txt:
            hit += 1
    return hit


def _case_quality_score(item, features, risk_tags, doc_type='requirement'):
    title = str(item.get('title') or '').strip()
    steps = str(item.get('steps') or '').strip()
    expected = str(item.get('expected') or '').strip()
    method = str(item.get('design_method') or '').strip()
    case_type = str(item.get('type') or '').strip()

    score = 0
    if len(title) >= 4:
        score += 2
    if len(steps) >= 12:
        score += 3
    if len(expected) >= 8:
        score += 3

    score += _case_feature_hit_count(item, features) * 2
    score += _case_risk_hit_count(item, risk_tags) * 2

    if method in ('边界值', '等价类', '状态迁移', '异常流', '判定表', '接口契约', '安全测试', '场景法'):
        score += 2

    mode = normalize_doc_type(doc_type, json.dumps({'doc_type': doc_type}, ensure_ascii=False))
    if mode in ('api', 'mixed') and case_type == '接口':
        score += 2
    if mode == 'requirement' and case_type == '功能':
        score += 1

    text = '{} {} {}'.format(title, steps, expected)
    if len(text) >= 80:
        score += 1
    return score


def _case_dedupe_key(item):
    title = re.sub(r'\W+', '', str(item.get('title') or '').lower())[:80]
    steps = str(item.get('steps') or '').lower().split(';')[0]
    steps = re.sub(r'\W+', '', steps)[:80]
    expected = re.sub(r'\W+', '', str(item.get('expected') or '').lower())[:40]
    return '{}|{}|{}'.format(title, steps, expected)


def _normalize_case_text_signature(value, max_len=280):
    text = str(value or '').lower().strip()
    if not text:
        return ''
    text = re.sub(r'[^0-9a-z\u4e00-\u9fff]+', '', text)
    return text[:max_len]


def _case_semantic_title_key(item):
    title = normalize_case_title(item.get('title') or '')
    title = re.sub(r'[-_\s]+(场景|case|tc)?\d{1,4}$', '', str(title), flags=re.IGNORECASE).strip()
    return _normalize_case_text_signature(title, max_len=140)


def _case_semantic_signatures(item):
    title_sig = _case_semantic_title_key(item)
    steps_sig = _normalize_case_text_signature(item.get('steps') or '', max_len=360)
    expected_sig = _normalize_case_text_signature(item.get('expected') or '', max_len=220)
    body_sig = '{}|{}'.format(steps_sig, expected_sig).strip('|')
    return {
        'title': title_sig,
        'steps': steps_sig,
        'expected': expected_sig,
        'body': body_sig
    }


def _is_semantic_duplicate_case(left, right, title_ratio=0.95, body_ratio=0.91):
    l_sig = _case_semantic_signatures(left)
    r_sig = _case_semantic_signatures(right)
    l_title = l_sig.get('title')
    r_title = r_sig.get('title')
    if not l_title or not r_title:
        return False

    if l_title == r_title:
        if l_sig.get('body') and r_sig.get('body'):
            if l_sig['body'] in r_sig['body'] or r_sig['body'] in l_sig['body']:
                return True
        if not l_sig.get('body') or not r_sig.get('body'):
            return True

    title_sim = SequenceMatcher(None, l_title, r_title).ratio()
    if title_sim < title_ratio:
        return False

    l_body = l_sig.get('body') or ''
    r_body = r_sig.get('body') or ''
    if not l_body or not r_body:
        return title_sim >= 0.98

    body_sim = SequenceMatcher(None, l_body, r_body).ratio()
    if body_sim >= body_ratio:
        return True

    step_sim = SequenceMatcher(None, l_sig.get('steps') or '', r_sig.get('steps') or '').ratio()
    expected_sim = SequenceMatcher(None, l_sig.get('expected') or '', r_sig.get('expected') or '').ratio()
    return step_sim >= 0.90 and expected_sim >= 0.86


def prune_cases_quality_first(cases, understanding, target_count, doc_type='requirement'):
    target = safe_int(target_count, default=16, minimum=6, maximum=60)
    source = [dict(item) for item in (cases or []) if isinstance(item, dict)]
    if not source:
        return []

    features = [str(x).strip() for x in (understanding or {}).get('features', []) if str(x).strip()]
    risk_tags = [str(x).strip() for x in (understanding or {}).get('risk_tags', []) if str(x).strip()]

    normalized = []
    for item in source:
        title = normalize_case_title(item.get('title') or '')
        steps = str(item.get('steps') or '').strip()
        expected = str(item.get('expected') or '').strip()
        if not title or len(title) < 2:
            continue
        if not steps or not expected:
            continue
        if len(steps) < 6 or len(expected) < 4:
            continue
        if re.fullmatch(r'测试案例\d+(_\d+)?', title) and ('相关步骤' in steps or '符合预期' in expected):
            continue

        case_type = str(item.get('type') or '').strip() or infer_case_type(title, steps)
        design_method = str(item.get('design_method') or '').strip() or infer_design_method(title, steps, expected)
        normalized.append({
            'title': title,
            'steps': steps,
            'expected': expected,
            'type': case_type,
            'design_method': design_method
        })

    if not normalized:
        return []

    title_best = {}
    for item in normalized:
        title_key = normalize_case_title(item.get('title') or '').lower()
        if not title_key:
            continue
        item['title'] = normalize_case_title(item.get('title') or '')
        score = _case_quality_score(item, features, risk_tags, doc_type=doc_type)
        old = title_best.get(title_key)
        if old is None or score > old[0]:
            title_best[title_key] = (score, item)
    normalized = [pair[1] for pair in title_best.values()]

    unique_map = {}
    for item in normalized:
        key = _case_dedupe_key(item)
        score = _case_quality_score(item, features, risk_tags, doc_type=doc_type)
        old = unique_map.get(key)
        if old is None or score > old[0]:
            unique_map[key] = (score, item)

    unique = [pair[1] for pair in unique_map.values()]
    unique = sorted(unique, key=lambda item: _case_quality_score(item, features, risk_tags, doc_type=doc_type), reverse=True)
    semantic_unique = []
    for item in unique:
        if any(_is_semantic_duplicate_case(item, existed) for existed in semantic_unique):
            continue
        semantic_unique.append(item)
    unique = semantic_unique

    if len(unique) <= target:
        return unique

    def _rank(item):
        return _case_quality_score(item, features, risk_tags, doc_type=doc_type)

    picked = []
    picked_keys = set()

    def _picked_conflict(case_item):
        return any(_is_semantic_duplicate_case(case_item, old) for old in picked)

    for feature in features:
        token = feature.lower()
        candidates = [c for c in unique if token and token in ('{} {} {}'.format(c.get('title', ''), c.get('steps', ''), c.get('expected', '')).lower())]
        if not candidates:
            continue
        best = sorted(candidates, key=_rank, reverse=True)[0]
        k = _case_dedupe_key(best)
        if k not in picked_keys and not _picked_conflict(best):
            picked.append(best)
            picked_keys.add(k)
        if len(picked) >= target:
            return picked[:target]

    core_methods = ['场景法', '边界值', '等价类', '异常流']
    for method in core_methods:
        candidates = [c for c in unique if str(c.get('design_method') or '') == method]
        if not candidates:
            continue
        best = sorted(candidates, key=_rank, reverse=True)[0]
        k = _case_dedupe_key(best)
        if k not in picked_keys and not _picked_conflict(best):
            picked.append(best)
            picked_keys.add(k)
        if len(picked) >= target:
            return picked[:target]

    for item in sorted(unique, key=_rank, reverse=True):
        k = _case_dedupe_key(item)
        if k in picked_keys:
            continue
        if _picked_conflict(item):
            continue
        picked.append(item)
        picked_keys.add(k)
        if len(picked) >= target:
            break

    return picked[:target]


def build_placeholder_case(feature, index, mode='balanced'):
    feature_text = str(feature or '').strip() or '核心能力'
    base = {
        'title': '{}'.format(feature_text),
        'steps': '1.准备测试数据;2.执行{}相关操作;3.校验响应与状态'.format(feature_text),
        'expected': '{}流程执行成功，结果与需求一致'.format(feature_text),
        'type': '功能',
        'design_method': '场景法'
    }
    if mode == 'strict':
        base['title'] = '{}-异常分支'.format(feature_text)
        base['steps'] = '1.准备异常输入;2.执行{}相关操作;3.校验错误码与提示'.format(feature_text)
        base['expected'] = '系统拒绝非法输入并返回明确错误信息'
        base['type'] = '回归'
        base['design_method'] = '异常流'
    elif mode == 'smoke':
        base['title'] = '{}-冒烟'.format(feature_text)
        base['steps'] = '1.执行{}主流程;2.检查关键接口返回;3.确认落库结果'.format(feature_text)
        base['expected'] = '主流程可用，关键节点成功'
        base['type'] = '功能'
    return base


def normalize_case_title(title):
    value = str(title or '').strip()
    if not value:
        return ''
    value = re.sub(r'[\s_-]+\d{1,4}$', '', value).strip()
    value = re.sub(r'(（|\()?[序号#]?[\s_-]*\d{1,4}(）|\))?$', '', value).strip()
    value = re.sub(r'[-_\s]+(场景|case|tc)?\d{1,4}$', '', value, flags=re.IGNORECASE).strip()
    value = re.sub(r'[-_\s]+(compatibility|boundary|security|exception|performance|api[-_]?field)$', '', value, flags=re.IGNORECASE).strip()
    value = re.sub(r'[-_\s]+(smoke|regression|scene)$', '', value, flags=re.IGNORECASE).strip()
    value = re.sub(r'[-_\s]+(场景法|场景|异常流|边界值|等价类|状态迁移|判定表|接口契约|安全测试|功能|接口|回归|冒烟|兼容性)$', '', value).strip()
    value = re.sub(r'[\s_-]+$', '', value).strip()
    return value


def normalize_cases_for_agent(cases, understanding, target_count=None, mode='balanced'):
    mode = normalize_case_style(mode)
    source = cases if isinstance(cases, list) else []
    cleaned = []
    seen_title_keys = set()

    def _has_semantic_duplicate(candidate):
        return any(_is_semantic_duplicate_case(candidate, existed) for existed in cleaned)

    for idx, item in enumerate(source, 1):
        if not isinstance(item, dict):
            continue
        title = normalize_case_title(item.get('title') or '')
        if not title:
            title = '测试案例{}'.format(idx)
        key = title.lower()

        steps = str(item.get('steps') or '').strip()
        expected = str(item.get('expected') or '').strip()
        case_type = str(item.get('type') or '').strip()
        design_method = str(item.get('design_method') or '').strip()

        if not steps:
            steps = '1.执行{}相关步骤;2.观察接口返回;3.记录结果'.format(title)
        if not expected:
            expected = '{}执行结果符合预期'.format(title)
        if not case_type:
            case_type = infer_case_type(title, steps)
        if not design_method:
            design_method = infer_design_method(title, steps, expected)

        candidate = {
            'title': title,
            'steps': steps,
            'expected': expected,
            'type': case_type,
            'design_method': design_method
        }

        if key in seen_title_keys and _has_semantic_duplicate(candidate):
            continue
        if _has_semantic_duplicate(candidate):
            continue

        seen_title_keys.add(key)
        cleaned.append(candidate)

    features = [str(x).strip() for x in (understanding or {}).get('features', []) if str(x).strip()]
    if not features:
        module_name = str((understanding or {}).get('module') or '').strip()
        if module_name:
            features = [module_name]
    if not features:
        features = ['核心流程']

    target = None
    try:
        if target_count not in (None, ''):
            target = max(1, int(target_count))
    except Exception:
        target = None

    if not cleaned:
        seed_count = target if target is not None else min(12, max(6, len(features) * 2))
        for i in range(seed_count):
            feature = features[i % len(features)]
            cleaned.append(build_placeholder_case(feature, i + 1, mode=mode))

    if target is not None and len(cleaned) < target:
        idx_seed = len(cleaned)
        attempts = 0
        max_attempts = max(target * 4, len(features) * 4)
        while len(cleaned) < target and attempts < max_attempts:
            feature = features[(len(cleaned) - idx_seed) % len(features)]
            extra = build_placeholder_case(feature, len(cleaned) + 1, mode=mode)
            extra_title = normalize_case_title(extra.get('title') or feature)
            extra['title'] = extra_title or str(feature)
            dedupe_key = str(extra.get('title') or '').strip().lower()

            attempts += 1
            if dedupe_key in seen_title_keys and _has_semantic_duplicate(extra):
                continue
            if _has_semantic_duplicate(extra):
                continue
            seen_title_keys.add(dedupe_key)
            cleaned.append(extra)

    return cleaned



def build_quality_guard_case(feature, tag, index):
    feature_text = str(feature or "").strip() or "core"
    tag = str(tag or "").strip() or "exception"
    mapping = {
        "exception": {
            "title": "{}-exception".format(feature_text),
            "steps": "1.Prepare invalid inputs;2.Execute {} flow;3.Verify error code and rollback".format(feature_text),
            "expected": "System blocks invalid request and returns clear error",
            "type": "回归",
            "design_method": "异常流"
        },
        "boundary": {
            "title": "{}-boundary".format(feature_text),
            "steps": "1.Prepare min/max boundary values;2.Execute {} flow;3.Verify boundary handling".format(feature_text),
            "expected": "Boundary values are handled correctly",
            "type": "功能",
            "design_method": "边界值"
        },
        "security": {
            "title": "{}-security".format(feature_text),
            "steps": "1.Use unprivileged identity for {} action;2.Send request;3.Check auth behavior".format(feature_text),
            "expected": "Unauthorized access is blocked and auditable",
            "type": "安全",
            "design_method": "安全测试"
        },
        "performance": {
            "title": "{}-performance".format(feature_text),
            "steps": "1.Build concurrent requests;2.Run load test on {} API;3.Record latency and error rate".format(feature_text),
            "expected": "Performance metrics meet target threshold",
            "type": "回归",
            "design_method": "场景法"
        },
        "compatibility": {
            "title": "{}-compatibility".format(feature_text),
            "steps": "1.Run {} flow in multi environments;2.Check UI/API behavior;3.Record differences".format(feature_text),
            "expected": "Behavior is consistent across environments",
            "type": "功能",
            "design_method": "场景法"
        },
        "api": {
            "title": "{}-api-field".format(feature_text),
            "steps": "1.Build payload with missing/invalid fields;2.Call {} API;3.Verify response schema".format(feature_text),
            "expected": "Field validation is strict and response is stable",
            "type": "接口",
            "design_method": "接口契约"
        }
    }
    return mapping.get(tag, mapping["exception"])
def enforce_doc_type_case_distribution(cases, understanding, doc_type='requirement'):
    mode = normalize_doc_type(doc_type, json.dumps(understanding or {}, ensure_ascii=False))
    if mode not in ('api', 'mixed'):
        return cases if isinstance(cases, list) else []

    refined = [item for item in (cases or []) if isinstance(item, dict)]
    if not refined:
        return refined

    features = [str(x).strip() for x in (understanding or {}).get('features', []) if str(x).strip()]
    module = str((understanding or {}).get('module') or 'core').strip() or 'core'

    def _is_api_case(item):
        txt = '{} {}'.format(item.get('title') or '', item.get('steps') or '').lower()
        if str(item.get('type') or '').strip() == '接口':
            return True
        return any(k in txt for k in ['api', 'http', '/', '接口', '报文', '字段', '状态码'])

    total = len(refined)
    api_idx = [i for i, item in enumerate(refined) if _is_api_case(item)]
    api_ratio = (len(api_idx) / float(total)) if total else 0.0

    target_ratio = 0.7 if mode == 'api' else 0.45
    if api_ratio < target_ratio:
        need = int(total * target_ratio + 0.9999) - len(api_idx)
        for idx, item in enumerate(refined):
            if need <= 0:
                break
            if idx in api_idx:
                continue
            item['type'] = '接口'
            if not str(item.get('design_method') or '').strip():
                item['design_method'] = '接口契约'
            steps = str(item.get('steps') or '').strip()
            if '状态码' not in steps and 'schema' not in steps.lower() and '字段' not in steps:
                item['steps'] = (steps + ';4.校验状态码、响应字段与错误码').strip(';')
            need -= 1

    required_tags = ['api', 'boundary', 'exception', 'security'] if mode == 'api' else ['api', 'exception']
    existing_titles = set([str((x or {}).get('title') or '').strip().lower() for x in refined])
    seq = len(refined)

    for tag in required_tags:
        has_tag = False
        for item in refined:
            txt = '{} {}'.format(item.get('title') or '', item.get('steps') or '').lower()
            if tag == 'api' and any(k in txt for k in ['api', '接口', '报文', '字段', 'schema']):
                has_tag = True
                break
            if tag == 'boundary' and any(k in txt for k in ['boundary', '边界', 'max', 'min', '长度']):
                has_tag = True
                break
            if tag == 'exception' and any(k in txt for k in ['error', '异常', '错误码', 'fail', 'timeout']):
                has_tag = True
                break
            if tag == 'security' and any(k in txt for k in ['auth', 'token', '鉴权', '权限', '越权']):
                has_tag = True
                break
        if has_tag:
            continue

        seq += 1
        seed_feature = features[(seq - 1) % len(features)] if features else module
        extra_case = build_quality_guard_case(seed_feature, tag, seq)
        normalized_title = normalize_case_title(extra_case.get('title') or 'api_case')
        title_key = str(normalized_title or '').strip().lower()
        if not title_key or title_key in existing_titles:
            continue
        extra_case['title'] = normalized_title
        existing_titles.add(title_key)
        refined.append(extra_case)

    return refined


def _build_quality_recommendations(insights, understanding):
    recommendations = []
    feature_total = len([str(x).strip() for x in (understanding or {}).get('features', []) if str(x).strip()])

    feature_coverage = float(insights.get('feature_coverage_rate') or 0)
    risk_coverage = float(insights.get('risk_coverage_rate') or 0)
    completeness_rate = float(insights.get('completeness_rate') or 0)
    duplicate_rate = float(insights.get('duplicate_rate') or 0)
    type_diversity = int(insights.get('type_diversity') or 0)
    total_cases = int(insights.get('total_cases') or 0)
    layer_distribution = insights.get('layer_distribution') or {}
    missing_layers = [str(x).strip() for x in (insights.get('missing_layers') or []) if str(x).strip()]

    layer_total = 0
    for _, cnt in layer_distribution.items():
        try:
            layer_total += int(cnt or 0)
        except Exception:
            continue
    main_flow_ratio = 0.0 if layer_total <= 0 else round(float(layer_distribution.get('主流程', 0) or 0) * 100.0 / layer_total, 1)

    if feature_coverage < 85:
        recommendations.append({
            'priority': 'high',
            'title': '功能覆盖偏低',
            'action': '补充未覆盖功能点：{}'.format('、'.join((insights.get('uncovered_features') or [])[:5]) or '请基于需求拆分主链路与分支场景')
        })

    if risk_coverage < 85:
        recommendations.append({
            'priority': 'high',
            'title': '风险覆盖不足',
            'action': '补充风险类型：{}'.format('、'.join((insights.get('missing_risk_tags') or [])[:5]) or '异常流/边界值/安全测试')
        })

    if duplicate_rate >= 15:
        recommendations.append({
            'priority': 'medium',
            'title': '案例重复偏高',
            'action': '建议按“输入条件 / 断言点 / 业务规则”重写重复标题，优先保留差异断言更明确的用例。'
        })

    if completeness_rate < 95:
        recommendations.append({
            'priority': 'medium',
            'title': '必填项完整度不足',
            'action': '部分用例缺少步骤或预期，建议补齐后再写入，避免执行歧义。'
        })

    if feature_total >= 3 and total_cases < max(8, feature_total * 2):
        recommendations.append({
            'priority': 'low',
            'title': '案例总量偏少',
            'action': '按功能点至少 2 条（主流程 + 异常/边界）补齐，提升回归稳定性。'
        })

    if type_diversity < 3:
        recommendations.append({
            'priority': 'low',
            'title': '用例类型单一',
            'action': '建议混合功能/接口/回归（必要时加安全或兼容），提高覆盖层次。'
        })

    if missing_layers and total_cases >= 4:
        recommendations.append({
            'priority': 'medium',
            'title': '分层覆盖不均衡',
            'action': '当前缺少{}层用例，建议按“主流程→异常→边界→安全”补齐。'.format('、'.join(missing_layers[:4]))
        })

    if main_flow_ratio < 25 and total_cases >= 6:
        recommendations.append({
            'priority': 'low',
            'title': '主流程占比偏低',
            'action': '建议补充主流程基线用例，确保回归时快速识别核心功能回退。'
        })

    if not recommendations:
        recommendations.append({
            'priority': 'ok',
            'title': '质量状态良好',
            'action': '当前覆盖、完整度与分布较均衡，可直接进入执行与写入。'
        })

    return recommendations[:6]


def compute_case_quality_insights(cases, understanding):
    case_list = cases if isinstance(cases, list) else []
    total = len(case_list)
    features = [str(x).strip() for x in (understanding or {}).get("features", []) if str(x).strip()]
    risk_tags = [str(x).strip() for x in (understanding or {}).get("risk_tags", []) if str(x).strip()]

    def case_text(item):
        if not isinstance(item, dict):
            return ""
        return "{} {} {}".format(item.get("title", ""), item.get("steps", ""), item.get("expected", "")).lower()

    text_list = [case_text(item) for item in case_list]
    completeness = 0
    for item in case_list:
        if isinstance(item, dict) and str(item.get("title") or "").strip() and str(item.get("steps") or "").strip() and str(item.get("expected") or "").strip():
            completeness += 1

    covered_features = []
    for feature in features:
        token = feature.lower()
        if any(token in txt for txt in text_list):
            covered_features.append(feature)
    uncovered_features = [f for f in features if f not in covered_features]

    risk_keywords = {
        "security": ["permission", "auth", "token", "security", "权限", "鉴权", "越权"],
        "boundary": ["boundary", "max", "min", "empty", "invalid", "边界", "最大", "最小"],
        "exception": ["error", "exception", "fail", "timeout", "rollback", "异常", "失败", "错误"],
        "performance": ["performance", "load", "latency", "并发", "耗时", "压测"],
        "compatibility": ["compat", "browser", "platform", "兼容", "版本"],
        "api": ["api", "http", "schema", "payload", "field", "接口", "报文", "字段"]
    }

    covered_risk = []
    for risk in risk_tags:
        keys = risk_keywords.get(risk, [risk])
        if any(any(k.lower() in txt for k in keys) for txt in text_list):
            covered_risk.append(risk)
    missing_risk = [r for r in risk_tags if r not in covered_risk]

    feature_coverage = 100.0 if not features else round(len(covered_features) * 100.0 / max(1, len(features)), 1)
    risk_coverage = 100.0 if not risk_tags else round(len(covered_risk) * 100.0 / max(1, len(risk_tags)), 1)
    completeness_rate = 100.0 if total <= 0 else round(completeness * 100.0 / total, 1)

    type_set = set()
    type_counter = Counter()
    method_counter = Counter()
    layer_counter = Counter()

    def infer_case_layer(item, txt=''):
        content = str(txt or '').lower()
        method_text = str((item or {}).get('design_method') or '').lower()

        security_keys = ['security', 'auth', 'token', 'permission', '越权', '权限', '鉴权', '安全']
        boundary_keys = ['boundary', 'max', 'min', 'length', '边界', '最大', '最小', '长度', '等价']
        exception_keys = ['error', 'exception', 'fail', 'timeout', 'rollback', '异常', '失败', '错误']

        if any(k in content for k in security_keys) or '安全' in method_text:
            return '安全'
        if any(k in content for k in boundary_keys) or '边界' in method_text or '等价' in method_text:
            return '边界'
        if any(k in content for k in exception_keys) or '异常' in method_text or '状态迁移' in method_text:
            return '异常'
        return '主流程'

    for idx, item in enumerate(case_list):
        if isinstance(item, dict):
            t = str(item.get("type") or "").strip()
            if t:
                type_set.add(t)
                type_counter[t] += 1
            m = str(item.get("design_method") or "").strip()
            if m:
                method_counter[m] += 1

            txt = text_list[idx] if idx < len(text_list) else ''
            layer_counter[infer_case_layer(item, txt)] += 1

    normalized_titles = []
    for item in case_list:
        if not isinstance(item, dict):
            continue
        title = normalize_case_title(item.get('title') or '')
        key = str(title or '').strip().lower()
        if key:
            normalized_titles.append(key)

    unique_title_count = len(set(normalized_titles))
    duplicate_count = max(0, total - unique_title_count)
    duplicate_rate = 0.0 if total <= 0 else round(duplicate_count * 100.0 / total, 1)

    feature_case_hits = {}
    for feature in features:
        token = str(feature or '').strip().lower()
        if not token:
            continue
        hit_count = sum(1 for txt in text_list if token in txt)
        if hit_count > 0:
            feature_case_hits[feature] = hit_count

    risk_case_hits = {}
    for risk in risk_tags:
        keys = risk_keywords.get(risk, [risk])
        hit_count = 0
        for txt in text_list:
            if any(str(k).lower() in txt for k in keys):
                hit_count += 1
        if hit_count > 0:
            risk_case_hits[risk] = hit_count

    score = round(min(100.0, feature_coverage * 0.5 + risk_coverage * 0.3 + completeness_rate * 0.2 + (5 if len(type_set) >= 3 else 0)), 1)

    layers = ['主流程', '异常', '边界', '安全']
    layer_distribution = {name: int(layer_counter.get(name, 0)) for name in layers}
    layer_diversity = len([1 for _, cnt in layer_distribution.items() if int(cnt or 0) > 0])
    layer_coverage_rate = 100.0 if total <= 0 else round(layer_diversity * 100.0 / len(layers), 1)
    missing_layers = [name for name in layers if int(layer_distribution.get(name, 0) or 0) <= 0] if total > 0 else []

    insights = {
        "coverage_score": score,
        "feature_coverage_rate": feature_coverage,
        "risk_coverage_rate": risk_coverage,
        "completeness_rate": completeness_rate,
        "duplicate_rate": duplicate_rate,
        "duplicate_count": duplicate_count,
        "covered_features": covered_features,
        "uncovered_features": uncovered_features,
        "covered_risk_tags": covered_risk,
        "missing_risk_tags": missing_risk,
        "feature_case_hits": feature_case_hits,
        "risk_case_hits": risk_case_hits,
        "type_distribution": dict(type_counter),
        "method_distribution": dict(method_counter),
        "type_diversity": len(type_set),
        "layer_distribution": layer_distribution,
        "layer_diversity": layer_diversity,
        "layer_coverage_rate": layer_coverage_rate,
        "missing_layers": missing_layers,
        "total_cases": total
    }

    insights['recommendations'] = _build_quality_recommendations(insights, understanding)
    return insights


def repair_cases_with_self_check(cases, understanding, target_count=None, mode="balanced"):
    refined = normalize_cases_for_agent(cases, understanding, target_count=target_count, mode=mode)
    insights = compute_case_quality_insights(refined, understanding)

    features = [str(x).strip() for x in (understanding or {}).get("features", []) if str(x).strip()]
    module = str((understanding or {}).get("module") or "core").strip() or "core"

    additions = []
    seq = len(refined)

    for feature in insights.get("uncovered_features", [])[:8]:
        seq += 1
        additions.append(build_placeholder_case(feature, seq, mode=mode))

    for risk_tag in insights.get("missing_risk_tags", [])[:4]:
        seq += 1
        seed_feature = features[(seq - 1) % len(features)] if features else module
        additions.append(build_quality_guard_case(seed_feature, risk_tag, seq))

    if additions:
        existing = set([str((x or {}).get("title") or "").strip().lower() for x in refined if isinstance(x, dict)])
        for item in additions:
            title = normalize_case_title(item.get("title") or "")
            final_title = title or "extra_case"
            title_key = final_title.lower()
            if title_key in existing:
                continue
            item["title"] = final_title
            existing.add(title_key)
            refined.append(item)

    final_insights = compute_case_quality_insights(refined, understanding)
    repair_meta = {
        "added_cases": len(additions),
        "added_for_features": len(insights.get("uncovered_features", [])[:8]),
        "added_for_risks": len(insights.get("missing_risk_tags", [])[:4])
    }
    return refined, final_insights, repair_meta


# ========== SSE 生成接口 ==========
def test_agent_generate():
    payload = request.get_json(silent=True) or {}
    requirement = str(payload.get('requirement', '')).strip()
    raw_case_count = payload.get('case_count', None)
    case_count = None
    try:
        if raw_case_count not in (None, ''):
            case_count = max(1, int(raw_case_count))
    except Exception:
        case_count = None

    input_mode = str(payload.get('input_mode', 'text') or 'text').strip().lower()
    source_name = str(payload.get('source_name', '') or '').strip()
    doc_type = normalize_doc_type(payload.get('doc_type', 'auto'), requirement)
    case_style = 'balanced'

    if not requirement:
        return jsonify({'success': False, 'error': '需求内容不能为空'})

    def generate():
        stage_state = {'stage': 0, 'label': '准备中', 'progress': 0}

        def emit_stage(stage, label, progress):
            stage_state['stage'] = int(stage or 0)
            stage_state['label'] = str(label or '').strip() or '处理中'
            stage_state['progress'] = max(0, min(100, int(progress or 0)))
            return sse_event('stage', {
                'stage': stage_state['stage'],
                'label': stage_state['label'],
                'progress': stage_state['progress']
            })

        def build_error_payload(exc_msg):
            message = str(exc_msg or '未知错误').strip() or '未知错误'
            lower = message.lower()
            suggestion = '请点击重试；若连续失败，请稍后再试。'
            if any(k in lower for k in ['timeout', 'timed out', 'network', 'connection', 'dns', 'httpconnectionpool', 'max retries exceeded']):
                suggestion = '网络或模型服务暂时异常，建议直接点击“重试生成”。'
            elif any(k in lower for k in ['json', 'parse', 'decode']):
                suggestion = '模型返回格式异常，建议重试一次；必要时可拆分需求后再生成。'
            elif any(k in lower for k in ['empty', '为空', '不能为空']):
                suggestion = '需求内容可能过短或为空，请补充后再重试。'

            return {
                'msg': message,
                'stage': int(stage_state.get('stage') or 0),
                'label': str(stage_state.get('label') or ''),
                'progress': int(stage_state.get('progress') or 0),
                'recoverable': True,
                'suggestion': suggestion
            }

        try:
            # 阶段1：理解需求
            yield emit_stage(1, '理解需求', 10)
            yield sse_event('log', '━━━━ 阶段1 理解需求 ━━━━')
            yield sse_event('log', '【输入】需求原文: ' + requirement[:200])
            yield sse_event('log', '【输入】文档类型: {} / 输入模式: {}{}'.format(doc_type, input_mode, (' / 来源: ' + source_name) if source_name else ''))
            req_len = len(requirement)
            if doc_type == 'api':
                understand_chunk_limit = 30
            elif req_len >= 90000:
                understand_chunk_limit = 18
            else:
                understand_chunk_limit = 12
            raw_understanding, understand_meta = stage_understand_requirement_chunked(
                requirement,
                doc_type=doc_type,
                chunk_size=7000,
                max_chunks=understand_chunk_limit
            )
            if understand_meta.get('chunked'):
                yield sse_event('log', '【解析】长文档分段理解：已处理 {}/{} 段'.format(
                    understand_meta.get('used_chunks', 0),
                    understand_meta.get('total_chunks', 0)
                ))
                if int(understand_meta.get('omitted_chunks', 0) or 0) > 0:
                    yield sse_event('log', '【提示】文档超长，仍有 {} 段未纳入（建议拆分后继续生成）'.format(
                        understand_meta.get('omitted_chunks', 0)
                    ))
            understanding = normalize_understanding_payload(raw_understanding, requirement, doc_type=doc_type)
            if not understanding:
                yield sse_event('error', build_error_payload('需求理解失败，请重试'))
                return
            yield sse_event('log', '【输出】模块: ' + str(understanding.get('module', '无')))
            yield sse_event('log', '【输出】功能点: ' + '、'.join([str(x) for x in understanding.get('features', [])]))
            yield sse_event('log', '【输出】风险标签: ' + '、'.join([str(x) for x in understanding.get('risk_tags', [])]))
            yield sse_event('result', {'key': 'understanding', 'data': understanding})

            # 阶段2：检索知识库
            yield emit_stage(2, '检索知识库', 30)
            keywords = [str(x) for x in understanding.get('features', [])[:5]]
            keywords += [str(x) for x in understanding.get('module', '').split()]
            keywords = [k for k in keywords if k and len(k) >= 2]
            yield sse_event('log', '━━━━ 阶段2 检索知识库 ━━━━')
            yield sse_event('log', '【输入】检索关键词: ' + ('、'.join(keywords) if keywords else '无(功能点为空)'))
            wiki_snippets, kw_list = search_wiki(keywords)
            yield sse_event('result', {'key': 'wiki', 'data': [{'title': d['title'], 'hit': d['hit']} for d in wiki_snippets]})
            if wiki_snippets:
                for d in wiki_snippets:
                    yield sse_event('log', '【命中】{} (关键词: {})'.format(d['title'], '、'.join(d['hit'])))
            else:
                yield sse_event('log', '【输出】未检索到匹配文档（知识库中无相关关键词内容）')

            # 阶段3：生成版本/需求/计划
            yield emit_stage(3, '生成版本/需求/计划', 50)
            yield sse_event('log', '━━━━ 阶段3 生成版本/需求/计划 ━━━━')
            yield sse_event('log', '【输入】需求理解JSON: ' + json.dumps(understanding, ensure_ascii=False)[:200])
            meta = stage_generate_meta(understanding)
            if not isinstance(meta, dict):
                meta = {}
            plan = meta.get('plan') if isinstance(meta.get('plan'), dict) else {}
            if case_count is not None:
                plan['total'] = str(case_count)
            meta['plan'] = plan
            yield sse_event('result', {'key': 'meta', 'data': meta})
            yield sse_event('log', '【输出】版本: ' + str((meta.get('version') or {}).get('name', '无')))
            yield sse_event('log', '【输出】需求: ' + str((meta.get('requirement') or {}).get('name', '无')))
            yield sse_event('log', '【输出】计划: ' + str((meta.get('plan') or {}).get('name', '无')))

            # 阶段4：生成测试案例
            yield emit_stage(4, '生成测试案例', 70)
            target_txt = '自动' if case_count is None else str(case_count)
            yield sse_event('log', '━━━━ 阶段4 生成测试案例 (目标{}条, 模式={}, 文档类型={}) ━━━━'.format(target_txt, case_style, doc_type))

            plan_hint = None
            try:
                plan_hint = int(str((meta.get('plan') or {}).get('total') or 0))
            except Exception:
                plan_hint = None

            plan_total, target_source = estimate_target_case_count(
                understanding,
                doc_type=doc_type,
                requested=case_count,
                plan_suggest=plan_hint
            )
            yield sse_event('log', '【策略】案例目标={}（来源:{}）'.format(plan_total, '用户输入' if target_source == 'manual' else '智能估算'))

            raw_cases = stage_generate_cases(understanding, wiki_snippets, plan_total, doc_type=doc_type)
            normalized_cases = normalize_cases_for_agent(raw_cases, understanding, target_count=plan_total, mode=case_style)
            cases, quality_insights, repair_meta = repair_cases_with_self_check(normalized_cases, understanding, target_count=plan_total, mode=case_style)
            cases = enforce_doc_type_case_distribution(cases, understanding, doc_type=doc_type)
            cases = prune_cases_quality_first(cases, understanding, target_count=plan_total, doc_type=doc_type)
            quality_insights = compute_case_quality_insights(cases, understanding)
            yield sse_event('result', {'key': 'cases', 'data': cases})
            yield sse_event('log', '【输出】生成 {} 条测试案例（质量优先筛选后）'.format(len(cases)))
            yield sse_event('log', '【自检】覆盖评分 {} 分（功能覆盖{}%，风险覆盖{}%，完整度{}%）'.format(
                quality_insights.get('coverage_score', 0),
                quality_insights.get('feature_coverage_rate', 0),
                quality_insights.get('risk_coverage_rate', 0),
                quality_insights.get('completeness_rate', 0)
            ))
            yield sse_event('log', '【自检】重复率 {}%，类型多样性 {}'.format(
                quality_insights.get('duplicate_rate', 0),
                quality_insights.get('type_diversity', 0)
            ))
            layer_dist = (quality_insights or {}).get('layer_distribution') or {}
            yield sse_event('log', '【自检】分层覆盖 主流程{} / 异常{} / 边界{} / 安全{}'.format(
                layer_dist.get('主流程', 0),
                layer_dist.get('异常', 0),
                layer_dist.get('边界', 0),
                layer_dist.get('安全', 0)
            ))
            if (repair_meta or {}).get('added_cases', 0) > 0:
                yield sse_event('log', '【自检补全】新增{}条（功能补齐{}条，风险补齐{}条）'.format(
                    repair_meta.get('added_cases', 0),
                    repair_meta.get('added_for_features', 0),
                    repair_meta.get('added_for_risks', 0)
                ))
            recs = (quality_insights or {}).get('recommendations', [])
            if recs:
                top_rec = recs[0]
                yield sse_event('log', '建议: {} - {}'.format(top_rec.get('title', '优化建议'), top_rec.get('action', '')))
            for i, c in enumerate(cases[:3], 1):
                yield sse_event('log', '  案例{}: {}'.format(i, c.get('title', '')))
            if len(cases) > 3:
                yield sse_event('log', '  ... 共{}条'.format(len(cases)))

            insights = {
                'wiki_hits': len(wiki_snippets),
                'feature_count': len(understanding.get('features') or []),
                'risk_tag_count': len(understanding.get('risk_tags') or []),
                'case_count': len(cases),
                'mode': case_style,
                'doc_type': doc_type,
                'input_mode': input_mode,
                'target_case_count': int(plan_total or 0),
                'target_source': target_source,
                'understand_chunked': bool((locals().get('understand_meta') or {}).get('chunked')),
                'understand_used_chunks': int((locals().get('understand_meta') or {}).get('used_chunks', 1) or 1),
                'understand_total_chunks': int((locals().get('understand_meta') or {}).get('total_chunks', 1) or 1),
                'understand_omitted_chunks': int((locals().get('understand_meta') or {}).get('omitted_chunks', 0) or 0),
                'coverage_score': (quality_insights or {}).get('coverage_score', 0),
                'feature_coverage_rate': (quality_insights or {}).get('feature_coverage_rate', 0),
                'risk_coverage_rate': (quality_insights or {}).get('risk_coverage_rate', 0),
                'completeness_rate': (quality_insights or {}).get('completeness_rate', 0),
                'duplicate_rate': (quality_insights or {}).get('duplicate_rate', 0),
                'duplicate_count': (quality_insights or {}).get('duplicate_count', 0),
                'type_diversity': (quality_insights or {}).get('type_diversity', 0),
                'type_distribution': (quality_insights or {}).get('type_distribution', {}),
                'method_distribution': (quality_insights or {}).get('method_distribution', {}),
                'layer_distribution': (quality_insights or {}).get('layer_distribution', {}),
                'layer_diversity': (quality_insights or {}).get('layer_diversity', 0),
                'layer_coverage_rate': (quality_insights or {}).get('layer_coverage_rate', 0),
                'missing_layers': (quality_insights or {}).get('missing_layers', []),
                'feature_case_hits': (quality_insights or {}).get('feature_case_hits', {}),
                'risk_case_hits': (quality_insights or {}).get('risk_case_hits', {}),
                'uncovered_features': (quality_insights or {}).get('uncovered_features', []),
                'missing_risk_tags': (quality_insights or {}).get('missing_risk_tags', []),
                'recommendations': (quality_insights or {}).get('recommendations', [])
            }
            yield sse_event('result', {'key': 'insights', 'data': insights})

            # 阶段5：版本排期估算
            yield emit_stage(5, '版本排期估算', 82)
            yield sse_event('log', '━━━━ 阶段5 版本排期估算 ━━━━')
            version_name, version_desc, schedule_date = estimate_version_and_schedule(understanding, meta, cases, plan_total)
            version_obj = meta.get('version') if isinstance(meta.get('version'), dict) else {}
            current_name = str(version_obj.get('name') or '').strip()
            if (
                (not current_name)
                or re.fullmatch(r'V?\d{8}', current_name, flags=re.IGNORECASE)
                or re.fullmatch(r'\d{4}-\d{2}-\d{2}', current_name)
            ):
                version_obj['name'] = version_name
            version_obj['desc'] = version_desc
            version_obj['date'] = schedule_date
            meta['version'] = version_obj

            plan_obj = meta.get('plan') if isinstance(meta.get('plan'), dict) else {}
            plan_obj['date'] = schedule_date
            meta['plan'] = plan_obj

            yield sse_event('log', '【输出】版本标题: {}，预计上线: {}'.format(meta['version'].get('name', ''), schedule_date))
            yield sse_event('result', {'key': 'meta', 'data': meta})

            # 阶段6：回归脚本（默认关闭）
            yield emit_stage(6, '生成完成', 100)
            yield sse_event('log', '━━━━ 阶段6 回归脚本已关闭 ━━━━')
            yield sse_event('log', '【输出】已跳过回归脚本生成（需真实环境与接口清单，默认不产出）')
            yield sse_event('done', {'success': True})

        except Exception as e:
            logger.exception('测试Agent生成失败')
            yield sse_event('error', build_error_payload(str(e)))

    return Response(generate(), mimetype='text/event-stream', headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'})


# ========== 确认写入接口 ==========
def test_agent_write():
    data = request.get_json()
    result = {
        'version': data.get('version'),
        'requirement': data.get('requirement'),
        'plan': data.get('plan'),
        'cases': data.get('cases', []),
        'script': '',
        'module': data.get('module', 'agent'),
        'imported_file_meta': data.get('imported_file_meta')
    }
    written = stage_write(result, source='agent')
    detail = {}
    errors = []

    for key in ['version', 'requirement', 'plan']:
        if result.get(key):
            detail[key] = 'OK' if written.get(key) else 'FAIL'
    if written.get('requirement_attachment'):
        detail['requirement_attachment'] = written.get('requirement_attachment')

    if result.get('cases'):
        detail['cases'] = '{}条'.format(written.get('cases', 0))
        if written.get('cases_file'):
            detail['cases_file'] = written.get('cases_file')
        if written.get('case_link_name'):
            detail['case_link_name'] = written.get('case_link_name')
        if written.get('execution_project_id'):
            detail['execution_project_id'] = written.get('execution_project_id')

    if written.get('errors'):
        errors = written['errors']

    ok = True
    if result.get('cases') and int(written.get('cases', 0) or 0) <= 0:
        ok = False
    if errors:
        ok = False

    return jsonify({'success': ok, 'written': written, 'detail': detail, 'errors': errors})

















