# -*- coding: utf-8 -*-
from flask import Flask, request, render_template, jsonify, after_this_request
import xml.etree.ElementTree as ET
import json
from mock_kg.ysrpa_jiangsu import get_jiangsu_kaig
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


def get_sms_code_3200():
    logger.info("YSRPA-江苏获取验证码-开始处理请求")
    try:
        request_data = request.get_json()
        logger.debug("YSRPA-江苏获取验证码-接收入参：%s", request_data)
        request_data_json = json.dumps(request_data)
        time.sleep(1)
        sjh = request_data['data'].get('cd_code')
        masked_phone = sjh[:3] + '****' + sjh[7:]
        response_data_pass = f'{{"code": "0", "msg": "验证码发送至{masked_phone}"}}'
        response_data_fail = f'{{"code": "-1", "msg": "发送失败"}}'
        rpa_zkg = get_jiangsu_kaig("rpa_zkg")
        rpa_js_kg = get_jiangsu_kaig("rpa_js_kg")
        rpa_js_get_sms_code = get_jiangsu_kaig("rpa_js_get_sms_code")
        rpa_js_get_sms_code_response_data_zdy = get_jiangsu_kaig("rpa_js_get_sms_code_response_data_zdy")
        if rpa_zkg == "True" and rpa_js_kg == "True" :
            if rpa_js_get_sms_code == "True":
                response = response_data_pass
                logger.info("YSRPA-江苏获取验证码-处理完成！响应内容如下：%s", response)
                return response
            elif rpa_js_get_sms_code == "False":
                response = response_data_fail
                logger.info("YSRPA-江苏获取验证码-处理完成！响应内容如下：%s", response)
                return response
            elif rpa_js_get_sms_code == "other":
                response = rpa_js_get_sms_code_response_data_zdy
                logger.info("YSRPA-江苏获取验证码-处理完成！响应内容如下：%s", response)
                return response
        elif rpa_zkg == "False" or rpa_js_kg == "False":
            response = response_data_fail
            logger.info("YSRPA-江苏获取验证码-处理完成！响应内容如下：%s", response)
            return response
        else:
            response = response_data_fail
            logger.info("YSRPA-江苏获取验证码-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("YSRPA-浙江登录-捕获异常！异常原因为：%s", e)
        return "程序出错了！"