# -*- coding: utf-8 -*-
from super_test.qianshou.bianliang.xiamen import *
from flask import Flask, request, render_template, jsonify, after_this_request
import xml.etree.ElementTree as ET
import json


def xiamen_request():
    #打开厦门.json文件
    with open('C:\\Users\Administrator\PycharmProjects\pythonProject3\千手\data\\xiamen.json', 'r',encoding='utf-8') as file:
        #赋值给变量xiamen_data
        get_data = json.load(file)
        #print(get_data)
        #获取请求报文中data
        xml_data = request.data.decode('GBK')
        print(xml_data)
        # 解析XML数据
        root = ET.fromstring(xml_data)
        print(root)
        # 获取tran_id属性的值
        tran_id = root.find('qqlx').text
        print(tran_id)
        dqjk_dq_data = get_data['loanForward']
        dqjk_sm_data = get_data['loanBack']
        if xm_zkg == "True" and dqjk == "True":
            if tran_id == '0':
                print("请求入参：", xml_data)
                print("响应出参：", dqjk_dq_data)
                return dqjk_dq_data
            elif tran_id == '1':
                print("请求入参：", xml_data)
                print("响应出参：", dqjk_sm_data)
                return dqjk_sm_data
            else:
                print("请求入参：", xml_data)
                print("响应出参：", dqjk_dq_data)
                return dqjk_dq_data
        elif xm_zkg == "True" and dqjk == 'False':
            return 'cxssxx开关为关'
        elif xm_zkg  == "True" and dqjk == 'other':
            return dqjk_response_data_zdy
        else:
            return '未命中场景'