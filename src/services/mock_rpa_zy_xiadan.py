# -*- coding: utf-8 -*-
import datetime
import time
from flask import Flask, request, render_template, jsonify, after_this_request
import xml.etree.ElementTree as ET
import json
from mock_kg.rpa_ziyan import get_ziyan_kaig
from mock_bianliang.rpa_ziyan import ziyan_state
import requests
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

test_secretKey = "MKeLr4QTxyAHc2E65+EzAQ=="
kaifa_secretKey = "LfElxwZRbM+yHu3df5tkFw=="
test_key = "04C7C7CB679EAF91A9E547DB4E6967E5EE551AA655DB5A988CB51C6012F80EDA0FC574E57017AB88DE8A101E4E515FAF9DCC943257D3BFC7C3C7A2D1F89FFA74AF"


def rpa_ziyan_apply():
    logger.info("RPA-ZY下单-开始处理")
    try:
        request_data = request.get_data()
        logger.debug("RPA-ZY下单-接收入参：%s", request_data)
        request_data_str = request_data.decode('utf-8')
        data = {"data": request_data_str, "secretKey": test_secretKey, "type": "jiemi"}
        response = requests.post("http://119.29.173.141:8086/util/zbx/jjm", json=data)
        response_json = response.json()
        ziyan_state.zy_diqu = response_json['districtNo']
        logger.debug("当前请求地区：%s",ziyan_state.zy_diqu)
        now = datetime.datetime.now()
        # 在当前时间上加2小时
        two_hours_later = now + datetime.timedelta(hours=2)
        # 将新的时间转换成时间戳
        timestamp = int(time.mktime(two_hours_later.timetuple()))
        response_data_pass = f'{{"resultCode":"00000","data":{{"token":"eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJleHBpcmVfdGltZSI6MTczMTM5Mjc5MTQxMSwicHdkIjoiOTEzNTA2MDNNQTMxUEhZNDVSIiwidXNlcm5hbWUiOiIyNDQwOTQ0MTI2NjkyODY0In0.16YMnCJTsxuLmYj2w2nPm7y8MZrM1dt-OFTiuNsSvLM","expireTime":{timestamp}}},"resultMsg":"成功","success":true}}'
        response_data_fail = '{"data": {"token": ""},"resultCode": "00000","resultMsg": "成功","success": true}'
        zy_zkg = get_ziyan_kaig("zy_zkg")
        zy_applykg = get_ziyan_kaig("zy_applykg")
        zy_applykg_response_data_zdy = get_ziyan_kaig("zy_applykg_response_data_zdy")
        if zy_zkg == "True" and zy_applykg == "True":
            response = response_data_pass
            logger.info("RPA-ZY下单-处理完成！响应内容如下：%s", response)
            return response
        elif zy_zkg == "True" and zy_applykg == "False":
            response = response_data_fail
            logger.info("RPA-ZY下单-处理完成！响应内容如下：%s", response)
            return response
        elif zy_zkg == "False" and zy_applykg == "False":
            response = response_data_fail
            logger.info("RPA-ZY下单-处理完成！响应内容如下：%s", response)
            return response
        elif zy_zkg == "False" and zy_applykg == "True":
            response = response_data_fail
            logger.info("RPA-ZY下单-处理完成！响应内容如下：%s", response)
            return response
        elif zy_zkg == "True" and zy_applykg == "other":
            response = zy_applykg_response_data_zdy
            logger.info("RPA-ZY下单-处理完成！响应内容如下：%s", response)
            return response
        else:
            response = response_data_fail
            logger.info("RPA-ZY下单-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("RPA-ZY下单-捕获异常！异常原因为：%s", e)
        return "程序出错了！"