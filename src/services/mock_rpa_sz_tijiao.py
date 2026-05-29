# -*- coding: utf-8 -*-
from mock_bianliang.shouzhan import *
from flask import Flask, request, render_template, jsonify, after_this_request
import xml.etree.ElementTree as ET
import json
from mock_kg.rpa_shouzhan import get_shouzhan_kaig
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

sz_diqu_list = ["JIANGSU", "NINGBO", "SHANGHAI", "FUJIAN", "JIANGXI", "SHENZHEN", "XIAMEN", "BEIJING", "SHANDONG","LIAONING"]


class Nsrsbh:
    def __init__(self,nsrsbh = None):
        self.nsrsbh = None
        if nsrsbh:
            self.nsrsbh = nsrsbh

send_shouzhan_nsrsbh = Nsrsbh()

def rpa_shouzhan_submit():
    logger.info("RPA-SZ提交授权-开始处理")
    try:
        request_data = request.get_json()
        logger.debug("RPA-SZ提交授权-接收入参：%s", request_data)
        # 假设从请求数据中提取 nsrsbh
        for item in request_data['keyValues']:
            if item['key'] == 'identityID':
                nsrsbh = item['value']
                send_shouzhan_nsrsbh.nsrsbh = nsrsbh
                break
        #nsrsbh = request_data.get('nsrsbh')
        response_data_pass_yzm = f'{{"data": {{"authState": "2","keyValues": [{{"key": "mobile","value": "131****0424"}}]}},"resultCode": "00000","resultMsg": "成功","success": true}}'
        response_data_pass = '{"data": {"authState": "1"},"resultCode": "00000","resultMsg": "成功","success": true}'
        response_data_fail = '{"data": {"authState": "3"},"resultCode": "00000","resultMsg": "成功","success": true}'
        sz_zkg = get_shouzhan_kaig("sz_zkg")
        sz_submitkg = get_shouzhan_kaig("sz_submitkg")
        sz_submitkg_response_data_zdy = get_shouzhan_kaig("sz_submitkg_response_data_zdy")
        if sz_zkg == "True" and sz_submitkg == "True":
            if shouzhan_state.sz_diqu in sz_diqu_list:
                logger.debug("RPA-SZ提交授权-当前请求地区：%s", shouzhan_state.sz_diqu)
                response = response_data_pass_yzm
                logger.info("RPA-SZ提交授权-处理完成！响应内容如下：%s", response)
                return response
            else:
                logger.debug("RPA-SZ提交授权-传入的地区不在列表：%s", shouzhan_state.sz_diqu)
                response = response_data_pass
                logger.info("RPA-SZ提交授权-处理完成！响应内容如下：%s", response)
                return response
        elif sz_zkg == "True" and sz_submitkg == "False":
            response = response_data_fail
            logger.info("RPA-SZ提交授权-处理完成！响应内容如下：%s", response)
            return response
        elif sz_zkg == "False" and sz_submitkg == "False":
            response = response_data_fail
            logger.info("RPA-SZ提交授权-处理完成！响应内容如下：%s", response)
            return response
        elif sz_zkg == "False" and sz_submitkg == "True":
            response = response_data_fail
            logger.info("RPA-SZ提交授权-处理完成！响应内容如下：%s", response)
            return response
        elif sz_zkg == "True" and sz_submitkg == "other":
            response = sz_submitkg_response_data_zdy
            logger.info("RPA-SZ提交授权-处理完成！响应内容如下：%s", response)
            return response
        else:
            response = response_data_fail
            logger.info("RPA-SZ提交授权-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("RPA-SZ提交授权-捕获异常！异常原因为：%s", e)
        return "程序出错了！"