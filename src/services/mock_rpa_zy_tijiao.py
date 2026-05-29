# -*- coding: utf-8 -*-
from mock_bianliang.rpa_ziyan import *
from flask import Flask, request, render_template, jsonify, after_this_request
import xml.etree.ElementTree as ET
import json
from mock_kg.rpa_ziyan import get_ziyan_kaig
import logging
import requests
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

zy_diqu_list = ["JIANGSU", "NINGBO", "SHANGHAI", "FUJIAN", "JIANGXI", "SHENZHEN", "XIAMEN", "BEIJING", "SHANDONG","LIAONING"]


class Nsrsbh:
    def __init__(self,nsrsbh = None):
        self.nsrsbh = None
        if nsrsbh:
            self.nsrsbh = nsrsbh

send_nsrsbh = Nsrsbh()

def rpa_ziyan_submit():
    logger.info("RPA-ZY提交授权-开始处理")
    try:
        request_data = request.get_data()
        logger.debug("RPA-ZY提交授权-接收入参：%s", request_data)
        request_data_str = request_data.decode('utf-8')
        data = {"data": request_data_str, "secretKey": test_secretKey, "type": "jiemi"}
        response = requests.post("http://119.29.173.141:8086/util/zbx/jjm", json=data)
        response_json = response.json()
        # 假设从请求数据中提取 nsrsbh
        for item in response_json['keyValues']:
            if item['key'] == 'identityID':
                nsrsbh = item['value']
                send_nsrsbh.nsrsbh = nsrsbh
                break
        response_data_pass_yzm = f'{{"mock_data": {{"authState": "2","keyValues": [{{"key": "mobile","value": "131****0424"}}]}},"resultCode": "00000","resultMsg": "成功","success": true}}'
        response_data_pass = '{"mock_data": {"authState": "1"},"resultCode": "00000","resultMsg": "成功","success": true}'
        response_data_fail = '{"mock_data": {"authState": "3"},"resultCode": "00000","resultMsg": "成功","success": true}'
        zy_zkg = get_ziyan_kaig("zy_zkg")
        zy_submitkg = get_ziyan_kaig("zy_submitkg")
        zy_submitkg_response_data_zdy = get_ziyan_kaig("zy_submitkg_response_data_zdy")
        if zy_zkg == "True" and zy_submitkg == "True":
            if ziyan_state.zy_diqu in zy_diqu_list:
                logger.debug("RPA-ZY提交授权-当前请求地区：%s", ziyan_state.zy_diqu)
                response = response_data_pass_yzm
                logger.info("RPA-ZY提交授权-处理完成！响应内容如下：%s", response)
                return response
            else:
                logger.debug("RPA-ZY提交授权-传入的地区不在列表：%s", ziyan_state.zy_diqu)
                response = response_data_pass
                logger.info("RPA-ZY提交授权-处理完成！响应内容如下：%s", response)
                return response
        elif zy_zkg == "True" and zy_submitkg == "False":
            response = response_data_fail
            logger.info("RPA-ZY提交授权-处理完成！响应内容如下：%s", response)
            return response
        elif zy_zkg == "False" and zy_submitkg == "False":
            response = response_data_fail
            logger.info("RPA-ZY提交授权-处理完成！响应内容如下：%s", response)
            return response
        elif zy_zkg == "False" and zy_submitkg == "True":
            response = response_data_fail
            logger.info("RPA-ZY提交授权-处理完成！响应内容如下：%s", response)
            return response
        elif zy_zkg == "True" and zy_submitkg == "other":
            response = zy_submitkg_response_data_zdy
            logger.info("RPA-ZY提交授权-处理完成！响应内容如下：%s", response)
            return response
        else:
            response = response_data_fail
            logger.info("RPA-ZY提交授权-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("RPA-ZY提交授权-捕获异常！异常原因为：%s", e)
        return "程序出错了！"