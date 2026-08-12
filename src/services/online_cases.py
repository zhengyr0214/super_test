# -*- coding: utf-8 -*-
from flask import request, jsonify
import os
import json
import uuid
import re
from datetime import datetime
from openpyxl import Workbook

from services.anli import UPLOAD_FOLDER as CASE_REPO_ROOT

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ONLINE_CASES_DIR = os.path.join(PROJECT_ROOT, 'src', 'test_tool_data', 'online_cases')
os.makedirs(ONLINE_CASES_DIR, exist_ok=True)

CASE_MODE_FORM = 'form'
CASE_MODE_MIND = 'mind'
VALID_CASE_MODES = {CASE_MODE_FORM, CASE_MODE_MIND}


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

    if isinstance(raw_steps, list):
        lines = []
        for item in raw_steps:
            if not isinstance(item, dict):
                continue
            action = str(item.get('action') or '').strip()
            expected = str(item.get('expected') or '').strip()
            if action and expected:
                lines.append('{} => {}'.format(action, expected))
            elif action:
                lines.append(action)
            elif expected:
                lines.append(expected)
        return '\n'.join(lines).strip()

    return ''


def _normalize_case_item(raw, index=1, fallback=None):
    source = raw if isinstance(raw, dict) else {}
    old = fallback if isinstance(fallback, dict) else {}
    now = _now_text()

    steps_text = _normalize_steps(source.get('steps'))
    if not steps_text and source.get('steps_text') is not None:
        steps_text = str(source.get('steps_text') or '').strip()

    return {
        'id': str(source.get('id') or old.get('id') or 'fc_{}'.format(uuid.uuid4().hex[:8])),
        'title': str(source.get('title') or old.get('title') or '案例{}'.format(index)).strip() or '案例{}'.format(index),
        'module': str(source.get('module') if 'module' in source else old.get('module', '')).strip(),
        'priority': str(source.get('priority') if 'priority' in source else old.get('priority', 'P2')).strip() or 'P2',
        'tags': str(source.get('tags') if 'tags' in source else old.get('tags', '')).strip(),
        'precondition': str(source.get('precondition') if 'precondition' in source else old.get('precondition', '')).strip(),
        'expected': str(source.get('expected') if 'expected' in source else old.get('expected', '')).strip(),
        'steps': steps_text if steps_text or 'steps' in source or 'steps_text' in source else str(old.get('steps') or '').strip(),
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

        x = max(40.0, min(7960.0, x))
        y = max(40.0, min(4960.0, y))

        nodes.append({
            'id': node_id,
            'title': title,
            'type': node_type,
            'x': x,
            'y': y,
        })
        seen.add(node_id)

    root = None
    for node in nodes:
        if node.get('type') == 'root':
            root = node
            break
    if root is None:
        for node in nodes:
            if node.get('id') == 'root':
                root = node
                node['type'] = 'root'
                break
    if root is None:
        root = {
            'id': str(fallback_root_id or 'root'),
            'title': str(fallback_title or '测试场景'),
            'type': 'root',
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
    return jsonify({'success': True, 'message': '删除成功'})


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

            # ?????????????
            project_id = str(existing.get('id') or '').strip()
            if project_id:
                loaded = xmind_service.load_project(project_id)
                if loaded is None:
                    project_data = xmind_service.parse_xmind_content(str(xmind_path), xmind_name)
                    project_data['id'] = project_id
                    project_data['name'] = case_name
                    project_data['filename'] = xmind_name
                    project_data['original_filename'] = xmind_name
                    project_data['source'] = 'online_cases'
                    project_data['online_case_id'] = case_id
                    project_data['repo_xmind_path'] = xmind_relative_path
                    project_data['updated_at'] = now_iso
                    if not xmind_service.save_project(project_id, project_data):
                        return False, '??????????', ''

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


def sync_online_case_to_repo(case_id):
    path = _case_file(case_id)
    if not os.path.exists(path):
        return jsonify({'success': False, 'message': '案例不存在'}), 404

    case_data = _read_case(path)
    if case_data.get('deleted'):
        return jsonify({'success': False, 'message': '案例已删除'}), 400

    date_dir = datetime.now().strftime('%Y-%m-%d')
    folder = os.path.join(CASE_REPO_ROOT, '在线案例', date_dir)
    os.makedirs(folder, exist_ok=True)

    base_name = _safe_filename(case_data.get('name'))
    target_name = base_name + '.json'
    target_path = os.path.join(folder, target_name)
    if os.path.exists(target_path):
        target_name = '{}_{}.json'.format(base_name, case_data.get('id'))
        target_path = os.path.join(folder, target_name)

    payload = {
        'meta': {
            'id': case_data.get('id'),
            'name': case_data.get('name'),
            'created_at': case_data.get('created_at'),
            'updated_at': case_data.get('updated_at'),
            'mode': case_data.get('mode'),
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
        xlsx_relative_path = '在线案例/{}/{}'.format(date_dir, xlsx_name).replace('\\', '/')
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
            xmind_relative_path = '\u5728\u7ebf\u6848\u4f8b/{}/{}'.format(date_dir, xmind_name).replace('\\', '/')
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

    relative_path = '在线案例/{}/{}'.format(date_dir, target_name).replace('\\', '/')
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

