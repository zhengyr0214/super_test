# -*- coding: utf-8 -*-
from super_test.qianshou.bianliang.guangdong import *
from flask import Flask, request, render_template, jsonify, after_this_request
import xml.etree.ElementTree as ET
import json

def guangdong_request():
    #打开广东.json文件
    with open('C:\\Users\Administrator\PycharmProjects\pythonProject3\千手\data\\guangdong.json', 'r',encoding='utf-8') as file:
        #赋值给变量xiamen_data
        get_data = json.load(file)
        #获取请求报文中data
        xml_data = request.data.decode('utf-8')
        # 解析XML数据
        root = ET.fromstring(xml_data)
        head = root.find('head')
        # 获取tran_id属性的值
        tran_id = head.find('_api_name').text
        # 找到最后一个点的位置
        last_dot_index = tran_id.rfind('.')
        # 提取最后一个点之后的字符串
        substring = tran_id[last_dot_index + 1:]
        dqjk_dq_data = get_data[tran_id]['body']
        if substring == 'proNsrJrCpYyxx':
            if gd_zkg == "True" and proNsrJrCpYyxx == "True":
                return dqjk_dq_data
            elif gd_zkg == "True" and proNsrJrCpYyxx == 'False':
                return 'proNsrJrCpYyxx开关为关'
            elif gd_zkg  == "True" and proNsrJrCpYyxx == 'other':
                return proNsrJrCpYyxx_response_data_zdy
        elif substring == 'proNsrNsrsqzt':
            if gd_zkg == "True" and proNsrNsrsqzt == "True":
                return dqjk_dq_data
            elif gd_zkg == "True" and proNsrNsrsqzt == 'False':
                return 'proNsrNsrsqzt开关为关'
            elif gd_zkg == "True" and proNsrNsrsqzt == 'other':
                return proNsrNsrsqzt_response_data_zdy
        elif substring == 'proNsrSqSsxx':
            if gd_zkg == "True" and proNsrSqSsxx == "True":
                return dqjk_dq_data
            elif gd_zkg == "True" and proNsrSqSsxx == 'False':
                return 'proNsrJrCpYyxx开关为关'
            elif gd_zkg == "True" and proNsrSqSsxx == 'other':
                return proNsrSqSsxx_response_data_zdy
        else:
            return '未命中场景'