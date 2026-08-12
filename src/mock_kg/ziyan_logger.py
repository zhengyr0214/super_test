# -*- coding: utf-8 -*-
"""自研挡板调用及修改日志模块"""
import json
import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

LOG_FILE = os.path.join(os.path.dirname(__file__), 'ziyan_logs.json')


def _read_logs():
    """读取所有日志"""
    if not os.path.exists(LOG_FILE):
        return []
    try:
        with open(LOG_FILE, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []


def _write_logs(logs):
    """写入日志，最多保留 500 条"""
    logs = logs[-500:]
    with open(LOG_FILE, 'w', encoding='utf-8') as f:
        json.dump(logs, f, ensure_ascii=False, indent=2)


def log_modification(key, old_value, new_value):
    """记录挡板状态修改"""
    entry = {
        'id': _get_next_id(),
        'type': 'modification',
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'field': key,
        'old_value': str(old_value),
        'new_value': str(new_value),
    }
    logs = _read_logs()
    logs.append(entry)
    _write_logs(logs)
    logger.info('挡板修改记录: %s %s -> %s', key, old_value, new_value)


def log_call(endpoint, response_data='', duration_ms=0):
    """记录挡板调用"""
    entry = {
        'id': _get_next_id(),
        'type': 'call',
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'endpoint': endpoint,
        'response': str(response_data)[:500],
    }
    logs = _read_logs()
    logs.append(entry)
    _write_logs(logs)
    logger.info('挡板调用记录: %s', endpoint)


def get_logs(limit=50, log_type=None):
    """获取日志列表"""
    logs = _read_logs()
    if log_type:
        logs = [l for l in logs if l.get('type') == log_type]
    # 倒序返回，最新的在前
    logs.reverse()
    return logs[:limit]


def _get_next_id():
    logs = _read_logs()
    if not logs:
        return 1
    return max(l.get('id', 0) for l in logs) + 1
