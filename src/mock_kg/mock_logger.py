# -*- coding: utf-8 -*-
"""通用挡板日志模块"""
import json
import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

LOG_DIR = os.path.join(os.path.dirname(__file__), 'logs')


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


def log_call(name, endpoint, summary=''):
    """记录挡板调用"""
    entry = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'type': 'call',
        'endpoint': endpoint,
        'response': str(summary)[:500],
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
            entry['response'] = str(response_text)[:500]
            break
    logs = logs[-500:]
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
    logs = logs[-500:]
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
    if log_type:
        logs = [l for l in logs if l.get('type') == log_type]
    logs.reverse()
    return logs[:limit]
