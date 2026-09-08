# -*- coding: utf-8 -*-
"""通用挡板日志模块"""
import json
import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

LOG_DIR = os.path.join(os.path.dirname(__file__), 'logs')
LOG_MAX_ENTRIES = 2000
LOG_RESPONSE_MAX_LEN = 2000
LOG_REQUEST_MAX_LEN = 2000


HIDDEN_GLOBAL_CALL_ENDPOINTS = {'/ysrpa_auth', '/ysrpa/auth'}

HIDDEN_CONFIG_CALL_ENDPOINTS = {
    'sz': {'/shouzhan'},
    'zj': {'/rpays_zhejiang'},
    'js': {'/rpays_jiangsu'},
    'ql': {'/qlyh'},
    'jc': {'/jcyh'},
    'qx': {'/rpa_qxy'},
    'ya': {'/ysrpa_auth', '/ysrpa/auth'},
}

LEGACY_ENDPOINT_ALIASES = {
    'sz': {
        '/tax/apply/order/new': '/tax/apply/order',
        '/tax/auth/submit/new': '/tax/auth/submit',
        '/tax/auth/sendMobileCode/new': '/tax/auth/sendMobileCode',
        '/tax/auth/codeSubmit/new': '/tax/auth/codeSubmit',
        '/tax/auth/query/new': '/tax/auth/query',
    },
    'qx': {
        '/qxy/submitValidCode': '/api/tax/auth/submitValidCode_qxy',
        '/qxy/login': '/api/tax/auth/login_qxy',
    },
    'jc': {
        '/jcyh/authinvoke': '/zbx/taxAuth/authInvoke',
    },
    'ya': {
        '/ysrpa/auth': '/ysrpa_auth',
    },
}


def _normalize_endpoint(name, endpoint):
    endpoint_text = str(endpoint or '')
    return LEGACY_ENDPOINT_ALIASES.get(str(name or ''), {}).get(endpoint_text, endpoint_text)


def _is_hidden_call(name, entry):
    if entry.get('type') != 'call':
        return False
    endpoint = str(entry.get('endpoint') or '')
    if endpoint in HIDDEN_GLOBAL_CALL_ENDPOINTS:
        return True
    return endpoint in HIDDEN_CONFIG_CALL_ENDPOINTS.get(str(name or ''), set())


def _get_log_file(name):
    os.makedirs(LOG_DIR, exist_ok=True)
    return os.path.join(LOG_DIR, f'{name}_logs.json')


def log_change(name, key, old_value, new_value):
    """记录挡板状态修改"""
    entry = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'type': 'modification',
        'field': key,
        'old_value': str(old_value),
        'new_value': str(new_value),
    }
    _append_entry(name, entry)


def log_call(name, endpoint, summary='', request_summary=''):
    """记录挡板调用"""
    normalized_endpoint = _normalize_endpoint(name, endpoint)
    entry = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'type': 'call',
        'endpoint': normalized_endpoint,
        'request': str(request_summary)[:LOG_REQUEST_MAX_LEN],
        'response': str(summary)[:LOG_RESPONSE_MAX_LEN],
    }
    _append_entry(name, entry)


def update_last_call_response(name, response_text):
    """更新最近一条调用记录的响应内容"""
    log_file = _get_log_file(name)
    if not os.path.exists(log_file):
        return
    try:
        with open(log_file, 'r', encoding='utf-8') as f:
            logs = json.load(f)
    except Exception:
        return
    if not isinstance(logs, list) or not logs:
        return
    # 倒序找最后一条 call 类型
    for entry in reversed(logs):
        if entry.get('type') == 'call':
            entry['response'] = str(response_text)[:LOG_RESPONSE_MAX_LEN]
            break
    logs = logs[-LOG_MAX_ENTRIES:]
    with open(log_file, 'w', encoding='utf-8') as f:
        json.dump(logs, f, ensure_ascii=False, indent=2)


def _append_entry(name, entry):
    log_file = _get_log_file(name)
    logs = []
    if os.path.exists(log_file):
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                logs = json.load(f)
        except Exception:
            logs = []
    if not isinstance(logs, list):
        logs = []
    entry['id'] = len(logs) + 1
    logs.append(entry)
    logs = logs[-LOG_MAX_ENTRIES:]
    with open(log_file, 'w', encoding='utf-8') as f:
        json.dump(logs, f, ensure_ascii=False, indent=2)


def get_logs(name, limit=50, log_type=None):
    """获取日志列表"""
    log_file = _get_log_file(name)
    if not os.path.exists(log_file):
        return []
    try:
        with open(log_file, 'r', encoding='utf-8') as f:
            logs = json.load(f)
    except Exception:
        return []
    if not isinstance(logs, list):
        return []

    processed = []
    for item in logs:
        if not isinstance(item, dict):
            continue
        entry = dict(item)
        if entry.get('type') == 'call':
            entry['endpoint'] = _normalize_endpoint(name, entry.get('endpoint'))
            if _is_hidden_call(name, entry):
                continue
        processed.append(entry)

    logs = processed
    if log_type:
        logs = [l for l in logs if l.get('type') == log_type]
    logs.reverse()
    return logs[:limit]
