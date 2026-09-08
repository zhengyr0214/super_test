"""
Flask测试执行服务入口文件
提供测试执行、健康检查、日志查看的API接口
"""
# -*- coding: utf-8 -*-

from flask import request, render_template

from config.config import Config
from utils.response import success_response, error_response
import importlib
import time
import json
import os
import re
import sys
import unittest
import logging
from io import StringIO
from datetime import datetime
from config.logging_config import setup_logging

# 在程序最开始配置日志
setup_logging(
    log_level=logging.DEBUG,
    log_dir="logs",
    console_output=True,
    file_output=True
)

logger = logging.getLogger(__name__)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEST_CASE_DIR = os.path.join(BASE_DIR, 'file', 'test_case')
DEFAULT_RESULTS_DIR = os.path.join(BASE_DIR, 'test_results')


def _resolve_results_dir():
    cfg_dir = str(getattr(Config, 'TEST_RESULTS_DIR', '') or '').strip()
    if cfg_dir:
        try:
            os.makedirs(cfg_dir, exist_ok=True)
            return cfg_dir
        except Exception as exc:
            logger.warning('创建配置日志目录失败，回退本地目录: %s', exc)
    os.makedirs(DEFAULT_RESULTS_DIR, exist_ok=True)
    return DEFAULT_RESULTS_DIR


def _result_file_path():
    return os.path.join(_resolve_results_dir(), "自动化执行结果.json")


def _ensure_result_file():
    result_file = _result_file_path()
    if not os.path.isfile(result_file):
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump([], f, ensure_ascii=False)
    return result_file


def _append_result(test_result):
    result_file = _ensure_result_file()
    with open(result_file, 'r', encoding='utf-8') as f:
        try:
            data = json.load(f)
            if not isinstance(data, list):
                data = []
        except json.JSONDecodeError:
            data = []

    data.append(test_result)

    with open(result_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def _normalize_result(raw_result, default_title):
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    if isinstance(raw_result, dict):
        result = dict(raw_result)
    else:
        ok = bool(raw_result)
        result = {
            'success': 'true' if ok else 'false',
            'message': '通过' if ok else '不通过',
            'duanyan': str(raw_result),
        }

    success_text = str(result.get('success', '')).strip().lower()
    if success_text not in ('true', 'false'):
        result['success'] = 'true' if success_text in ('1', 'yes', 'ok', '通过') else 'false'

    result.setdefault('title', default_title)
    result.setdefault('duanyan', '')
    result.setdefault('oktime', '0.00')
    result.setdefault('datetime', now)
    result.setdefault('message', '通过' if str(result.get('success')).lower() == 'true' else '不通过')
    return result


def _run_unittest_fallback(test_module, title):
    start_time = time.time()
    suite = unittest.defaultTestLoader.loadTestsFromModule(test_module)
    stream = StringIO()
    runner = unittest.TextTestRunner(stream=stream, verbosity=1)
    run_result = runner.run(suite)
    elapsed = time.time() - start_time

    failure_msgs = []
    for case, trace in (run_result.failures + run_result.errors):
        case_name = str(case)
        trace_msg = str(trace or '').strip().split('\n')[-1]
        failure_msgs.append(f"{case_name}: {trace_msg}")

    detail = '；'.join(failure_msgs[:3]) if failure_msgs else stream.getvalue().strip()
    if not detail:
        detail = '执行完成'

    return {
        'title': title,
        'duanyan': detail,
        'success': 'true' if run_result.wasSuccessful() else 'false',
        'oktime': f"{elapsed:.2f}",
        'datetime': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'message': '通过' if run_result.wasSuccessful() else '不通过'
    }




def _module_file_path(test_case_path):
    parts = [p for p in str(test_case_path or '').split('.') if p]
    if not parts:
        return ''
    rel_path = os.path.join(*parts) + '.py'
    return os.path.join(BASE_DIR, rel_path)


def _sanitize_python_script_text(text):
    source = str(text or '').replace('\ufeff', '').strip()
    source = re.sub(r'^```[a-zA-Z0-9_-]*\s*', '', source)
    source = re.sub(r'\s*```$', '', source)
    lines = []
    for line in source.splitlines():
        if line.strip() == '```':
            continue
        lines.append(line)
    cleaned = '\n'.join(lines).strip() + '\n'
    return cleaned


def _try_repair_script_syntax(test_case_path):
    script_path = _module_file_path(test_case_path)
    if not script_path or not os.path.isfile(script_path):
        return False
    try:
        with open(script_path, 'r', encoding='utf-8') as f:
            raw = f.read()
        cleaned = _sanitize_python_script_text(raw)
        if cleaned == raw:
            return False
        compile(cleaned, script_path, 'exec')
        with open(script_path, 'w', encoding='utf-8') as f:
            f.write(cleaned)
        logger.warning('检测到脚本语法包装，已自动修复: %s', script_path)
        return True
    except Exception as exc:
        logger.error('自动修复脚本失败(%s): %s', script_path, exc)
        return False


def _load_script_profile_by_module(test_case_path):
    script_path = _module_file_path(test_case_path)
    profile = {
        'script_path': script_path,
        'is_template': False,
        'has_run_entry': False,
        'has_http_request': False,
        'reason': ''
    }
    if not script_path or not os.path.isfile(script_path):
        profile['reason'] = '脚本文件不存在'
        return profile

    try:
        with open(script_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except Exception as exc:
        profile['reason'] = f'读取脚本失败: {exc}'
        return profile

    lowered = content.lower()
    has_template_tag = 'agent_template_script' in lowered or '自动生成兜底脚本' in content
    has_placeholder_case = 'test_generated_cases' in lowered or 'case_specs' in lowered
    has_http_request = bool(re.search(r'(requests|self\.session|session)\.(get|post|put|delete|request)\s*\(', lowered))
    has_run_entry = bool(re.search(r'def\s+run_[\w]+_test\s*\(', content))

    profile['has_run_entry'] = has_run_entry
    profile['has_http_request'] = has_http_request

    is_agent_module = str(test_case_path or '').split('.')[-1].startswith('agent_')
    is_template = has_template_tag or (has_placeholder_case and not has_http_request)
    if is_agent_module and ((not has_http_request) or (not has_run_entry)):
        is_template = True
    profile['is_template'] = is_template
    if is_template:
        if is_agent_module and (not has_run_entry):
            profile['reason'] = '脚本缺少 run_xxx_test 入口函数'
        elif is_agent_module and (not has_http_request):
            profile['reason'] = '脚本未包含真实HTTP请求断言'
        else:
            profile['reason'] = '模板脚本（需补齐接口地址/请求逻辑）'
    return profile

def get_robothtml():
    return render_template('robot.html')


def list_robot_scripts():
    """返回自动化脚本列表（包含Agent生成脚本）"""
    try:
        if not os.path.isdir(TEST_CASE_DIR):
            return success_response(data=[], message='脚本目录不存在')

        scripts = []
        for filename in os.listdir(TEST_CASE_DIR):
            if not filename.endswith('_test.py'):
                continue
            path = os.path.join(TEST_CASE_DIR, filename)
            if not os.path.isfile(path):
                continue

            stem = os.path.splitext(filename)[0]
            test_type = stem[:-5] if stem.endswith('_test') else stem
            stat = os.stat(path)
            module_path = f"file.test_case.{stem}"
            profile = _load_script_profile_by_module(module_path)
            scripts.append({
                'filename': filename,
                'display_name': stem,
                'test_type': test_type,
                'test_case_path': module_path,
                'is_agent': stem.startswith('agent_'),
                'is_template': bool(profile.get('is_template')),
                'can_execute': not bool(profile.get('is_template')),
                'script_note': str(profile.get('reason') or ''),
                'updated_at': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
            })

        scripts.sort(key=lambda x: x.get('updated_at', ''), reverse=True)
        return success_response(data=scripts, message='脚本列表获取成功')
    except Exception as e:
        logger.error('获取自动化脚本列表失败: %s', e)
        return error_response(message=f'获取自动化脚本列表失败: {e}')


def run_robot():
    """执行测试脚本接口：优先调用 run_xxx_test，缺失时回退 unittest 执行"""
    logger.info("自动化程序运行-开始处理")
    try:
        req_data = request.get_json(silent=True) or {}
        test_type = str(req_data.get('test_type') or '').strip()
        test_case_path = str(req_data.get('test_case_path') or '').strip()

        if not test_case_path:
            if not test_type:
                return error_response(message="测试类型不能为空")
            test_case_path = f"file.test_case.{test_type}_test"
        if not test_type:
            module_name = test_case_path.split('.')[-1]
            test_type = module_name[:-5] if module_name.endswith('_test') else module_name
        script_profile = _load_script_profile_by_module(test_case_path)
        if script_profile.get('is_template'):
            reason = script_profile.get('reason') or '模板脚本'
            return error_response(message=f"该脚本当前不可直接执行：{reason}", status_code=400)

        try:
            test_module = importlib.import_module(test_case_path)
            test_module = importlib.reload(test_module)
        except SyntaxError:
            repaired = _try_repair_script_syntax(test_case_path)
            if repaired:
                importlib.invalidate_caches()
                if test_case_path in sys.modules:
                    del sys.modules[test_case_path]
                try:
                    test_module = importlib.import_module(test_case_path)
                    test_module = importlib.reload(test_module)
                except Exception as retry_exc:
                    return error_response(message=f"程序出错了：{retry_exc}")
            else:
                return error_response(message=f"程序出错了：脚本语法错误，请检查 {test_case_path}")
        except ImportError:
            return error_response(message=f"未找到测试模块: {test_case_path}")

        logger.info("开始执行测试: test_type=%s, module=%s", test_type, test_case_path)

        run_func_name = f"run_{test_type}_test" if test_type else ''
        if run_func_name and hasattr(test_module, run_func_name) and callable(getattr(test_module, run_func_name)):
            raw_result = getattr(test_module, run_func_name)()
            test_result = _normalize_result(raw_result, test_type)
        else:
            display_title = getattr(test_module, 'name', None) or test_type or test_case_path
            test_result = _run_unittest_fallback(test_module, display_title)

        _append_result(test_result)
        logger.info("自动化程序运行-处理完成！响应报文如下：%s", test_result)
        return test_result
    except Exception as e:
        logger.error("自动化程序运行-捕获异常！异常原因为：%s", e)
        return error_response(message=f"程序出错了：{e}")


def get_robotlogs():
    """获取自动化执行日志"""
    logger.info("自动化程序运行日志-开始处理")
    file_path = _result_file_path()
    try:
        if not os.path.isfile(file_path):
            return success_response(data=[], message="暂无日志")

        with open(file_path, 'r', encoding='utf-8') as f:
            logs = json.load(f)
        if not isinstance(logs, list):
            logs = []

        response = success_response(data=logs, message="日志获取成功")
        logger.info("自动化程序运行日志-处理完成！日志条数：%s", len(logs))
        return response
    except Exception as e:
        logger.error("自动化程序运行日志-捕获异常！异常原因为：%s", e)
        return error_response(message=f"程序出错了：{e}")

