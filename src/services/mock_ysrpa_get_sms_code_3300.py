# -*- coding: utf-8 -*-
from flask import Flask, request, render_template, jsonify, after_this_request
import xml.etree.ElementTree as ET
import json
from mock_kg.ysrpa_zhejiang import get_zhejiang_kaig
import logging
import time
from config.logging_config import setup_logging

# 在程序最开始配置日志
setup_logging(
    log_level=logging.DEBUG,
    log_dir="logs",
    console_output=True,
    file_output=True
)

logger = logging.getLogger(__name__)


def get_sms_code_3300():
    logger.info("YSRPA-浙江获取验证码-开始处理")
    try:
        request_data = request.get_json()
        logger.debug("YSRPA-浙江获取验证码-接收入参：%s", request_data)
        time.sleep(1)
        data = request_data.get('mock_data', {})
        sjh = data.get('cd_code')
        masked_phone = None
        if sjh and len(sjh) == 11:
            masked_phone = sjh[:3] + '****' + sjh[7:]
        response_data_pass = f'{{"code": "0", "msg": "验证码发送至{masked_phone}"}}'
        response_data_fail = f'{{"code": "-1", "msg": "发送失败"}}'
        rpa_zkg = get_zhejiang_kaig("rpa_zkg")
        rpa_zj_kg = get_zhejiang_kaig("rpa_zj_kg")
        rpa_zj_get_sms_code = get_zhejiang_kaig("rpa_zj_get_sms_code")
        rpa_zj_get_sms_code_response_data_zdy = get_zhejiang_kaig("rpa_zj_get_sms_code_response_data_zdy")
        if rpa_zkg == "True" and rpa_zj_kg == "True" and rpa_zj_get_sms_code == "True":
            response = response_data_pass
            logger.info("YSRPA-浙江获取验证码-处理完成！响应内容如下：%s", response)
            return response
        elif rpa_zkg == "True" and rpa_zj_kg == "True" and rpa_zj_get_sms_code == "False":
            response = response_data_fail
            logger.info("YSRPA-浙江获取验证码-处理完成！响应内容如下：%s", response)
            return response
        elif rpa_zkg == "True" and rpa_zj_kg == "False":
            response = response_data_fail
            logger.info("YSRPA-浙江获取验证码-处理完成！响应内容如下：%s", response)
            return response
        elif rpa_zkg == "False" and rpa_zj_kg == "False":
            response = response_data_fail
            logger.info("YSRPA-浙江获取验证码-处理完成！响应内容如下：%s", response)
            return response
        elif rpa_zkg == "False" and rpa_zj_kg == "True":
            response = response_data_fail
            logger.info("YSRPA-浙江获取验证码-处理完成！响应内容如下：%s", response)
            return response
        elif rpa_zkg == "True" and rpa_zj_kg == "True" and rpa_zj_get_sms_code == "other":
            response = rpa_zj_get_sms_code_response_data_zdy
            logger.info("YSRPA-浙江获取验证码-处理完成！响应内容如下：%s", response)
            return response
        else:
            response = response_data_fail
            logger.info("YSRPA-浙江获取验证码-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("YSRPA-浙江获取验证码-捕获异常！异常原因为：%s", e)
        return "程序出错了！"