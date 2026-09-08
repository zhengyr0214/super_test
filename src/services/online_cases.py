# -*- coding: utf-8 -*-
from flask import request, jsonify
import os
import json
import uuid
import re
from datetime import datetime
from openpyxl import Workbook, load_workbook

from services.anli import UPLOAD_FOLDER as CASE_REPO_ROOT

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ONLINE_CASES_DIR = os.path.join(PROJECT_ROOT, 'src', 'test_tool_data', 'online_cases')
os.makedirs(ONLINE_CASES_DIR, exist_ok=True)

CASE_MODE_FORM = 'form'
CASE_MODE_MIND = 'mind'
VALID_CASE_MODES = {CASE_MODE_FORM, CASE_MODE_MIND}

MIND_STAGE_WIDTH = 8000.0
MIND_STAGE_HEIGHT = 5000.0
MIND_BOUND_X_PADDING = 12.0
MIND_BOUND_BOTTOM_PADDING = 12.0
MIND_BOUND_TOP_DEFAULT = -320.0
MIND_BOUND_TOP_MIN = -40000.0

def _normalize_case_mode(value, fallback=CASE_MODE_FORM):
    raw = str(value or '').strip().lower()
    if raw in VALID_CASE_MODES:
        return raw

    fb = str(fallback or CASE_MODE_FORM).strip().lower()
    return fb if fb in VALID_CASE_MODES else CASE_MODE_FORM


def _now_text():
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def _parse_time(text):
    if not text:
        return datetime.min
    try:
        return datetime.strptime(str(text), '%Y-%m-%d %H:%M:%S')
    except Exception:
        return datetime.min


def _safe_filename(text):
    value = str(text or '').strip()
    if not value:
        return 'online_case'
    value = re.sub(r'[\\/:*?"<>|]+', '_', value)
    value = re.sub(r'\s+', '_', value)
    return value[:80] or 'online_case'


def _case_file(case_id):
    return os.path.join(ONLINE_CASES_DIR, '{}.json'.format(case_id))


def _read_json_file(path, default=None):
    fallback = default if default is not None else {}
    try:
        with open(path, 'r', encoding='utf-8') as file_obj:
            data = json.load(file_obj)
        return data if isinstance(data, dict) else fallback
    except Exception:
        return fallback


def _normalize_repo_relative_path(raw_path):
    text = str(raw_path or '').strip().replace('\\', '/').replace('//', '/')
    return text.lstrip('/')


def _resolve_repo_case_path(raw_path):
    rel_path = _normalize_repo_relative_path(raw_path)
    if not rel_path:
        raise ValueError('缺少案例仓库文件路径')

    ext = os.path.splitext(rel_path)[1].lower().lstrip('.')
    if ext not in {'json', 'xlsx', 'xmind'}:
        raise ValueError('仅支持加载 JSON / XLSX / XMIND 案例文件')

    candidate = os.path.normpath(os.path.join(CASE_REPO_ROOT, rel_path))
    repo_root = os.path.normpath(CASE_REPO_ROOT)
    try:
        is_inside = os.path.commonpath([candidate, repo_root]) == repo_root
    except Exception:
        is_inside = False

    if not is_inside:
        raise ValueError('仓库文件路径非法')

    return candidate, rel_path.replace('\\', '/'), ext


def _resolve_repo_json_path(raw_path):
    candidate, rel_path, ext = _resolve_repo_case_path(raw_path)
    if ext != 'json':
        raise ValueError('仅支持加载JSON案例文件')
    return candidate, rel_path


def _cell_text(value):
    if value is None:
        return ''
    if isinstance(value, str):
        return value.strip()
    return str(value).strip()


def _pick_repo_sync_path(source_relative_path):
    rel = _normalize_repo_relative_path(source_relative_path)
    if not rel:
        return ''
    if rel.lower().endswith('.json'):
        return rel

    base, _ = os.path.splitext(rel)
    return base + '.json'


def _priority_to_p(value):
    text = str(value or '').strip().lower()
    if not text:
        return 'P2'
    if text in {'p0', '0', '高', 'highest', 'critical'}:
        return 'P0'
    if text in {'p1', '1', '中高', 'high'}:
        return 'P1'
    if text in {'p2', '2', '中', 'medium'}:
        return 'P2'
    if text in {'p3', '3', '低', 'low'}:
        return 'P3'
    return 'P2'


def _extract_repo_cases_from_xmind(project_data):
    source = project_data if isinstance(project_data, dict) else {}
    modules = source.get('modules') if isinstance(source.get('modules'), list) else []
    cases = []

    def walk(nodes, module_path=''):
        node_list = nodes if isinstance(nodes, list) else []
        for node in node_list:
            if not isinstance(node, dict):
                continue

            node_type = str(node.get('type') or '').strip().lower()
            title = str(node.get('title') or node.get('name') or '').strip()
            current_path = str(node.get('full_path') or '').strip()
            next_module_path = module_path
            if node_type == 'module':
                next_module_path = current_path or title or module_path

            if node_type == 'test_case':
                preconditions = node.get('preconditions') if isinstance(node.get('preconditions'), list) else []
                steps = node.get('steps') if isinstance(node.get('steps'), list) else []
                expected_results = node.get('expected_results') if isinstance(node.get('expected_results'), list) else []

                def to_lines(items):
                    out = []
                    for item in items:
                        text = _cell_text(item)
                        if text:
                            out.append(text)
                    return out

                pre_lines = to_lines(preconditions)
                step_lines = to_lines(steps)
                expected_lines = to_lines(expected_results)

                cases.append({
                    'title': title or '案例{}'.format(len(cases) + 1),
                    'module': next_module_path,
                    'priority': _priority_to_p(node.get('priority')),
                    'tags': '',
                    'precondition': '\n'.join(pre_lines),
                    'steps': '\n'.join(step_lines),
                    'expected': '\n'.join(expected_lines),
                })

            children = node.get('children') if isinstance(node.get('children'), list) else []
            if children:
                walk(children, next_module_path)

    walk(modules, '')
    return cases


def _repo_payload_from_xmind(repo_file_path, repo_relative_path):
    try:
        from services import xmind as xmind_service
    except Exception as exc:
        raise ValueError('缺少XMind解析能力: {}'.format(exc))

    filename = os.path.basename(repo_file_path)
    project_data = xmind_service.parse_xmind_content(str(repo_file_path), filename)
    cases = _extract_repo_cases_from_xmind(project_data)
    case_name = _pick_repo_case_name({'name': project_data.get('name') if isinstance(project_data, dict) else ''}, repo_relative_path)

    return {
        'meta': {
            'name': case_name,
            'mode': CASE_MODE_MIND,
        },
        'mode': CASE_MODE_MIND,
        'cases': cases,
        'form': {},
        'mind': {},
        'mind_graph': {}
    }


def _repo_payload_from_xlsx(repo_file_path, repo_relative_path):
    try:
        workbook = load_workbook(filename=repo_file_path, read_only=True, data_only=True)
    except Exception as exc:
        raise ValueError('XLSX文件解析失败: {}'.format(exc))

    header_alias = {
        '案例标题': 'title', '标题': 'title', '用例标题': 'title', '测试标题': 'title', 'case title': 'title',
        '模块': 'module', '所属模块': 'module', 'module': 'module',
        '优先级': 'priority', 'priority': 'priority',
        '标签': 'tags', 'tag': 'tags', 'tags': 'tags',
        '前置条件': 'precondition', '前置': 'precondition', 'precondition': 'precondition',
        '操作步骤': 'steps', '测试步骤': 'steps', '步骤': 'steps', 'step': 'steps', 'steps': 'steps', 'operationsteps': 'steps',
        '预期结果': 'expected', '测试预期': 'expected', '预期': 'expected', 'expected': 'expected', 'expectedresult': 'expected'
    }

    cases = []
    try:
        for sheet_name in workbook.sheetnames:
            sheet = workbook[sheet_name]
            rows = list(sheet.iter_rows(values_only=True))
            if not rows:
                continue

            header_idx = -1
            header_map = {}
            for idx, row in enumerate(rows):
                values = [str(v).strip() if v is not None else '' for v in row]
                if not any(values):
                    continue
                mapped = {}
                for col_idx, col_name in enumerate(values):
                    key = header_alias.get(col_name.lower() if col_name else '', None)
                    if not key:
                        key = header_alias.get(col_name, None)
                    if key:
                        mapped[key] = col_idx
                if mapped and ('title' in mapped or 'steps' in mapped or 'expected' in mapped or 'precondition' in mapped):
                    header_idx = idx
                    header_map = mapped
                    break

            if header_idx < 0:
                continue

            for row in rows[header_idx + 1:]:
                if not row:
                    continue

                def col_value(key):
                    col = header_map.get(key, -1)
                    if col < 0 or col >= len(row):
                        return ''
                    return _cell_text(row[col])

                title = col_value('title')
                module = col_value('module') or sheet_name
                priority = _priority_to_p(col_value('priority'))
                tags = col_value('tags')
                precondition = col_value('precondition')
                steps = col_value('steps')
                expected = col_value('expected')
                if not precondition and (title or steps or expected):
                    precondition = '无'

                if not any([title, precondition, steps, expected, tags]):
                    continue

                cases.append({
                    'title': title or '案例{}'.format(len(cases) + 1),
                    'module': module,
                    'priority': priority,
                    'tags': tags,
                    'precondition': precondition,
                    'steps': steps,
                    'expected': expected,
                })
    finally:
        try:
            workbook.close()
        except Exception:
            pass

    case_name = _pick_repo_case_name({}, repo_relative_path)
    return {
        'meta': {
            'name': case_name,
            'mode': CASE_MODE_FORM,
        },
        'mode': CASE_MODE_FORM,
        'cases': cases,
        'form': {},
        'mind': {},
        'mind_graph': {}
    }


def _load_repo_payload_by_file(repo_file_path, repo_relative_path, file_ext):
    ext = str(file_ext or '').strip().lower()
    if ext == 'json':
        payload = _read_json_file(repo_file_path, None)
        if not isinstance(payload, dict):
            raise ValueError('仓库JSON文件格式不正确')
        return payload
    if ext == 'xmind':
        return _repo_payload_from_xmind(repo_file_path, repo_relative_path)
    if ext == 'xlsx':
        return _repo_payload_from_xlsx(repo_file_path, repo_relative_path)

    raise ValueError('不支持的仓库文件类型: {}'.format(ext or '-'))


def _pick_repo_case_mode(source):
    payload = source if isinstance(source, dict) else {}
    meta = payload.get('meta') if isinstance(payload.get('meta'), dict) else {}

    raw_mode = str(payload.get('mode') or meta.get('mode') or '').strip().lower()
    if raw_mode in VALID_CASE_MODES:
        return raw_mode

    graph = payload.get('mind_graph') if isinstance(payload.get('mind_graph'), dict) else {}
    graph_nodes = graph.get('nodes') if isinstance(graph.get('nodes'), list) else []
    if len(graph_nodes) > 1:
        return CASE_MODE_MIND

    mind = payload.get('mind') if isinstance(payload.get('mind'), dict) else {}
    mind_children = mind.get('children') if isinstance(mind.get('children'), list) else []
    if mind_children:
        return CASE_MODE_MIND

    return CASE_MODE_FORM


def _pick_repo_case_name(source, relative_path):
    payload = source if isinstance(source, dict) else {}
    meta = payload.get('meta') if isinstance(payload.get('meta'), dict) else {}
    raw_name = str(
        payload.get('name')
        or meta.get('name')
        or os.path.splitext(os.path.basename(str(relative_path or '').replace('\\', '/')))[0]
        or '未命名在线案例'
    ).strip()
    return raw_name or '未命名在线案例'


def _find_online_case_id_by_repo_path(repo_path):
    target = _normalize_repo_relative_path(repo_path)
    if not target:
        return ''

    for filename in os.listdir(ONLINE_CASES_DIR):
        if not filename.endswith('.json'):
            continue

        file_path = os.path.join(ONLINE_CASES_DIR, filename)
        if not os.path.isfile(file_path):
            continue

        item = _read_json_file(file_path, {})
        if not isinstance(item, dict) or item.get('deleted'):
            continue

        current = _normalize_repo_relative_path(item.get('repo_source_path') or item.get('last_sync_path') or '')
        if current and current == target:
            return str(item.get('id') or filename.replace('.json', '')).strip()

    return ''


def _build_online_case_from_repo_payload(repo_payload, relative_path, case_id=None, fallback_created_at='', sync_path=''):
    source = repo_payload if isinstance(repo_payload, dict) else {}
    mode = _pick_repo_case_mode(source)
    name = _pick_repo_case_name(source, relative_path)

    resolved_case_id = str(case_id or '').strip() or 'oc_{}_{}'.format(datetime.now().strftime('%Y%m%d%H%M%S'), uuid.uuid4().hex[:6])
    case_data = _default_case(name=name, case_id=resolved_case_id, mode=mode)

    source_cases = source.get('cases')
    if isinstance(source_cases, list) and source_cases:
        case_data['cases'] = source_cases
    elif isinstance(source.get('form'), dict) and source.get('form'):
        case_data['cases'] = [source.get('form')]

    _normalize_cases_collection(case_data)

    mind = source.get('mind') if isinstance(source.get('mind'), dict) else {}
    if not isinstance(mind, dict):
        mind = {}
    if not mind.get('id'):
        mind['id'] = 'root'
    if not mind.get('title'):
        mind['title'] = str(name or '测试场景')
    if not isinstance(mind.get('children'), list):
        mind['children'] = []

    case_data['name'] = name
    case_data['mode'] = mode
    case_data['mind'] = mind
    case_data['mind_graph'] = _normalize_mind_graph_payload(
        source.get('mind_graph') if isinstance(source.get('mind_graph'), dict) else {},
        fallback_title=str(mind.get('title') or name or '测试场景'),
        fallback_root_id=str(mind.get('id') or 'root')
    )
    case_data['deleted'] = False
    case_data['repo_source_path'] = relative_path
    case_data['last_sync_path'] = _normalize_repo_relative_path(sync_path or relative_path)
    if fallback_created_at:
        case_data['created_at'] = str(fallback_created_at)
    case_data['updated_at'] = _now_text()
    return case_data


def _sort_cases_desc(cases):
    source = cases if isinstance(cases, list) else []
    return sorted(source, key=lambda item: _parse_time((item or {}).get('created_at')), reverse=True)


def _new_case_item(index=1):
    now = _now_text()
    return {
        'id': 'fc_{}'.format(uuid.uuid4().hex[:8]),
        'title': '案例{}'.format(index),
        'module': '',
        'priority': 'P2',
        'tags': '',
        'precondition': '',
        'expected': '',
        'steps': '',
        'created_at': now,
        'updated_at': now
    }


def _legacy_form_from_case_item(case_item):
    steps_text = str(case_item.get('steps') or '').strip()
    step_rows = []
    if steps_text:
        lines = [x.strip() for x in steps_text.splitlines() if x.strip()]
        for idx, line in enumerate(lines):
            step_rows.append({'id': 'step_{}'.format(idx + 1), 'action': line, 'expected': ''})
    if not step_rows:
        step_rows = [{'id': 'step_1', 'action': '', 'expected': ''}]

    return {
        'module': str(case_item.get('module') or ''),
        'priority': str(case_item.get('priority') or 'P2'),
        'tags': str(case_item.get('tags') or ''),
        'precondition': str(case_item.get('precondition') or ''),
        'expected': str(case_item.get('expected') or ''),
        'steps': step_rows
    }


def _normalize_steps(raw_steps):
    if isinstance(raw_steps, str):
        return raw_steps.strip()

    if isinstance(raw_steps, dict):
        action = str(raw_steps.get('action') or '').strip()
        expected = str(raw_steps.get('expected') or '').strip()
        if action and expected:
            return '{} => {}'.format(action, expected)
        return action or expected

    if isinstance(raw_steps, list):
        lines = []
        for item in raw_steps:
            if isinstance(item, dict):
                action = str(item.get('action') or '').strip()
                expected = str(item.get('expected') or '').strip()
                if action and expected:
                    lines.append('{} => {}'.format(action, expected))
                elif action:
                    lines.append(action)
                elif expected:
                    lines.append(expected)
                continue

            plain = str(item or '').strip()
            if plain:
                lines.append(plain)

        return '\n'.join(lines).strip()

    return ''

def _normalize_case_item(raw, index=1, fallback=None):
    source = raw if isinstance(raw, dict) else {}
    old = fallback if isinstance(fallback, dict) else {}
    now = _now_text()

    pre_raw = source.get('precondition')
    if pre_raw is None:
        pre_raw = source.get('preconditions')
    if pre_raw is None:
        pre_raw = source.get('precondition_text')

    expected_raw = source.get('expected')
    if expected_raw is None:
        expected_raw = source.get('expected_result')
    if expected_raw is None:
        expected_raw = source.get('expected_results')

    steps_raw = source.get('steps')
    if steps_raw is None:
        steps_raw = source.get('step')
    if steps_raw is None:
        steps_raw = source.get('operation_steps')
    if steps_raw is None:
        steps_raw = source.get('operationSteps')

    steps_text = _normalize_steps(steps_raw)
    if not steps_text and source.get('steps_text') is not None:
        steps_text = str(source.get('steps_text') or '').strip()

    precondition_text = _normalize_steps(pre_raw)
    expected_text = _normalize_steps(expected_raw)

    return {
        'id': str(source.get('id') or old.get('id') or 'fc_{}'.format(uuid.uuid4().hex[:8])),
        'title': str(source.get('title') or old.get('title') or '案例{}'.format(index)).strip() or '案例{}'.format(index),
        'module': str(source.get('module') if 'module' in source else old.get('module', '')).strip(),
        'priority': str(source.get('priority') if 'priority' in source else old.get('priority', 'P2')).strip() or 'P2',
        'tags': str(source.get('tags') if 'tags' in source else old.get('tags', '')).strip(),
        'precondition': precondition_text if precondition_text or pre_raw is not None else str(old.get('precondition') or '').strip(),
        'expected': expected_text if expected_text or expected_raw is not None else str(old.get('expected') or '').strip(),
        'steps': steps_text if steps_text or steps_raw is not None or 'steps_text' in source else str(old.get('steps') or '').strip(),
        'created_at': str(source.get('created_at') or old.get('created_at') or now),
        'updated_at': str(source.get('updated_at') or now)
    }


def _normalize_cases_collection(case_data):
    source_cases = case_data.get('cases')
    normalized = []

    if isinstance(source_cases, list) and source_cases:
        for idx, item in enumerate(source_cases, start=1):
            normalized.append(_normalize_case_item(item, idx))

    if not normalized:
        legacy_form = case_data.get('form') if isinstance(case_data.get('form'), dict) else {}
        if legacy_form:
            normalized = [_normalize_case_item({
                'id': legacy_form.get('id') or 'fc_{}'.format(uuid.uuid4().hex[:8]),
                'title': legacy_form.get('title') or '案例1',
                'module': legacy_form.get('module') or '',
                'priority': legacy_form.get('priority') or 'P2',
                'tags': legacy_form.get('tags') or '',
                'precondition': legacy_form.get('precondition') or '',
                'expected': legacy_form.get('expected') or '',
                'steps': legacy_form.get('steps')
            }, 1)]

    if not normalized:
        normalized = [_new_case_item(1)]

    normalized = _sort_cases_desc(normalized)
    case_data['cases'] = normalized
    case_data['form'] = _legacy_form_from_case_item(normalized[0])


def _normalize_mind_graph_payload(raw, fallback_title='测试场景', fallback_root_id='root'):
    source = raw if isinstance(raw, dict) else {}
    source_nodes = source.get('nodes') if isinstance(source.get('nodes'), list) else []
    source_edges = source.get('edges') if isinstance(source.get('edges'), list) else []

    nodes = []
    seen = set()
    source_min_y = None
    for item in source_nodes:
        if not isinstance(item, dict):
            continue
        try:
            raw_y = float(item.get('y'))
        except Exception:
            continue
        if source_min_y is None or raw_y < source_min_y:
            source_min_y = raw_y

    dynamic_top_limit = MIND_BOUND_TOP_DEFAULT
    if source_min_y is not None:
        dynamic_top_limit = min(MIND_BOUND_TOP_DEFAULT, float(source_min_y) - 420.0)
        dynamic_top_limit = max(MIND_BOUND_TOP_MIN, dynamic_top_limit)

    for item in source_nodes:
        if not isinstance(item, dict):
            continue
        node_id = str(item.get('id') or '').strip()
        if not node_id or node_id in seen:
            continue

        node_type = str(item.get('type') or 'normal').strip() or 'normal'
        title = str(item.get('title') or '').strip()
        if not title:
            if node_type == 'root':
                title = str(fallback_title or '测试场景')
            elif node_type == 'case_title':
                title = '案例标题'
            elif node_type == 'precondition':
                title = '前置条件'
            elif node_type == 'steps':
                title = '操作步骤'
            elif node_type == 'expected':
                title = '预期结果'
            else:
                title = '新节点'

        try:
            x = float(item.get('x'))
        except Exception:
            x = 600.0
        try:
            y = float(item.get('y'))
        except Exception:
            y = 320.0

        x = max(MIND_BOUND_X_PADDING, min(MIND_STAGE_WIDTH - MIND_BOUND_X_PADDING, x))
        y = max(dynamic_top_limit, min(MIND_STAGE_HEIGHT - MIND_BOUND_BOTTOM_PADDING, y))
        collapsed_raw = item.get('collapsed')
        if isinstance(collapsed_raw, bool):
            collapsed = collapsed_raw
        elif isinstance(collapsed_raw, (int, float)):
            collapsed = bool(collapsed_raw)
        elif isinstance(collapsed_raw, str):
            collapsed = collapsed_raw.strip().lower() in {'1', 'true', 'yes', 'on'}
        else:
            collapsed = False

        nodes.append({
            'id': node_id,
            'title': title,
            'type': node_type,
            'collapsed': collapsed,
            'x': x,
            'y': y,
        })
        seen.add(node_id)

    root = None
    for node in nodes:
        if node.get('type') == 'root':
            root = node
            break
    if root is not None:
        root['collapsed'] = False

    if root is None:
        for node in nodes:
            if node.get('id') == 'root':
                root = node
                node['type'] = 'root'
                break
    if root is not None:
        root['collapsed'] = False

    if root is None:
        root = {
            'id': str(fallback_root_id or 'root'),
            'title': str(fallback_title or '测试场景'),
            'type': 'root',
            'collapsed': False,
            'x': 420.0,
            'y': 240.0,
        }
        nodes.insert(0, root)
        seen.add(root['id'])

    valid_ids = set(node.get('id') for node in nodes)
    edges = []
    edge_keys = set()
    has_parent = set()

    for item in source_edges:
        if not isinstance(item, dict):
            continue
        from_id = str(item.get('from') or '').strip()
        to_id = str(item.get('to') or '').strip()
        if not from_id or not to_id or from_id == to_id:
            continue
        if from_id not in valid_ids or to_id not in valid_ids:
            continue
        if to_id == root.get('id'):
            continue
        if to_id in has_parent:
            continue

        key = '{}->{}'.format(from_id, to_id)
        if key in edge_keys:
            continue

        edges.append({
            'id': str(item.get('id') or 'e_{}'.format(uuid.uuid4().hex[:10])),
            'from': from_id,
            'to': to_id,
        })
        edge_keys.add(key)
        has_parent.add(to_id)

    for node in nodes:
        node_id = node.get('id')
        if node_id == root.get('id'):
            continue
        if node_id not in has_parent:
            edges.append({
                'id': 'e_{}'.format(uuid.uuid4().hex[:10]),
                'from': root.get('id'),
                'to': node_id,
            })

    viewport_source = source.get('viewport') if isinstance(source.get('viewport'), dict) else {}
    try:
        vx = float(viewport_source.get('x'))
    except Exception:
        vx = 80.0
    try:
        vy = float(viewport_source.get('y'))
    except Exception:
        vy = 40.0
    try:
        scale = float(viewport_source.get('scale'))
    except Exception:
        scale = 1.0

    scale = max(0.35, min(2.2, scale))

    return {
        'nodes': nodes,
        'edges': edges,
        'viewport': {
            'x': vx,
            'y': vy,
            'scale': scale,
        }
    }


def _validate_cases_required(cases):
    if not isinstance(cases, list) or not cases:
        raise ValueError('至少需要一条案例')

    for idx, item in enumerate(cases, start=1):
        precondition = str(item.get('precondition') or '').strip()
        expected = str(item.get('expected') or '').strip()
        steps = str(item.get('steps') or '').strip()

        missing = []
        if not precondition:
            missing.append('前置条件')
        if not expected:
            missing.append('预期结果')
        if not steps:
            missing.append('操作步骤')

        if missing:
            raise ValueError('第{}条案例缺少必填项：{}'.format(idx, '、'.join(missing)))


def _default_case(name, case_id, mode=CASE_MODE_FORM):
    now = _now_text()
    first_item = _new_case_item(1)
    return {
        'id': case_id,
        'name': str(name or '未命名在线案例').strip() or '未命名在线案例',
        'created_at': now,
        'updated_at': now,
        'deleted': False,
        'repo_source_path': '',
        'last_sync_path': '',
        'mode': _normalize_case_mode(mode, CASE_MODE_FORM),
        'cases': [first_item],
        'form': _legacy_form_from_case_item(first_item),
        'mind': {
            'id': 'root',
            'title': '测试场景',
            'children': []
        },
        'mind_graph': _normalize_mind_graph_payload(
            {},
            fallback_title='测试场景',
            fallback_root_id='root'
        )
    }


def _read_case(path):
    with open(path, 'r', encoding='utf-8') as file_obj:
        case_data = json.load(file_obj)

    if not isinstance(case_data, dict):
        case_data = {}

    _normalize_cases_collection(case_data)
    case_data['mode'] = _normalize_case_mode(case_data.get('mode'), CASE_MODE_FORM)
    case_data['repo_source_path'] = _normalize_repo_relative_path(
        case_data.get('repo_source_path') or case_data.get('last_sync_path') or ''
    )

    mind = case_data.get('mind') if isinstance(case_data.get('mind'), dict) else {}
    if not isinstance(mind, dict):
        mind = {}
    if not mind.get('id'):
        mind['id'] = 'root'
    if not mind.get('title'):
        mind['title'] = str(case_data.get('name') or '测试场景')
    if not isinstance(mind.get('children'), list):
        mind['children'] = []
    case_data['mind'] = mind

    case_data['mind_graph'] = _normalize_mind_graph_payload(
        case_data.get('mind_graph'),
        fallback_title=str(mind.get('title') or case_data.get('name') or '测试场景'),
        fallback_root_id=str(mind.get('id') or 'root')
    )
    return case_data


def _write_case(case_data):
    case_id = case_data.get('id')
    if not case_id:
        raise ValueError('缺少案例ID')

    _normalize_cases_collection(case_data)
    case_data['mode'] = _normalize_case_mode(case_data.get('mode'), CASE_MODE_FORM)

    mind = case_data.get('mind') if isinstance(case_data.get('mind'), dict) else {}
    if not isinstance(mind, dict):
        mind = {}
    if not mind.get('id'):
        mind['id'] = 'root'
    if not mind.get('title'):
        mind['title'] = str(case_data.get('name') or '\u6d4b\u8bd5\u573a\u666f')
    if not isinstance(mind.get('children'), list):
        mind['children'] = []
    case_data['mind'] = mind
    case_data['mind_graph'] = _normalize_mind_graph_payload(
        case_data.get('mind_graph'),
        fallback_title=str(mind.get('title') or case_data.get('name') or '\u6d4b\u8bd5\u573a\u666f'),
        fallback_root_id=str(mind.get('id') or 'root')
    )

    path = _case_file(case_id)
    with open(path, 'w', encoding='utf-8') as file_obj:
        json.dump(case_data, file_obj, ensure_ascii=False, indent=2)
    return path


def _sanitize_payload(payload, existing):
    source = payload if isinstance(payload, dict) else {}
    data = dict(existing)

    repo_source_path_raw = source.get('repo_source_path') if source.get('repo_source_path') is not None else data.get('repo_source_path')
    data['repo_source_path'] = _normalize_repo_relative_path(repo_source_path_raw)
    if data.get('repo_source_path') and not str(data.get('last_sync_path') or '').strip():
        data['last_sync_path'] = data.get('repo_source_path')

    existing_mode = _normalize_case_mode(data.get('mode'), CASE_MODE_FORM)
    requested_mode = source.get('mode')
    if requested_mode is not None and _normalize_case_mode(requested_mode, existing_mode) != existing_mode:
        raise ValueError('案例创建后不支持修改创作模式')
    data['mode'] = existing_mode

    name = str(source.get('name') if source.get('name') is not None else data.get('name') or '').strip() or '未命名在线案例'
    data['name'] = name
    data['updated_at'] = _now_text()

    old_cases = data.get('cases') if isinstance(data.get('cases'), list) else []
    old_map = {str(item.get('id')): item for item in old_cases if isinstance(item, dict) and item.get('id')}

    source_cases = source.get('cases')
    normalized_cases = []

    if isinstance(source_cases, list) and source_cases:
        for idx, item in enumerate(source_cases, start=1):
            if not isinstance(item, dict):
                continue
            key = str(item.get('id') or '')
            fallback = old_map.get(key, {})
            normalized = _normalize_case_item(item, idx, fallback=fallback)
            normalized['updated_at'] = _now_text()
            normalized_cases.append(normalized)
    else:
        fallback_form = source.get('form') if isinstance(source.get('form'), dict) else None
        if fallback_form:
            normalized_cases = [_normalize_case_item(fallback_form, 1)]
        else:
            for idx, item in enumerate(old_cases, start=1):
                normalized_cases.append(_normalize_case_item(item, idx, fallback=item))

    if not normalized_cases:
        normalized_cases = [_new_case_item(1)]

    _validate_cases_required(normalized_cases)

    normalized_cases = _sort_cases_desc(normalized_cases)
    data['cases'] = normalized_cases
    data['form'] = _legacy_form_from_case_item(normalized_cases[0])

    mind = source.get('mind') if isinstance(source.get('mind'), dict) else data.get('mind', {})
    if not isinstance(mind, dict):
        mind = {}
    if not mind.get('id'):
        mind['id'] = 'root'
    if not mind.get('title'):
        mind['title'] = '测试场景'
    if not isinstance(mind.get('children'), list):
        mind['children'] = []
    data['mind'] = mind

    mind_graph_source = source.get('mind_graph') if isinstance(source.get('mind_graph'), dict) else data.get('mind_graph')
    data['mind_graph'] = _normalize_mind_graph_payload(
        mind_graph_source,
        fallback_title=str(mind.get('title') or data.get('name') or '测试场景'),
        fallback_root_id=str(mind.get('id') or 'root')
    )

    return data


def list_online_cases():
    keyword = str(request.args.get('q') or '').strip().lower()
    items = []

    for filename in os.listdir(ONLINE_CASES_DIR):
        if not filename.endswith('.json'):
            continue

        file_path = os.path.join(ONLINE_CASES_DIR, filename)
        if not os.path.isfile(file_path):
            continue

        try:
            case_data = _read_case(file_path)
        except Exception:
            continue

        if case_data.get('deleted'):
            continue

        name = str(case_data.get('name') or '未命名在线案例').strip()
        first_case = (case_data.get('cases') or [{}])[0]
        module = str(first_case.get('module') or '')
        tags = str(first_case.get('tags') or '')

        if keyword and keyword not in (name + ' ' + module + ' ' + tags).lower():
            continue

        items.append({
            'id': case_data.get('id') or filename.replace('.json', ''),
            'name': name,
            'module': module,
            'tags': tags,
            'mode': _normalize_case_mode(case_data.get('mode'), CASE_MODE_FORM),
            'case_count': len(case_data.get('cases') or []),
            'updated_at': case_data.get('updated_at') or '',
            'created_at': case_data.get('created_at') or ''
        })

    items.sort(key=lambda item: item.get('updated_at') or '', reverse=True)
    return jsonify({'success': True, 'items': items})


def load_online_case_from_repo():
    payload = request.get_json(silent=True) or {}
    raw_path = payload.get('path')

    try:
        repo_file_path, repo_relative_path, file_ext = _resolve_repo_case_path(raw_path)
    except ValueError as exc:
        return jsonify({'success': False, 'message': str(exc)}), 400

    if not os.path.exists(repo_file_path) or not os.path.isfile(repo_file_path):
        return jsonify({'success': False, 'message': '仓库文件不存在'}), 404

    try:
        repo_payload = _load_repo_payload_by_file(repo_file_path, repo_relative_path, file_ext)
    except ValueError as exc:
        return jsonify({'success': False, 'message': str(exc)}), 400

    preferred_case_id = str(payload.get('case_id') or '').strip()
    found_case_id = _find_online_case_id_by_repo_path(repo_relative_path)
    target_case_id = preferred_case_id or found_case_id

    existing_created_at = ''
    if target_case_id:
        existing_path = _case_file(target_case_id)
        if os.path.exists(existing_path):
            existing_case = _read_case(existing_path)
            existing_created_at = str(existing_case.get('created_at') or '')

    case_data = _build_online_case_from_repo_payload(
        repo_payload=repo_payload,
        relative_path=repo_relative_path,
        case_id=target_case_id,
        fallback_created_at=existing_created_at,
        sync_path=_pick_repo_sync_path(repo_relative_path)
    )

    _write_case(case_data)
    return jsonify({
        'success': True,
        'message': '已加载仓库案例（{}），可直接编辑并保存'.format(file_ext.upper()),
        'source_type': file_ext,
        'path': repo_relative_path,
        'item': case_data
    })


def create_online_case():
    payload = request.get_json(silent=True) or {}
    name = str(payload.get('name') or '').strip() or '未命名在线案例'
    mode_raw = str(payload.get('mode') or '').strip().lower()
    if mode_raw not in VALID_CASE_MODES:
        return jsonify({'success': False, 'message': '新建案例时请选择创作模式（form/mind）'}), 400

    case_id = 'oc_{}_{}'.format(datetime.now().strftime('%Y%m%d%H%M%S'), uuid.uuid4().hex[:6])
    case_data = _default_case(name=name, case_id=case_id, mode=mode_raw)
    _write_case(case_data)
    return jsonify({'success': True, 'item': case_data})


def get_online_case(case_id):
    path = _case_file(case_id)
    if not os.path.exists(path):
        return jsonify({'success': False, 'message': '案例不存在'}), 404

    case_data = _read_case(path)
    if case_data.get('deleted'):
        return jsonify({'success': False, 'message': '案例已删除'}), 404

    return jsonify({'success': True, 'item': case_data})


def update_online_case(case_id):
    path = _case_file(case_id)
    if not os.path.exists(path):
        return jsonify({'success': False, 'message': '案例不存在'}), 404

    existing = _read_case(path)
    payload = request.get_json(silent=True) or {}

    try:
        case_data = _sanitize_payload(payload=payload, existing=existing)
    except ValueError as exc:
        return jsonify({'success': False, 'message': str(exc)}), 400

    _write_case(case_data)
    return jsonify({'success': True, 'item': case_data})


def delete_online_case(case_id):
    path = _case_file(case_id)
    if not os.path.exists(path):
        return jsonify({'success': False, 'message': '案例不存在'}), 404

    existing = _read_case(path)
    existing['deleted'] = True
    existing['updated_at'] = _now_text()
    _write_case(existing)

    removed_project_ids, remove_error = _remove_execution_projects_by_online_case_id(case_id)

    result = {
        'success': True,
        'message': '删除成功',
        'removed_execution_projects': removed_project_ids,
        'removed_execution_project_count': len(removed_project_ids)
    }
    if remove_error:
        result['execution_cleanup_error'] = remove_error

    return jsonify(result)


def _split_text_lines(value):
    text = str(value or '').replace('\r\n', '\n').replace('\r', '\n').strip()
    if not text:
        return []
    return [line.strip() for line in text.split('\n') if line.strip()]


def _new_topic_node(title, children=None):
    return {
        'title': str(title or 'Node'),
        'children': list(children or [])
    }


def _build_topic_tree_from_cases(case_data):
    root = _new_topic_node(case_data.get('name') or 'Online Cases', [])
    case_items = case_data.get('cases') if isinstance(case_data.get('cases'), list) else []

    for idx, item in enumerate(case_items, start=1):
        if not isinstance(item, dict):
            continue

        case_title = str(item.get('title') or '').strip() or 'Case{}'.format(idx)
        case_children = []

        module = str(item.get('module') or '').strip()
        priority = str(item.get('priority') or '').strip()
        tags = str(item.get('tags') or '').strip()
        if module:
            case_children.append(_new_topic_node('Module: {}'.format(module)))
        if priority:
            case_children.append(_new_topic_node('Priority: {}'.format(priority)))
        if tags:
            case_children.append(_new_topic_node('Tags: {}'.format(tags)))

        for section_name, field_name in [('Precondition', 'precondition'), ('Steps', 'steps'), ('Expected', 'expected')]:
            lines = _split_text_lines(item.get(field_name))
            section_children = [_new_topic_node(line) for line in lines]
            case_children.append(_new_topic_node(section_name, section_children))

        root['children'].append(_new_topic_node(case_title, case_children))

    return root


def _build_topic_tree_from_graph(case_data):
    graph = case_data.get('mind_graph') if isinstance(case_data.get('mind_graph'), dict) else {}
    nodes = graph.get('nodes') if isinstance(graph.get('nodes'), list) else []
    edges = graph.get('edges') if isinstance(graph.get('edges'), list) else []

    node_map = {}
    for node in nodes:
        if not isinstance(node, dict):
            continue
        node_id = str(node.get('id') or '').strip()
        if not node_id:
            continue
        node_map[node_id] = node

    if len(node_map) <= 1:
        return None

    root_id = ''
    for node_id, node in node_map.items():
        if str(node.get('type') or '') == 'root':
            root_id = node_id
            break
    if not root_id and 'root' in node_map:
        root_id = 'root'
    if not root_id:
        root_id = next(iter(node_map.keys()))

    children_map = {}
    for edge in edges:
        if not isinstance(edge, dict):
            continue
        from_id = str(edge.get('from') or '').strip()
        to_id = str(edge.get('to') or '').strip()
        if not from_id or not to_id or from_id == to_id:
            continue
        if from_id not in node_map or to_id not in node_map:
            continue
        children_map.setdefault(from_id, []).append(to_id)

    def sort_children(parent_id):
        children = children_map.get(parent_id, [])
        return sorted(children, key=lambda cid: (
            float(node_map.get(cid, {}).get('y') or 0.0),
            float(node_map.get(cid, {}).get('x') or 0.0),
            str(node_map.get(cid, {}).get('title') or '')
        ))

    visited = set()

    def build_subtree(node_id, chain):
        node = node_map.get(node_id) or {}
        title = str(node.get('title') or '').strip() or 'Node'
        current = _new_topic_node(title, [])
        visited.add(node_id)
        for child_id in sort_children(node_id):
            if child_id in chain:
                continue
            current['children'].append(build_subtree(child_id, chain | {child_id}))
        return current

    root_tree = build_subtree(root_id, {root_id})

    for node_id in node_map.keys():
        if node_id in visited:
            continue
        root_tree['children'].append(build_subtree(node_id, {node_id}))

    return root_tree


def _topic_tree_to_xmind_topic_json(tree_node):
    topic_json = {
        'id': str(uuid.uuid4()),
        'class': 'topic',
        'title': str((tree_node or {}).get('title') or 'Node')
    }
    children = (tree_node or {}).get('children') if isinstance((tree_node or {}).get('children'), list) else []
    attached = [_topic_tree_to_xmind_topic_json(item) for item in children if isinstance(item, dict)]
    if attached:
        topic_json['children'] = {'attached': attached}
    return topic_json


def _export_case_to_xmind(case_data, xmind_path):
    try:
        import zipfile

        tree = _build_topic_tree_from_graph(case_data)
        if not tree:
            tree = _build_topic_tree_from_cases(case_data)

        content_json = [{
            'id': str(uuid.uuid4()),
            'class': 'sheet',
            'title': 'Online Cases',
            'rootTopic': _topic_tree_to_xmind_topic_json(tree)
        }]

        metadata_json = {
            'dataStructureVersion': '3',
            'creator': {'name': 'super_test_new', 'version': '1.0.0'},
            'layoutEngineVersion': '1'
        }

        manifest_json = {
            'file-entries': {
                'content.json': {},
                'metadata.json': {}
            }
        }

        with zipfile.ZipFile(xmind_path, 'w', compression=zipfile.ZIP_DEFLATED) as zip_file:
            zip_file.writestr('content.json', json.dumps(content_json, ensure_ascii=False))
            zip_file.writestr('metadata.json', json.dumps(metadata_json, ensure_ascii=False))
            zip_file.writestr('manifest.json', json.dumps(manifest_json, ensure_ascii=False))

        return True, ''
    except Exception as exc:
        return False, str(exc)


def _ensure_execution_project_from_online_case(xmind_path, xmind_name, case_data, xmind_relative_path):
    """??????????XMind??????????????????"""
    try:
        from services import xmind as xmind_service
    except Exception as exc:
        return False, '??????????: {}'.format(exc), ''

    case_id = str((case_data or {}).get('id') or '').strip()
    case_name = str((case_data or {}).get('name') or '').strip() or '????'

    try:
        projects = xmind_service.load_projects()
        if not isinstance(projects, list):
            projects = []

        existing = None
        for project in projects:
            if not isinstance(project, dict):
                continue
            if str(project.get('online_case_id') or '').strip() == case_id:
                existing = project
                break

        # ??????????????????
        if existing is None:
            for project in projects:
                if not isinstance(project, dict):
                    continue
                if str(project.get('source') or '') != 'online_cases':
                    continue
                project_filename = str(project.get('filename') or project.get('original_filename') or '').strip()
                if project_filename and project_filename == xmind_name:
                    existing = project
                    break

        now_iso = datetime.now().isoformat()

        if existing is not None:
            existing['name'] = case_name
            existing['updated_at'] = now_iso
            existing['filename'] = xmind_name
            existing['original_filename'] = xmind_name
            existing['source'] = 'online_cases'
            existing['online_case_id'] = case_id
            existing['repo_xmind_path'] = xmind_relative_path
            if not str(existing.get('created_at') or '').strip():
                existing['created_at'] = now_iso

            # ?????????????
            project_id = str(existing.get('id') or '').strip()
            if not project_id:
                project_id = xmind_service.generate_project_id()
                existing['id'] = project_id

            if project_id:
                project_data = xmind_service.parse_xmind_content(str(xmind_path), xmind_name)
                project_data['id'] = project_id
                project_data['name'] = case_name
                project_data['filename'] = xmind_name
                project_data['original_filename'] = xmind_name
                project_data['source'] = 'online_cases'
                project_data['online_case_id'] = case_id
                project_data['repo_xmind_path'] = xmind_relative_path
                project_data['updated_at'] = now_iso
                if not str(project_data.get('created_at') or '').strip():
                    project_data['created_at'] = now_iso
                if not xmind_service.save_project(project_id, project_data):
                    return False, '保存执行项目失败', ''

            # 清理历史重复项目：按在线案例ID或同名在线XMind去重
            deduped_projects = []
            for project in projects:
                if not isinstance(project, dict):
                    continue
                if project is existing:
                    deduped_projects.append(project)
                    continue

                same_case = bool(case_id) and str(project.get('online_case_id') or '').strip() == case_id
                same_file = (str(project.get('source') or '') == 'online_cases'
                             and str(project.get('filename') or project.get('original_filename') or '').strip() == xmind_name)
                if same_case or same_file:
                    continue

                deduped_projects.append(project)

            projects = deduped_projects

            if not xmind_service.save_projects(projects):
                return False, '????????????', ''

            return True, '', project_id

        project_data = xmind_service.parse_xmind_content(str(xmind_path), xmind_name)
        project_id = xmind_service.generate_project_id()
        project_data['id'] = project_id
        project_data['name'] = case_name
        project_data['filename'] = xmind_name
        project_data['original_filename'] = xmind_name
        project_data['source'] = 'online_cases'
        project_data['online_case_id'] = case_id
        project_data['repo_xmind_path'] = xmind_relative_path

        if not xmind_service.save_project(project_id, project_data):
            return False, '????????????', ''

        projects = [project for project in projects if isinstance(project, dict)
                    and not ((bool(case_id) and str(project.get('online_case_id') or '').strip() == case_id)
                             or (str(project.get('source') or '') == 'online_cases'
                                 and str(project.get('filename') or project.get('original_filename') or '').strip() == xmind_name))]

        projects.append({
            'id': project_id,
            'name': project_data.get('name') or case_name,
            'description': project_data.get('description', ''),
            'created_at': project_data.get('created_at') or now_iso,
            'updated_at': project_data.get('updated_at') or now_iso,
            'original_filename': xmind_name,
            'filename': xmind_name,
            'source': 'online_cases',
            'online_case_id': case_id,
            'repo_xmind_path': xmind_relative_path
        })

        if not xmind_service.save_projects(projects):
            return False, '????????????', ''

        return True, '', project_id
    except Exception as exc:
        return False, str(exc), ''



def _remove_execution_projects_by_online_case_id(case_id):
    """删除在线案例后，同步清理案例执行项目列表中的关联项目。"""
    target_id = str(case_id or '').strip()
    if not target_id:
        return [], ''

    try:
        from services import xmind as xmind_service
    except Exception as exc:
        return [], '加载执行服务失败: {}'.format(exc)

    try:
        projects = xmind_service.load_projects()
        if not isinstance(projects, list):
            projects = []

        kept = []
        removed_ids = []
        for project in projects:
            if not isinstance(project, dict):
                continue
            project_case_id = str(project.get('online_case_id') or '').strip()
            if project_case_id == target_id:
                project_id = str(project.get('id') or '').strip()
                if project_id:
                    removed_ids.append(project_id)
                    try:
                        project_file = xmind_service.PROJECTS_DIR / '{}.json'.format(project_id)
                        if project_file.exists():
                            project_file.unlink()
                    except Exception:
                        pass
                continue
            kept.append(project)

        if len(kept) != len(projects):
            if not xmind_service.save_projects(kept):
                return removed_ids, '保存执行项目列表失败'

        return removed_ids, ''
    except Exception as exc:
        return [], str(exc)

def sync_online_case_to_repo(case_id):
    path = _case_file(case_id)
    if not os.path.exists(path):
        return jsonify({'success': False, 'message': '案例不存在'}), 404

    case_data = _read_case(path)
    if case_data.get('deleted'):
        return jsonify({'success': False, 'message': '案例已删除'}), 400

    folder = ''
    target_name = ''
    target_path = ''

    last_sync_path = str(case_data.get('last_sync_path') or case_data.get('repo_source_path') or '').strip().replace('\\', '/')
    reused = False
    if last_sync_path:
        normalized = last_sync_path.lstrip('/').replace('\\', '/')
        if normalized.lower().endswith('.json'):
            candidate = os.path.normpath(os.path.join(CASE_REPO_ROOT, normalized))
            repo_root = os.path.normpath(CASE_REPO_ROOT)
            try:
                is_inside = os.path.commonpath([candidate, repo_root]) == repo_root
            except Exception:
                is_inside = False
            if is_inside:
                folder = os.path.dirname(candidate)
                os.makedirs(folder, exist_ok=True)
                target_path = candidate
                target_name = os.path.basename(candidate)
                reused = True

    if not reused:
        date_dir = datetime.now().strftime('%Y-%m-%d')
        folder = os.path.join(CASE_REPO_ROOT, '在线案例', date_dir)
        os.makedirs(folder, exist_ok=True)

        base_name = _safe_filename(case_data.get('name'))
        target_name = base_name + '.json'
        target_path = os.path.join(folder, target_name)
        if os.path.exists(target_path):
            can_overwrite = False
            try:
                existing_payload = _read_json_file(target_path, {})
                existing_meta = existing_payload.get('meta') if isinstance(existing_payload, dict) else {}
                existing_id = str((existing_meta or {}).get('id') or existing_payload.get('id') or '').strip()
                can_overwrite = (existing_id == str(case_data.get('id') or '').strip())
            except Exception:
                can_overwrite = False
            if not can_overwrite:
                target_name = '{}_{}.json'.format(base_name, case_data.get('id'))
                target_path = os.path.join(folder, target_name)

    relative_dir = os.path.relpath(folder, CASE_REPO_ROOT).replace('\\', '/')
    if relative_dir in ('.', ''):
        relative_dir = '在线案例'
    repo_source_path = _normalize_repo_relative_path(case_data.get('repo_source_path') or case_data.get('last_sync_path') or '')
    payload = {
        'meta': {
            'id': case_data.get('id'),
            'name': case_data.get('name'),
            'created_at': case_data.get('created_at'),
            'updated_at': case_data.get('updated_at'),
            'mode': case_data.get('mode'),
            'repo_source_path': repo_source_path,
            'source': 'online_cases'
        },
        'mode': case_data.get('mode'),
        'cases': case_data.get('cases') or [],
        'form': case_data.get('form') or {},
        'mind': case_data.get('mind') or {},
        'mind_graph': case_data.get('mind_graph') or {}
    }

    with open(target_path, 'w', encoding='utf-8') as file_obj:
        json.dump(payload, file_obj, ensure_ascii=False, indent=2)

    xlsx_relative_path = ''
    try:
        # 同步导出 XLSX，便于案例仓库直接提供表格下载
        xlsx_name = os.path.splitext(target_name)[0] + '.xlsx'
        xlsx_path = os.path.join(folder, xlsx_name)
        workbook = Workbook()
        worksheet = workbook.active
        worksheet.title = '测试案例'
        worksheet.append(['案例标题', '模块', '优先级', '标签', '前置条件', '操作步骤', '预期结果', '创建时间', '更新时间'])

        for case_item in (case_data.get('cases') or []):
            if not isinstance(case_item, dict):
                continue
            worksheet.append([
                str(case_item.get('title') or ''),
                str(case_item.get('module') or ''),
                str(case_item.get('priority') or ''),
                str(case_item.get('tags') or ''),
                str(case_item.get('precondition') or ''),
                str(case_item.get('steps') or ''),
                str(case_item.get('expected') or ''),
                str(case_item.get('created_at') or ''),
                str(case_item.get('updated_at') or '')
            ])

        workbook.save(xlsx_path)
        xlsx_relative_path = '{}/{}'.format(relative_dir, xlsx_name).replace('\\', '/')
    except Exception:
        xlsx_relative_path = ''

    xmind_relative_path = ''
    xmind_export_error = ''
    execution_project_id = ''
    execution_sync_error = ''
    try:
        xmind_name = os.path.splitext(target_name)[0] + '.xmind'
        xmind_path = os.path.join(folder, xmind_name)
        ok, errmsg = _export_case_to_xmind(case_data, xmind_path)
        if ok:
            xmind_relative_path = '{}/{}'.format(relative_dir, xmind_name).replace('\\', '/')
            linked_ok, linked_err, linked_project_id = _ensure_execution_project_from_online_case(
                xmind_path=xmind_path,
                xmind_name=xmind_name,
                case_data=case_data,
                xmind_relative_path=xmind_relative_path
            )
            if linked_ok:
                execution_project_id = linked_project_id
            else:
                execution_sync_error = linked_err
        else:
            xmind_export_error = errmsg
    except Exception as exc:
        xmind_export_error = str(exc)

    relative_path = '{}/{}'.format(relative_dir, target_name).replace('\\', '/')
    case_data['repo_source_path'] = _normalize_repo_relative_path(case_data.get('repo_source_path') or relative_path)
    case_data['last_sync_path'] = relative_path
    case_data['updated_at'] = _now_text()
    _write_case(case_data)

    result = {
        'success': True,
        'message': '已同步到案例仓库',
        'path': relative_path,
        'item': case_data
    }
    if xlsx_relative_path:
        result['xlsx_path'] = xlsx_relative_path
    if xmind_relative_path:
        result['xmind_path'] = xmind_relative_path
    if xmind_export_error:
        result['xmind_error'] = xmind_export_error
    if execution_project_id:
        result['execution_project_id'] = execution_project_id
    if execution_sync_error:
        result['execution_sync_error'] = execution_sync_error

    return jsonify(result)


def save_online_case_to_repo(case_id):
    """仓库保存语义接口：当前复用在线案例同步逻辑。"""
    return sync_online_case_to_repo(case_id)


