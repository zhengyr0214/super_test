# -*- coding: utf-8 -*-
from mock_bianliang.shouzhan import *
import datetime
import time
from flask import Flask, request, render_template, jsonify, after_this_request
import xml.etree.ElementTree as ET
import json
from mock_kg.rpa_shouzhan import *
import logging
# 创建日志记录器
from config.logging_config import setup_logging

# 在程序最开始配置日志
setup_logging(
    log_level=logging.DEBUG,
    log_dir="logs",
    console_output=True,
    file_output=True
)

logger = logging.getLogger(__name__)




def rpa_shouzhan_apply():
    logger.info("RPA-SZ下单-开始处理")
    try:
        request_data = request.get_json()
        logger.debug("RPA-SZ下单-接收入参：%s", request_data)
        shouzhan_state.sz_diqu = request_data['districtNo']
        now = datetime.datetime.now()
        # 在当前时间上加2小时
        two_hours_later = now + datetime.timedelta(hours=2)
        # 将新的时间转换成时间戳
        timestamp = int(time.mktime(two_hours_later.timetuple()))
        response_data_pass = f'{{"resultCode":"00000","data":{{"token":"eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJleHBpcmVfdGltZSI6MTczMTM5Mjc5MTQxMSwicHdkIjoiOTEzNTA2MDNNQTMxUEhZNDVSIiwidXNlcm5hbWUiOiIyNDQwOTQ0MTI2NjkyODY0In0.16YMnCJTsxuLmYj2w2nPm7y8MZrM1dt-OFTiuNsSvLM","expireTime":{timestamp}}},"resultMsg":"成功","success":true}}'
        response_data_fail = '{"mock_data": {"token": ""},"resultCode": "00000","resultMsg": "成功","success": true}'
        sz_zkg = get_shouzhan_kaig("sz_zkg")
        sz_applykg = get_shouzhan_kaig("sz_applykg")
        sz_applykg_response_data_zdy = get_shouzhan_kaig("sz_applykg_response_data_zdy")
        if sz_zkg == "True" and sz_applykg == "True":
            response = response_data_pass
            logger.info("RPA-SZ下单-处理完成！响应内容如下：%s", response)
            return response
        elif sz_zkg == "True" and sz_applykg == "False":
            response = response_data_fail
            logger.info("RPA-SZ下单-处理完成！响应内容如下：%s", response)
            return response
        elif sz_zkg == "False" and sz_applykg == "False":
            response = response_data_fail
            logger.info("RPA-SZ下单-处理完成！响应内容如下：%s", response)
            return response
        elif sz_zkg == "False" and sz_applykg == "True":
            response = response_data_fail
            logger.info("RPA-SZ下单-处理完成！响应内容如下：%s", response)
            return response
        elif sz_zkg == "True" and sz_applykg == "other":
            response = sz_applykg_response_data_zdy
            logger.info("RPA-SZ下单-处理完成！响应内容如下：%s", response)
            return response
        else:
            response = response_data_fail
            logger.info("RPA-SZ下单-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("RPA-SZ下单-捕获异常！异常原因为：%s", e)
        return "程序出错了！"
