# -*- coding: utf-8 -*-
from time import sleep

from flask import Flask, request, render_template, jsonify, after_this_request
import xml.etree.ElementTree as ET
import json
from mock_kg.ysrpa_auth import get_auth_kaig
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
    # 格式化为年月日时分秒字符串
    time_str = current_time.strftime("%Y%m%d%H%M%S")
    # 生成6位随机数字
    random_num = random.randint(100000, 999999)  # 确保是6位数字
    # 组合成完整的流水号
    serial_number = f"{prefix}{time_str}{random_num}"
    return serial_number


def ysrpa_submit():
    logger.info("YSRPA-提交要素-开始处理请求")
    try:
        request_data = request.get_json()
        logger.debug("YSRPA-提交要素-接收入参：%s", request_data)
        yshd_lsh = generate_serial_number()
        response_data_pass = f'{{"code": 0,"error_message": "","message": "成功","rt": "6.66","yshd_lsh": "{yshd_lsh}"}}'
        response_data_fail = f'{{"code": 1,"error_message": "输入的统一社会信用代码或纳税人识别号错误，请重新输入","message": "失败","rt": "6.66","yshd_lsh": "{yshd_lsh}"}}'
        ysrpa_zkg = get_auth_kaig("ysrpa_zkg")
        ysrpa_submit = get_auth_kaig("ysrpa_submit")
        ysrpa_submit_response_data_zdy = get_auth_kaig("ysrpa_submit_custom_response_data_zdy")
        if ysrpa_zkg == "True" :
            if ysrpa_submit == "True":
                response = response_data_pass
                logger.info("YSRPA-提交要素-处理完成！响应内容如下：%s", response)
                return response
            elif ysrpa_submit == "False":
                response = response_data_fail
                logger.info("YSRPA-提交要素-处理完成！响应内容如下：%s", response)
                return response
            elif ysrpa_submit == "other":
                response = ysrpa_submit_response_data_zdy
                logger.info("YSRPA-提交要素-处理完成！响应内容如下：%s", response)
                return response
        elif ysrpa_zkg == "False":
            response = response_data_fail
            logger.info("YSRPA-提交要素-处理完成！响应内容如下：%s", response)
            return response
        else:
            response = response_data_fail
            logger.info("YSRPA-提交要素-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("YSRPA-浙江登录-捕获异常！异常原因为：%s", e)
        return "程序出错了！"

def ysrpa_sendSmsCode():
    logger.info("YSRPA-获取首次验证码-开始处理请求")
    try:
        sleep(1)
        request_data = request.get_json()
        logger.debug("YSRPA-获取首次验证码-接收入参：%s", request_data)
        get_yshdlsh = request_data.get('yshd_lsh')
        response_data_pass = f'{{"code": 0,"error_message": "","message": "成功","rt": "6.66","yshd_lsh": "{get_yshdlsh}"}}'
        response_data_fail = f'{{"code": 1,"error_message": "发送失败","message": "失败","rt": "6.66","yshd_lsh": "{get_yshdlsh}"}}'
        ysrpa_zkg = get_auth_kaig("ysrpa_zkg")
        ysrpa_sendSmsCode = get_auth_kaig("ysrpa_sendSmsCode")
        ysrpa_sendSmsCode_response_data_zdy = get_auth_kaig("ysrpa_sendSmsCode_custom_response_data_zdy")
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
        request_data = request.get_json()
        logger.debug("YSRPA-提交首次验证码-接收入参：%s", request_data)
        get_yshdlsh = request_data.get('yshd_lsh')
        response_data_pass = f'{{"code": 0,"error_message": "","message": "成功","rt": "6.66","yshd_lsh": "{get_yshdlsh}"}}'
        response_data_fail = f'{{"code": 1,"error_message": "验证码不正确","message": "失败","rt": "6.66","yshd_lsh": "{get_yshdlsh}"}}'
        ysrpa_zkg = get_auth_kaig("ysrpa_zkg")
        ysrpa_submitSmsCode = get_auth_kaig("ysrpa_submitSmsCode")
        ysrpa_submitSmsCode_response_data_zdy = get_auth_kaig("ysrpa_submitSmsCode_custom_response_data_zdy")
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
        request_data = request.get_json()
        logger.debug("YSRPA-获取二次短信手机号-接收入参：%s", request_data)
        get_yshdlsh = request_data.get('yshd_lsh')
        response_data_pass = f'''{{"code": 0,"error_message": "","message": "成功","yshd_lsh": "{get_yshdlsh}","data":{{"phone_number_second_list":[{{"phone_number_second": "13100000000","name": "张办税","role_id": "BSR","role_name": "办税员"}},{{"phone_number_second": "13166666666","name": "张法人","role_id": "FR","role_name": "法人"}}]}}}}'''
        response_data_fail = f'''{{"code": 1,"error_message": "获取⼆次短验⼿机号失败","message": "失败","yshd_lsh": "{get_yshdlsh}","data":""}}'''
        ysrpa_zkg = get_auth_kaig("ysrpa_zkg")
        ysrpa_getPhoneNumberSecond = get_auth_kaig("ysrpa_getPhoneNumberSecond")
        ysrpa_getPhoneNumberSecond_response_data_zdy = get_auth_kaig("ysrpa_getPhoneNumberSecond_custom_response_data_zdy")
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
        request_data = request.get_json()
        logger.debug("YSRPA-获取二次验证码-接收入参：%s", request_data)
        get_yshdlsh = request_data.get('yshd_lsh')
        response_data_pass = f'{{"code": 0,"error_message": "","message": "成功","yshd_lsh": "{get_yshdlsh}"}}'
        response_data_fail = f'{{"code": 1,"error_message": "","message": "失败","yshd_lsh": "{get_yshdlsh}"}}'
        ysrpa_zkg = get_auth_kaig("ysrpa_zkg")
        ysrpa_sendSmsCodeSecond = get_auth_kaig("ysrpa_sendSmsCodeSecond")
        ysrpa_sendSmsCodeSecond_response_data_zdy = get_auth_kaig("ysrpa_sendSmsCodeSecond_custom_response_data_zdy")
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
        request_data = request.get_json()
        logger.debug("YSRPA-提交二次验证码-接收入参：%s", request_data)
        get_yshdlsh = request_data.get('yshd_lsh')
        response_data_pass = f'{{"code": 0,"message": "成功","yshd_lsh": "{get_yshdlsh}"}}'
        response_data_fail = f'{{"code": 1,"message": "验证码不正确","yshd_lsh": "{get_yshdlsh}"}}'
        ysrpa_zkg = get_auth_kaig("ysrpa_zkg")
        ysrpa_submitSmsCodeSecond = get_auth_kaig("ysrpa_submitSmsCodeSecond")
        ysrpa_submitSmsCodeSecond_response_data_zdy = get_auth_kaig("ysrpa_submitSmsCodeSecond_custom_response_data_zdy")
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
        request_data = request.get_json()
        logger.debug("YSRPA-银税授权-接收入参：%s", request_data)
        get_yshdlsh = request_data.get('yshd_lsh')
        response_data_pass = f'{{"code": 0,"error_message":"","message": "成功","yshd_lsh": "{get_yshdlsh}","data":{{"auth_info":"{{}}"}}}}'
        response_data_fail = f'{{"code": 1,"error_message":"","message": "失败","yshd_lsh": "{get_yshdlsh}","data":{{"auth_info":"{{}}"}}}}'
        ysrpa_zkg = get_auth_kaig("ysrpa_zkg")
        ysrpa_confirmAuth = get_auth_kaig("ysrpa_confirmAuth")
        ysrpa_confirmAuth_response_data_zdy = get_auth_kaig("ysrpa_confirmAuth_custom_response_data_zdy")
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
