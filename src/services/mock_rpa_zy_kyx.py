# -*- coding: utf-8 -*-
from super_test.qianshou.bianliang.sz import *
from flask import Flask, request, render_template, jsonify, after_this_request
import xml.etree.ElementTree as ET
import json
from super_test.qianshou.kg import sz


def queryLastTemplateByDistrict():
    request_data = request.get_json()
    response_data_pass = '{"mock_data": {"areaStatus": [{"districtNo":"ZHEJIANG","province":"浙江省","status":"0"}]},"resultCode": "00000","resultMsg": "成功","success": true}'
    response_data_fail = '{"mock_data": {"areaStatus": [{"districtNo":"ZHEJIANG","province":"浙江省","status":"1"}]},"resultCode": "00000","resultMsg": "成功","success": true}'
    sz_zkg = sz.get_kg("sz_zkg")
    sz_kyxkg = sz.get_kg("sz_kyxkg")
    sz_kyxkg_response_data_zdy = sz.get_kg("sz_kyxkg_response_data_zdy")
    if sz_zkg == "True" and sz_kyxkg == "True":
        response_data = response_data_pass
        print("请求入参：", request_data)
        print("响应出参：", response_data)
        return response_data
    elif sz_zkg == "True" and sz_kyxkg == "False":
        response_data = response_data_fail
        print("请求入参：", request_data)
        print("响应出参：", response_data)
        return response_data
    elif sz_zkg == "False" and sz_kyxkg == "False":
        response_data = response_data_fail
        print("请求入参：", request_data)
        print("响应出参：", response_data)
        return response_data
    elif sz_zkg == "False" and sz_kyxkg == "True":
        response_data = response_data_fail
        print("请求入参：", request_data)
        print("响应出参：", response_data)
        return response_data
    elif sz_zkg == "True" and sz_kyxkg == "other":
        response_data = sz_kyxkg_response_data_zdy
        print("请求入参：", request_data)
        print("响应出参：", response_data)
        return response_data
    else:
        response_data = response_data_fail
        print("请求入参：", request_data)
        print("响应出参：", response_data)
        return response_data