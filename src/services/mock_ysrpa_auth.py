# -*- coding: utf-8 -*-
from time import sleep

from flask import Flask, request, render_template, jsonify, after_this_request
import xml.etree.ElementTree as ET
import json
from mock_kg.ysrpa_auth import get_auth_kaig, normalize_area_code
import logging
import time
import threading
from config.logging_config import setup_logging

# 在程序最开始配置日志
setup_logging(
    log_level=logging.DEBUG,
    log_dir="logs",
    console_output=True,
    file_output=True
)

logger = logging.getLogger(__name__)

import datetime
import random
import time
import uuid
import re


SESSION_TTL_SECONDS = 2 * 60 * 60
_YSHD_SESSION_MAP = {}
_YSHD_SESSION_LOCK = threading.RLock()


def generate_serial_number(prefix="YSHDMOCK"):
    """
    生成随机的流水号，格式：前缀 + 年月日时分秒 + 随机数
    参数:
        prefix (str): 流水号前缀，默认为"YSHDMOCK"
    返回:
        str: 生成的流水号
    """
    # 获取当前时间
    current_time = datetime.datetime.now()
    # 格式化到微秒，提升并发下唯一性
    time_str = current_time.strftime("%Y%m%d%H%M%S%f")
    random_num = random.randint(100000, 999999)
    unique_suffix = uuid.uuid4().hex[:6]
    serial_number = f"{prefix}{time_str}{random_num}{unique_suffix}"
    return serial_number


def _cleanup_session_cache(now_ts=None):
    now_value = now_ts if now_ts is not None else time.time()
    expire_before = now_value - SESSION_TTL_SECONDS
    for key, payload in list(_YSHD_SESSION_MAP.items()):
        if float((payload or {}).get('updated_at') or 0) < expire_before:
            _YSHD_SESSION_MAP.pop(key, None)


def _bind_lsh_area(yshd_lsh, area):
    lsh = str(yshd_lsh or '').strip()
    if not lsh:
        return
    area_value = _normalize_area(area)
    now_ts = time.time()
    with _YSHD_SESSION_LOCK:
        _cleanup_session_cache(now_ts)
        _YSHD_SESSION_MAP[lsh] = {
            'area': area_value,
            'updated_at': now_ts,
        }


def _get_area_by_lsh(yshd_lsh):
    lsh = str(yshd_lsh or '').strip()
    if not lsh:
        return ''
    now_ts = time.time()
    with _YSHD_SESSION_LOCK:
        _cleanup_session_cache(now_ts)
        payload = _YSHD_SESSION_MAP.get(lsh)
        if not isinstance(payload, dict):
            return ''
        payload['updated_at'] = now_ts
        return str(payload.get('area') or '').strip()


def _normalize_area(area):
    return normalize_area_code(area)


def _force_response_yshd_lsh(response, yshd_lsh):
    """
    统一覆盖响应中的 yshd_lsh，避免挡板自定义响应里出现固定流水号。
    约定返回字符串，保持原接口返回类型不变。
    """
    target_lsh = str(yshd_lsh or '').strip()
    if not target_lsh:
        return response

    if isinstance(response, dict):
        payload = dict(response)
        payload['yshd_lsh'] = target_lsh
        return json.dumps(payload, ensure_ascii=False)

    response_text = str(response or '')
    stripped = response_text.strip()
    if not stripped:
        return json.dumps({'yshd_lsh': target_lsh}, ensure_ascii=False)

    try:
        payload = json.loads(stripped)
        if isinstance(payload, dict):
            payload['yshd_lsh'] = target_lsh
            return json.dumps(payload, ensure_ascii=False)
    except Exception:
        pass

    double_quote_pattern = r'("yshd_lsh"\s*:\s*")([^"]*)(")'
    if re.search(double_quote_pattern, response_text):
        return re.sub(double_quote_pattern, rf'\g<1>{target_lsh}\g<3>', response_text, count=1)

    single_quote_pattern = r"('yshd_lsh'\s*:\s*')([^']*)(')"
    if re.search(single_quote_pattern, response_text):
        return re.sub(single_quote_pattern, rf"\g<1>{target_lsh}\g<3>", response_text, count=1)

    if stripped.startswith('{') and stripped.endswith('}'):
        body = stripped[:-1].rstrip()
        if body.endswith('{'):
            return body + f'"yshd_lsh":"{target_lsh}"' + '}'
        return body + f',"yshd_lsh":"{target_lsh}"' + '}'

    logger.warning("YSRPA-提交要素-自定义响应非JSON且无 yshd_lsh 字段，无法覆盖，保持原样返回")
    return response_text


def _extract_yshd_lsh(request_data):
    lsh = ''
    if isinstance(request_data, dict):
        lsh = request_data.get('yshd_lsh') or request_data.get('yshdlsh')
    if not lsh:
        lsh = request.headers.get('X-Yshd-Lsh') or request.args.get('yshd_lsh')
    return str(lsh or '').strip()


def _extract_area(request_data, yshd_lsh=''):
    area = ''
    if isinstance(request_data, dict):
        area = request_data.get('area') or request_data.get('province') or request_data.get('region')
    if not area:
        area = request.headers.get('X-Area') or request.args.get('area')

    if area:
        area_value = _normalize_area(area)
        if yshd_lsh:
            _bind_lsh_area(yshd_lsh, area_value)
        return area_value

    if yshd_lsh:
        bound_area = _get_area_by_lsh(yshd_lsh)
        if bound_area:
            return bound_area

    return _normalize_area('default')


def ysrpa_submit():
    logger.info("YSRPA-提交要素-开始处理请求")
    try:
        request_data = request.get_json() or {}
        logger.debug("YSRPA-提交要素-接收入参：%s", request_data)
        yshd_lsh = generate_serial_number()
        area = _extract_area(request_data, yshd_lsh)
        _bind_lsh_area(yshd_lsh, area)
        logger.info("YSRPA-提交要素-地区识别：%s, yshd_lsh：%s", area, yshd_lsh)
        response_data_pass = f'{{"code": 0,"error_message": "","message": "成功","rt": "6.66","yshd_lsh": "{yshd_lsh}"}}'
        response_data_fail = f'{{"code": 1,"error_message": "输入的统一社会信用代码或纳税人识别号错误，请重新输入","message": "失败","rt": "6.66","yshd_lsh": "{yshd_lsh}"}}'
        ysrpa_zkg = get_auth_kaig("ysrpa_zkg", area=area)
        ysrpa_submit = get_auth_kaig("ysrpa_submit", area=area)
        ysrpa_submit_response_data_zdy = get_auth_kaig("ysrpa_submit_custom_response_data_zdy", area=area)
        if ysrpa_zkg == "True" :
            if ysrpa_submit == "True":
                response = response_data_pass
                response = _force_response_yshd_lsh(response, yshd_lsh)
                logger.info("YSRPA-提交要素-处理完成！响应内容如下：%s", response)
                return response
            elif ysrpa_submit == "False":
                response = response_data_fail
                response = _force_response_yshd_lsh(response, yshd_lsh)
                logger.info("YSRPA-提交要素-处理完成！响应内容如下：%s", response)
                return response
            elif ysrpa_submit == "other":
                response = ysrpa_submit_response_data_zdy
                response = _force_response_yshd_lsh(response, yshd_lsh)
                logger.info("YSRPA-提交要素-处理完成！响应内容如下：%s", response)
                return response
        elif ysrpa_zkg == "False":
            response = response_data_fail
            response = _force_response_yshd_lsh(response, yshd_lsh)
            logger.info("YSRPA-提交要素-处理完成！响应内容如下：%s", response)
            return response
        else:
            response = response_data_fail
            response = _force_response_yshd_lsh(response, yshd_lsh)
            logger.info("YSRPA-提交要素-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("YSRPA-浙江登录-捕获异常！异常原因为：%s", e)
        return "程序出错了！"

def ysrpa_sendSmsCode():
    logger.info("YSRPA-获取首次验证码-开始处理请求")
    try:
        sleep(1)
        request_data = request.get_json() or {}
        logger.debug("YSRPA-获取首次验证码-接收入参：%s", request_data)
        get_yshdlsh = _extract_yshd_lsh(request_data)
        area = _extract_area(request_data, get_yshdlsh)
        logger.info("YSRPA-获取首次验证码-地区识别：%s, yshd_lsh：%s", area, get_yshdlsh)
        response_data_pass = f'{{"code": 0,"error_message": "","message": "成功","rt": "6.66","yshd_lsh": "{get_yshdlsh}"}}'
        response_data_fail = f'{{"code": 1,"error_message": "发送失败","message": "失败","rt": "6.66","yshd_lsh": "{get_yshdlsh}"}}'
        ysrpa_zkg = get_auth_kaig("ysrpa_zkg", area=area)
        ysrpa_sendSmsCode = get_auth_kaig("ysrpa_sendSmsCode", area=area)
        ysrpa_sendSmsCode_response_data_zdy = get_auth_kaig("ysrpa_sendSmsCode_custom_response_data_zdy", area=area)
        if ysrpa_zkg == "True" :
            if ysrpa_sendSmsCode == "True":
                response = response_data_pass
                logger.info("YSRPA-获取首次验证码-处理完成！响应内容如下：%s", response)
                return response
            elif ysrpa_sendSmsCode == "False":
                response = response_data_fail
                logger.info("YSRPA-获取首次验证码-处理完成！响应内容如下：%s", response)
                return response
            elif ysrpa_sendSmsCode == "other":
                response = ysrpa_sendSmsCode_response_data_zdy
                logger.info("YSRPA-获取首次验证码-处理完成！响应内容如下：%s", response)
                return response
        elif ysrpa_zkg == "False" :
            response = response_data_fail
            logger.info("YSRPA-获取首次验证码-处理完成！响应内容如下：%s", response)
            return response
        else:
            response = response_data_fail
            logger.info("YSRPA-获取首次验证码-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("YSRPA-获取首次验证码-捕获异常！异常原因为：%s", e)
        return "程序出错了！"

def ysrpa_submitSmsCode():
    logger.info("YSRPA-提交首次验证码-开始处理请求")
    try:
        sleep(1)
        request_data = request.get_json() or {}
        logger.debug("YSRPA-提交首次验证码-接收入参：%s", request_data)
        get_yshdlsh = _extract_yshd_lsh(request_data)
        area = _extract_area(request_data, get_yshdlsh)
        logger.info("YSRPA-提交首次验证码-地区识别：%s, yshd_lsh：%s", area, get_yshdlsh)
        response_data_pass = f'{{"code": 0,"error_message": "","message": "成功","rt": "6.66","yshd_lsh": "{get_yshdlsh}"}}'
        response_data_fail = f'{{"code": 1,"error_message": "验证码不正确","message": "失败","rt": "6.66","yshd_lsh": "{get_yshdlsh}"}}'
        ysrpa_zkg = get_auth_kaig("ysrpa_zkg", area=area)
        ysrpa_submitSmsCode = get_auth_kaig("ysrpa_submitSmsCode", area=area)
        ysrpa_submitSmsCode_response_data_zdy = get_auth_kaig("ysrpa_submitSmsCode_custom_response_data_zdy", area=area)
        if ysrpa_zkg == "True" :
            if ysrpa_submitSmsCode == "True":
                response = response_data_pass
                logger.info("YSRPA-提交首次验证码-处理完成！响应内容如下：%s", response)
                return response
            elif ysrpa_submitSmsCode == "False":
                response = response_data_fail
                logger.info("YSRPA-提交首次验证码-处理完成！响应内容如下：%s", response)
                return response
            elif ysrpa_submitSmsCode == "other":
                response = ysrpa_submitSmsCode_response_data_zdy
                logger.info("YSRPA-提交首次验证码-处理完成！响应内容如下：%s", response)
                return response
        elif ysrpa_zkg == "False" :
            response = response_data_fail
            logger.info("YSRPA-提交首次验证码-处理完成！响应内容如下：%s", response)
            return response
        else:
            response = response_data_fail
            logger.info("YSRPA-提交首次验证码-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("YSRPA-提交首次验证码-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def ysrpa_getPhoneNumberSecond():
    logger.info("YSRPA-获取二次短信手机号-开始处理请求")
    try:
        sleep(1)
        request_data = request.get_json() or {}
        logger.debug("YSRPA-获取二次短信手机号-接收入参：%s", request_data)
        get_yshdlsh = _extract_yshd_lsh(request_data)
        area = _extract_area(request_data, get_yshdlsh)
        logger.info("YSRPA-获取二次短信手机号-地区识别：%s, yshd_lsh：%s", area, get_yshdlsh)
        response_data_pass = f'''{{"code": 0,"error_message": "","message": "成功","yshd_lsh": "{get_yshdlsh}","data":{{"phone_number_second_list":[{{"phone_number_second": "13100000000","name": "张办税","role_id": "BSR","role_name": "办税员"}},{{"phone_number_second": "13166666666","name": "张法人","role_id": "FR","role_name": "法人"}}]}}}}'''
        response_data_fail = f'''{{"code": 1,"error_message": "获取⼆次短验⼿机号失败","message": "失败","yshd_lsh": "{get_yshdlsh}","data":""}}'''
        ysrpa_zkg = get_auth_kaig("ysrpa_zkg", area=area)
        ysrpa_getPhoneNumberSecond = get_auth_kaig("ysrpa_getPhoneNumberSecond", area=area)
        ysrpa_getPhoneNumberSecond_response_data_zdy = get_auth_kaig("ysrpa_getPhoneNumberSecond_custom_response_data_zdy", area=area)
        if ysrpa_zkg == "True" :
            if ysrpa_getPhoneNumberSecond == "True":
                response = response_data_pass
                logger.info("YSRPA-获取二次短信手机号-处理完成！响应内容如下：%s", response)
                return response
            elif ysrpa_getPhoneNumberSecond == "False":
                response = response_data_fail
                logger.info("YSRPA-获取二次短信手机号-处理完成！响应内容如下：%s", response)
                return response
            elif ysrpa_getPhoneNumberSecond == "other":
                response = ysrpa_getPhoneNumberSecond_response_data_zdy
                logger.info("YSRPA-获取二次短信手机号-处理完成！响应内容如下：%s", response)
                return response
        elif ysrpa_zkg == "False" :
            response = response_data_fail
            logger.info("YSRPA-获取二次短信手机号-处理完成！响应内容如下：%s", response)
            return response
        else:
            response = response_data_fail
            logger.info("YSRPA-获取二次短信手机号-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("YSRPA-获取二次短信手机号-捕获异常！异常原因为：%s", e)
        return "程序出错了！"



def ysrpa_sendSmsCodeSecond():
    logger.info("YSRPA-获取二次验证码-开始处理请求")
    try:
        sleep(1)
        request_data = request.get_json() or {}
        logger.debug("YSRPA-获取二次验证码-接收入参：%s", request_data)
        get_yshdlsh = _extract_yshd_lsh(request_data)
        area = _extract_area(request_data, get_yshdlsh)
        logger.info("YSRPA-获取二次验证码-地区识别：%s, yshd_lsh：%s", area, get_yshdlsh)
        response_data_pass = f'{{"code": 0,"error_message": "","message": "成功","yshd_lsh": "{get_yshdlsh}"}}'
        response_data_fail = f'{{"code": 1,"error_message": "","message": "失败","yshd_lsh": "{get_yshdlsh}"}}'
        ysrpa_zkg = get_auth_kaig("ysrpa_zkg", area=area)
        ysrpa_sendSmsCodeSecond = get_auth_kaig("ysrpa_sendSmsCodeSecond", area=area)
        ysrpa_sendSmsCodeSecond_response_data_zdy = get_auth_kaig("ysrpa_sendSmsCodeSecond_custom_response_data_zdy", area=area)
        if ysrpa_zkg == "True" :
            if ysrpa_sendSmsCodeSecond == "True":
                response = response_data_pass
                logger.info("YSRPA-获取二次验证码-处理完成！响应内容如下：%s", response)
                return response
            elif ysrpa_sendSmsCodeSecond == "False":
                response = response_data_fail
                logger.info("YSRPA-获取二次验证码-处理完成！响应内容如下：%s", response)
                return response
            elif ysrpa_sendSmsCodeSecond == "other":
                response = ysrpa_sendSmsCodeSecond_response_data_zdy
                logger.info("YSRPA-获取二次验证码-处理完成！响应内容如下：%s", response)
                return response
        elif ysrpa_zkg == "False" :
            response = response_data_fail
            logger.info("YSRPA-获取二次验证码-处理完成！响应内容如下：%s", response)
            return response
        else:
            response = response_data_fail
            logger.info("YSRPA-获取二次验证码-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("YSRPA-获取二次验证码-捕获异常！异常原因为：%s", e)
        return "程序出错了！"

def ysrpa_submitSmsCodeSecond():
    logger.info("YSRPA-提交二次验证码-开始处理请求")
    try:
        sleep(1)
        request_data = request.get_json() or {}
        logger.debug("YSRPA-提交二次验证码-接收入参：%s", request_data)
        get_yshdlsh = _extract_yshd_lsh(request_data)
        area = _extract_area(request_data, get_yshdlsh)
        logger.info("YSRPA-提交二次验证码-地区识别：%s, yshd_lsh：%s", area, get_yshdlsh)
        response_data_pass = f'{{"code": 0,"message": "成功","yshd_lsh": "{get_yshdlsh}"}}'
        response_data_fail = f'{{"code": 1,"message": "验证码不正确","yshd_lsh": "{get_yshdlsh}"}}'
        ysrpa_zkg = get_auth_kaig("ysrpa_zkg", area=area)
        ysrpa_submitSmsCodeSecond = get_auth_kaig("ysrpa_submitSmsCodeSecond", area=area)
        ysrpa_submitSmsCodeSecond_response_data_zdy = get_auth_kaig("ysrpa_submitSmsCodeSecond_custom_response_data_zdy", area=area)
        if ysrpa_zkg == "True" :
            if ysrpa_submitSmsCodeSecond == "True":
                response = response_data_pass
                logger.info("YSRPA-提交二次验证码-处理完成！响应内容如下：%s", response)
                return response
            elif ysrpa_submitSmsCodeSecond == "False":
                response = response_data_fail
                logger.info("YSRPA-提交二次验证码-处理完成！响应内容如下：%s", response)
                return response
            elif ysrpa_submitSmsCodeSecond == "other":
                response = ysrpa_submitSmsCodeSecond_response_data_zdy
                logger.info("YSRPA-提交二次验证码-处理完成！响应内容如下：%s", response)
                return response
        elif ysrpa_zkg == "False" :
            response = response_data_fail
            logger.info("YSRPA-提交二次验证码-处理完成！响应内容如下：%s", response)
            return response
        else:
            response = response_data_fail
            logger.info("YSRPA-提交二次验证码-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("YSRPA-提交二次验证码-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def ysrpa_confirmAuth():
    logger.info("YSRPA-银税授权-开始处理请求")
    try:
        sleep(1)
        request_data = request.get_json() or {}
        logger.debug("YSRPA-银税授权-接收入参：%s", request_data)
        get_yshdlsh = _extract_yshd_lsh(request_data)
        area = _extract_area(request_data, get_yshdlsh)
        logger.info("YSRPA-银税授权-地区识别：%s, yshd_lsh：%s", area, get_yshdlsh)
        response_data_pass = f'{{"code": 0,"error_message":"","message": "成功","yshd_lsh": "{get_yshdlsh}","data":{{"auth_info":"{{}}"}}}}'
        response_data_fail = f'{{"code": 1,"error_message":"","message": "失败","yshd_lsh": "{get_yshdlsh}","data":{{"auth_info":"{{}}"}}}}'
        ysrpa_zkg = get_auth_kaig("ysrpa_zkg", area=area)
        ysrpa_confirmAuth = get_auth_kaig("ysrpa_confirmAuth", area=area)
        ysrpa_confirmAuth_response_data_zdy = get_auth_kaig("ysrpa_confirmAuth_custom_response_data_zdy", area=area)
        if ysrpa_zkg == "True" :
            if ysrpa_confirmAuth == "True":
                response = response_data_pass
                logger.info("YSRPA-银税授权-处理完成！响应内容如下：%s", response)
                return response
            elif ysrpa_confirmAuth == "False":
                response = response_data_fail
                logger.info("YSRPA-银税授权-处理完成！响应内容如下：%s", response)
                return response
            elif ysrpa_confirmAuth == "other":
                response = ysrpa_confirmAuth_response_data_zdy
                logger.info("YSRPA-银税授权-处理完成！响应内容如下：%s", response)
                return response
        elif ysrpa_zkg == "False" :
            response = response_data_fail
            logger.info("YSRPA-银税授权-处理完成！响应内容如下：%s", response)
            return response
        else:
            response = response_data_fail
            logger.info("YSRPA-银税授权-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("YSRPA-银税授权-捕获异常！异常原因为：%s", e)
        return "程序出错了！"

