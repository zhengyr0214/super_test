# -*- coding: utf-8 -*-
from super_test.qianshou.bianliang.shenzhen import *
from flask import Flask, request, render_template, jsonify, after_this_request
import xml.etree.ElementTree as ET
import json

def shenzhen_request():
    #打开深圳.json文件
    with open('C:\\Users\Administrator\PycharmProjects\pythonProject3\千手\data\\shenzhen.json', 'r',encoding='utf-8') as file:
        #赋值给变量getNSRJCXX_data
        get_data = json.load(file)
        #获取请求报文中data
        xml_data = request.data.decode('utf-8')
        # 解析XML数据
        root = ET.fromstring(xml_data)
        # 获取id属性的值
        head = root.find('head')
        # 获取tran_id属性的值
        tran_id = head.find('tran_id').text
        # 找到最后一个点的位置
        last_dot_index = tran_id.rfind('.')
        # 提取最后一个点之后的字符串
        substring = tran_id[last_dot_index + 1:]
        if substring == "cxssxx":
            cxssxx_data = get_data['getData01']
            if sz_zkg == "True" and cxssxx == "True":
                print("请求入参：", xml_data)
                print("响应出参：", cxssxx_data)
                return cxssxx_data
            elif sz_zkg == "True" and cxssxx == 'False':
                return 'cxssxx开关为关'
            elif sz_zkg  == "True" and cxssxx == 'other':
                return cxssxx_response_data_zdy
            else:
                return '未命中场景'
        else:
            return '未命中开关'