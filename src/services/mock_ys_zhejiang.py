# -*- coding: utf-8 -*-
from super_test_new.src.mock_bianliang.zhejiang import *
from flask import Flask, request, render_template, jsonify, after_this_request
import xml.etree.ElementTree as ET
import json
from super_test_new.src.services.mock_gg_jiajiemi import encrypt_decrypt
from super_test_new.src.mock_kg import zhejiang
from urllib.parse import parse_qs

def getSwData():
    # 获取加密的请求数据
    headers = request.headers.get('Content-Type', '')
    if headers != "application/json":
        return '{"code":"9999","message":"不支持的请求头类型,请使用JSON"}'
    print(headers)
    encrypted_xml_bytes = request.get_data()
    print("原始请求内容：", encrypted_xml_bytes)
    encrypted_xml_str = encrypted_xml_bytes.decode('utf-8')
    print("请求密文：", encrypted_xml_str)

    # 解析 URL 编码的字符串
    parsed_data = parse_qs(encrypted_xml_str)

    # 获取 xmlParams 字段的值（返回的是一个列表）
    xmlParams_value = parsed_data.get("xmlParams", [None])[0]
    if not xmlParams_value:
        raise ValueError("xmlParams字段不存在或值为空")

    print("请求密文：", xmlParams_value)

    # 解密请求数据
    decrypted_xml = encrypt_decrypt(xmlParams_value, 'jiemi')
    print("请求明文：", decrypted_xml)

    # 解析解密后的XML
    root = ET.fromstring(decrypted_xml)
    business_id = root.attrib.get('id')
    with open('D:\python文件\super_test\qianshou\data\zhejiang.json', 'r',encoding='utf-8') as file:
        get_data = json.load(file)
        zj_zkg = zhejiang.get_kg("zj_zkg")
        getNSRJCXX = zhejiang.get_kg("getNSRJCXX")
        getNSRJCXX_response_data_zdy = zhejiang.get_kg("getNSRJCXX_response_data_zdy")
        if business_id == 'GT3.getNSRJCXX':
            getNSRJCXX_data = get_data.get('getNSRJCXX')
            if zj_zkg == "True" and getNSRJCXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getNSRJCXX_data, 'jiami')
                print("加密前的出参：", getNSRJCXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getNSRJCXX == 'False':
                return 'getNSRJCXX开关为关'
            elif zj_zkg == "True" and getNSRJCXX == 'other':
                encrypted_response = encrypt_decrypt(getNSRJCXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getNSRJCXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getNSRZGXX':
            getNSRZGXX_data = get_data.get('getNSRZGXX')
            if zj_zkg == "True" and getNSRZGXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getNSRZGXX_data, 'jiami')
                print("加密前的出参：", getNSRZGXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getNSRZGXX == 'False':
                return 'getNSRZGXX开关为关'
            elif zj_zkg == "True" and getNSRZGXX == 'other':
                encrypted_response = encrypt_decrypt(getNSRZGXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getNSRZGXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getBGXX':
            getBGXX_data = get_data.get('getBGXX')
            if zj_zkg == "True" and getBGXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getBGXX_data, 'jiami')
                print("加密前的出参：", getBGXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getBGXX == 'False':
                return 'getBGXX开关为关'
            elif zj_zkg == "True" and getBGXX == 'other':
                encrypted_response = encrypt_decrypt(getBGXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getBGXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getTZFXX':
            getTZFXX_data = get_data.get('getTZFXX')
            if zj_zkg == "True" and getTZFXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getTZFXX_data, 'jiami')
                print("加密前的出参：", getTZFXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getTZFXX == 'False':
                return 'getTZFXX开关为关'
            elif zj_zkg == "True" and getTZFXX == 'other':
                encrypted_response = encrypt_decrypt(getTZFXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getTZFXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getZZJGXX':
            getZZJGXX_data = get_data.get('getZZJGXX')
            if zj_zkg == "True" and getZZJGXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getZZJGXX_data, 'jiami')
                print("加密前的出参：", getZZJGXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getZZJGXX == 'False':
                return 'getZZJGXX开关为关'
            elif zj_zkg == "True" and getZZJGXX == 'other':
                encrypted_response = encrypt_decrypt(getZZJGXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getZZJGXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getFZJGXX':
            getFZJGXX_data = get_data.get('getFZJGXX')
            if zj_zkg == "True" and getFZJGXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getFZJGXX_data, 'jiami')
                print("加密前的出参：", getFZJGXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getFZJGXX == 'False':
                return 'getFZJGXX开关为关'
            elif zj_zkg == "True" and getFZJGXX == 'other':
                encrypted_response = encrypt_decrypt(getFZJGXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getFZJGXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getQYXYJB':
            getQYXYJB_data = get_data.get('getQYXYJB')
            if zj_zkg == "True" and getQYXYJB == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getQYXYJB_data, 'jiami')
                print("加密前的出参：", getQYXYJB_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getQYXYJB == 'False':
                return 'getQYXYJB开关为关'
            elif zj_zkg == "True" and getQYXYJB == 'other':
                encrypted_response = encrypt_decrypt(getQYXYJB_response_data_zdy, 'jiami')
                print("加密前的出参：", getQYXYJB_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getSBXX':
            getSBXX_data = get_data.get('getSBXX')
            if zj_zkg == "True" and getSBXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getSBXX_data, 'jiami')
                print("加密前的出参：", getSBXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getSBXX == 'False':
                return 'getSBXX开关为关'
            elif zj_zkg == "True" and getSBXX == 'other':
                encrypted_response = encrypt_decrypt(getSBXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getSBXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getYBNSRSBXX':
            getYBNSRSBXX_data = get_data.get('getYBNSRSBXX')
            if zj_zkg == "True" and getYBNSRSBXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getYBNSRSBXX_data, 'jiami')
                print("加密前的出参：", getYBNSRSBXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getYBNSRSBXX == 'False':
                return 'getYBNSRSBXX开关为关'
            elif zj_zkg == "True" and getYBNSRSBXX == 'other':
                encrypted_response = encrypt_decrypt(getYBNSRSBXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getYBNSRSBXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getXGMNSRSBXX':
            getXGMNSRSBXX_data = get_data.get('getXGMNSRSBXX')
            if zj_zkg == "True" and getXGMNSRSBXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getXGMNSRSBXX_data, 'jiami')
                print("加密前的出参：", getXGMNSRSBXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getXGMNSRSBXX == 'False':
                return 'getXGMNSRSBXX开关为关'
            elif zj_zkg == "True" and getXGMNSRSBXX == 'other':
                encrypted_response = encrypt_decrypt(getXGMNSRSBXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getXGMNSRSBXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getYJSK':
            getYJSK_data = get_data.get('getYJSK')
            if zj_zkg == "True" and getYJSK == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getYJSK_data, 'jiami')
                print("加密前的出参：", getYJSK_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getYJSK == 'False':
                return 'getYJSK开关为关'
            elif zj_zkg == "True" and getYJSK == 'other':
                encrypted_response = encrypt_decrypt(getYJSK_response_data_zdy, 'jiami')
                print("加密前的出参：", getYJSK_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getJKSXX':
            getJKSXX_data = get_data.get('getJKSXX')
            if zj_zkg == "True" and getJKSXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getJKSXX_data, 'jiami')
                print("加密前的出参：", getJKSXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getJKSXX == 'False':
                return 'getJKSXX开关为关'
            elif zj_zkg == "True" and getJKSXX == 'other':
                encrypted_response = encrypt_decrypt(getJKSXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getJKSXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getWSZXX':
            getWSZXX_data = get_data.get('getWSZXX')
            if zj_zkg == "True" and getWSZXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getWSZXX_data, 'jiami')
                print("加密前的出参：", getWSZXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getWSZXX == 'False':
                return 'getWSZXX开关为关'
            elif zj_zkg == "True" and getWSZXX == 'other':
                encrypted_response = encrypt_decrypt(getWSZXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getWSZXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getCWKJZDBAXX':
            getCWKJZDBAXX_data = get_data.get('getCWKJZDBAXX')
            if zj_zkg == "True" and getCWKJZDBAXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getCWKJZDBAXX_data, 'jiami')
                print("加密前的出参：", getCWKJZDBAXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getCWKJZDBAXX == 'False':
                return 'getCWKJZDBAXX开关为关'
            elif zj_zkg == "True" and getCWKJZDBAXX == 'other':
                encrypted_response = encrypt_decrypt(getCWKJZDBAXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getCWKJZDBAXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getZLBSCJXX':
            getZLBSCJXX_data = get_data.get('getZLBSCJXX')
            if zj_zkg == "True" and getZLBSCJXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getZLBSCJXX_data, 'jiami')
                print("加密前的出参：", getZLBSCJXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getZLBSCJXX == 'False':
                return 'getZLBSCJXX开关为关'
            elif zj_zkg == "True" and getZLBSCJXX == 'other':
                encrypted_response = encrypt_decrypt(getZLBSCJXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getZLBSCJXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getQYZCFZXX_N':
            getQYZCFZXX_N_data = get_data.get('getQYZCFZXX_N')
            if zj_zkg == "True" and getQYZCFZXX_N == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getQYZCFZXX_N_data, 'jiami')
                print("加密前的出参：", getQYZCFZXX_N_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getQYZCFZXX_N == 'False':
                return 'getQYZCFZXX_N开关为关'
            elif zj_zkg == "True" and getQYZCFZXX_N == 'other':
                encrypted_response = encrypt_decrypt(getQYZCFZXX_N_response_data_zdy, 'jiami')
                print("加密前的出参：", getQYZCFZXX_N_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getYBQYZCFZXX':
            getYBQYZCFZXX_data = get_data.get('getYBQYZCFZXX')
            if zj_zkg == "True" and getYBQYZCFZXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getYBQYZCFZXX_data, 'jiami')
                print("加密前的出参：", getYBQYZCFZXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getYBQYZCFZXX == 'False':
                return 'getYBQYZCFZXX开关为关'
            elif zj_zkg == "True" and getYBQYZCFZXX == 'other':
                encrypted_response = encrypt_decrypt(getYBQYZCFZXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getYBQYZCFZXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getXQYZCFZXX':
            getXQYZCFZXX_data = get_data.get('getXQYZCFZXX')
            if zj_zkg == "True" and getXQYZCFZXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getXQYZCFZXX_data, 'jiami')
                print("加密前的出参：", getXQYZCFZXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getXQYZCFZXX == 'False':
                return 'getXQYZCFZXX开关为关'
            elif zj_zkg == "True" and getXQYZCFZXX == 'other':
                encrypted_response = encrypt_decrypt(getXQYZCFZXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getXQYZCFZXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getQYLRXX_N':
            getQYLRXX_N_data = get_data.get('getQYLRXX_N')
            if zj_zkg == "True" and getQYLRXX_N == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getQYLRXX_N_data, 'jiami')
                print("加密前的出参：", getQYLRXX_N_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getQYLRXX_N == 'False':
                return 'getQYLRXX_N开关为关'
            elif zj_zkg == "True" and getQYLRXX_N == 'other':
                encrypted_response = encrypt_decrypt(getQYLRXX_N_response_data_zdy, 'jiami')
                print("加密前的出参：", getQYLRXX_N_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getYBQYLRXX':
            getYBQYLRXX_data = get_data.get('getYBQYLRXX')
            if zj_zkg == "True" and getYBQYLRXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getYBQYLRXX_data, 'jiami')
                print("加密前的出参：", getYBQYLRXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getYBQYLRXX == 'False':
                return 'getYBQYLRXX开关为关'
            elif zj_zkg == "True" and getYBQYLRXX == 'other':
                encrypted_response = encrypt_decrypt(getYBQYLRXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getYBQYLRXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getXQYLRXX':
            getXQYLRXX_data = get_data.get('getXQYLRXX')
            if zj_zkg == "True" and getXQYLRXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getXQYLRXX_data, 'jiami')
                print("加密前的出参：", getXQYLRXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getXQYLRXX == 'False':
                return 'getXQYLRXX开关为关'
            elif zj_zkg == "True" and getXQYLRXX == 'other':
                encrypted_response = encrypt_decrypt(getXQYLRXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getXQYLRXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getXQYLRNBXX':
            getXQYLRNBXX_data = get_data.get('getXQYLRNBXX')
            if zj_zkg == "True" and getXQYLRNBXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getXQYLRNBXX_data, 'jiami')
                print("加密前的出参：", getXQYLRNBXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getXQYLRNBXX == 'False':
                return 'getXQYLRNBXX开关为关'
            elif zj_zkg == "True" and getXQYLRNBXX == 'other':
                encrypted_response = encrypt_decrypt(getXQYLRNBXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getXQYLRNBXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getQYXJLLXX_N':
            getQYXJLLXX_N_data = get_data.get('getQYXJLLXX_N')
            if zj_zkg == "True" and getQYXJLLXX_N == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getQYXJLLXX_N_data, 'jiami')
                print("加密前的出参：", getQYXJLLXX_N_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getQYXJLLXX_N == 'False':
                return 'getQYXJLLXX_N开关为关'
            elif zj_zkg == "True" and getQYXJLLXX_N == 'other':
                encrypted_response = encrypt_decrypt(getQYXJLLXX_N_response_data_zdy, 'jiami')
                print("加密前的出参：", getQYXJLLXX_N_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getYBQYXJLLXX':
            getYBQYXJLLXX_data = get_data.get('getYBQYXJLLXX')
            if zj_zkg == "True" and getYBQYXJLLXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getYBQYXJLLXX_data, 'jiami')
                print("加密前的出参：", getYBQYXJLLXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getYBQYXJLLXX == 'False':
                return 'getYBQYXJLLXX开关为关'
            elif zj_zkg == "True" and getYBQYXJLLXX == 'other':
                encrypted_response = encrypt_decrypt(getYBQYXJLLXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getYBQYXJLLXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getXQYXJLLXX':
            getXQYXJLLXX_data = get_data.get('getXQYXJLLXX')
            if zj_zkg == "True" and getXQYXJLLXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getXQYXJLLXX_data, 'jiami')
                print("加密前的出参：", getXQYXJLLXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getXQYXJLLXX == 'False':
                return 'getXQYXJLLXX开关为关'
            elif zj_zkg == "True" and getXQYXJLLXX == 'other':
                encrypted_response = encrypt_decrypt(getXQYXJLLXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getXQYXJLLXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getWFXWDJXX':
            getWFXWDJXX_data = get_data.get('getWFXWDJXX')
            if zj_zkg == "True" and getWFXWDJXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getWFXWDJXX_data, 'jiami')
                print("加密前的出参：", getWFXWDJXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getWFXWDJXX == 'False':
                return 'getWFXWDJXX开关为关'
            elif zj_zkg == "True" and getWFXWDJXX == 'other':
                encrypted_response = encrypt_decrypt(getWFXWDJXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getWFXWDJXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getJCAJXX':
            getJCAJXX_data = get_data.get('getJCAJXX')
            if zj_zkg == "True" and getJCAJXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getJCAJXX_data, 'jiami')
                print("加密前的出参：", getJCAJXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getJCAJXX == 'False':
                return 'getJCAJXX开关为关'
            elif zj_zkg == "True" and getJCAJXX == 'other':
                encrypted_response = encrypt_decrypt(getJCAJXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getJCAJXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        elif business_id == 'GT3.getQSXX':
            getQSXX_data = get_data.get('getQSXX')
            if zj_zkg == "True" and getQSXX == "True":
                # 加密响应
                encrypted_response = encrypt_decrypt(getQSXX_data, 'jiami')
                print("加密前的出参：", getQSXX_data)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            elif zj_zkg == "True" and getQSXX == 'False':
                return 'getQSXX开关为关'
            elif zj_zkg == "True" and getQSXX == 'other':
                encrypted_response = encrypt_decrypt(getQSXX_response_data_zdy, 'jiami')
                print("加密前的出参：", getQSXX_response_data_zdy)
                print("加密后的出参：", encrypted_response)
                return encrypted_response
            else:
                return '未命中场景'
        else:
            return '未命中开关'


def sxfk():
    # 获取加密的请求数据
    encrypted_xml_bytes = request.get_data()
    print("原始请求内容：", encrypted_xml_bytes)
    encrypted_xml_str = encrypted_xml_bytes.decode('utf-8')
    print("请求密文：", encrypted_xml_str)
    # 解析 URL 编码的字符串
    parsed_data = parse_qs(encrypted_xml_str)
    # 获取 xmlParams 字段的值（返回的是一个列表）
    xmlParams_value = parsed_data.get("xmlParams", [None])[0]
    if not xmlParams_value:
        raise ValueError("xmlParams字段不存在或值为空")
    print("请求密文：", xmlParams_value)
    # 解密请求数据
    decrypted_xml = encrypt_decrypt(xmlParams_value, 'jiemi')
    print("请求明文：", decrypted_xml)
    # 解析解密后的XML
    root = ET.fromstring(decrypted_xml)
    business_id = root.attrib.get('id')
    sxfk_pass = {"success" : True,"msg" : "成功"}
    sxfk_fail = {"success" : False,"msg" : "失败"}
    getsxfk_data = sxfk_pass
    # 加密响应
    encrypted_response = encrypt_decrypt(getsxfk_data, 'jiami')
    print("加密前的出参：", getsxfk_data)
    print("加密后的出参：", encrypted_response)