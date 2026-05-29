# -*- coding: utf-8 -*-
from mock_bianliang.shouzhan import bianliang
from flask import Flask, request, render_template, jsonify, after_this_request
import xml.etree.ElementTree as ET
import json
from mock_kg.rpa_shouzhan import get_shouzhan_kaig
import time
import logging
from config.logging_config import setup_logging

# 在程序最开始配置日志
setup_logging(
    log_level=logging.DEBUG,
    log_dir="logs",
    console_output=True,
    file_output=True
)

logger = logging.getLogger(__name__)

def rpa_shouzhan_codeSubmit():
    logger.info("RPA-SZ发送验证码-开始处理")
    try:
        request_data = request.get_json()
        logger.debug("RPA-SZ发送验证码-接收入参：%s", request_data)
        response_data_pass = '{"data": {"authState": "1"},"resultCode": "00000","resultMsg": "成功","success": true}'
        response_data_fail = '{"data": {"authState": "3"},"resultCode": "00000","resultMsg": "成功","success": true}'
        sz_zkg = get_shouzhan_kaig("sz_zkg")
        sz_codesubmitkg = get_shouzhan_kaig("sz_codesubmitkg")
        sz_codesubmitkg_response_data_zdy = get_shouzhan_kaig("sz_codesubmitkg_response_data_zdy")
        if sz_zkg == "True" and sz_codesubmitkg == "True":
            response = response_data_pass
            time.sleep(1)
            logger.info("RPA-SZ发送验证码-处理完成！响应内容如下：%s", response)
            return response
        elif sz_zkg == "True" and sz_codesubmitkg == "False":
            response = response_data_fail
            logger.info("RPA-SZ发送验证码-处理完成！响应内容如下：%s", response)
            return response
        elif sz_zkg == "False" and sz_codesubmitkg == "False":
            response = response_data_fail
            logger.info("RPA-SZ发送验证码-处理完成！响应内容如下：%s", response)
            return response
        elif sz_zkg == "False" and sz_codesubmitkg == "True":
            response = response_data_fail
            logger.info("RPA-SZ发送验证码-处理完成！响应内容如下：%s", response)
            return response
        elif sz_zkg == "True" and sz_codesubmitkg == "other":
            response = sz_codesubmitkg_response_data_zdy
            logger.info("RPA-SZ发送验证码-处理完成！响应内容如下：%s", response)
            return response
        else:
            response = response_data_fail
            logger.info("RPA-SZ发送验证码-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("RPA-SZ发送验证码-捕获异常！异常原因为：%s", e)
        return "程序出错了！"