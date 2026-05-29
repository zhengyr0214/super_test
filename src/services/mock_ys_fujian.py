# -*- coding: utf-8 -*-
from super_test.qianshou.bianliang.fujian import *
from flask import Flask, request, render_template, jsonify, after_this_request
import xml.etree.ElementTree as ET
import json


def fujian_request():
    #打开福建.json文件
    with open('C:\\Users\Administrator\PycharmProjects\pythonProject3\千手\data\\fujian.json', 'r',encoding='utf-8') as file:
        #赋值给变量getNSRJCXX_data
        fujian_data = json.load(file)
        #获取请求报文中data
        xml_data = request.data.decode('UTF-8')
        # 解析XML数据
        root = ET.fromstring(xml_data)
        # 获取tran_id属性的值
        tran_id = root.find('{http://www.chinatax.gov.cn/dataspec}identity/{http://www.chinatax.gov.cn/dataspec}serviceId').text
        # 找到第一个点的索引
        first_dot_index = tran_id.find('.')
        # 提取第一个点之前的字符串
        substring = tran_id[:first_dot_index]
        if substring == "NSRJCXX":
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and NSRJCXX == "True":
                return fj_data
                print("请求入参：", root)
                print("响应出参：", NSRJCXX_data)
            elif fj_zkg == "True" and NSRJCXX == 'False':
                return 'NSRJCXX开关为关'
            elif fj_zkg  == "True" and NSRJCXX == 'other':
                return NSRJCXX_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'NSRXXKZ':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and NSRXXKZ == "True":
                return fj_data
            elif fj_zkg == "True" and NSRXXKZ == 'False':
                return 'NSRXXKZ开关为关'
            elif fj_zkg == "True" and NSRXXKZ == 'other':
                return NSRXXKZ_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'PZJGXX':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and PZJGXX == "True":
                return fj_data
            elif fj_zkg == "True" and PZJGXX == 'False':
                return 'PZJGXX开关为关'
            elif fj_zkg == "True" and PZJGXX == 'other':
                return PZJGXX_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'BGDJMX':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and BGDJMX == "True":
                return fj_data
            elif fj_zkg == "True" and BGDJMX == 'False':
                return 'BGDJMX开关为关'
            elif fj_zkg == "True" and BGDJMX == 'other':
                return BGDJMX_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'TZFXX':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and TZFXX == "True":
                return fj_data
            elif fj_zkg == "True" and TZFXX == 'False':
                return 'TZFXX开关为关'
            elif fj_zkg == "True" and TZFXX == 'other':
                return TZFXX_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'FZJGXX':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and FZJGXX == "True":
                return fj_data
            elif fj_zkg == "True" and FZJGXX == 'False':
                return 'FZJGXX开关为关'
            elif fj_zkg == "True" and FZJGXX == 'other':
                return FZJGXX_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'ZZJGXX':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and ZZJGXX == "True":
                return fj_data
            elif fj_zkg == "True" and ZZJGXX == 'False':
                return 'ZZJGXX开关为关'
            elif fj_zkg == "True" and ZZJGXX == 'other':
                return ZZJGXX_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'SSWFXWDJ':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and SSWFXWDJ == "True":
                return fj_data
            elif fj_zkg == "True" and SSWFXWDJ == 'False':
                return 'SSWFXWDJ开关为关'
            elif fj_zkg == "True" and SSWFXWDJ == 'other':
                return SSWFXWDJ_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'AJXX':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and AJXX == "True":
                return fj_data
            elif fj_zkg == "True" and AJXX == 'False':
                return 'AJXX开关为关'
            elif fj_zkg == "True" and AJXX == 'other':
                return AJXX_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'SBXX':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and SBXX == "True":
                return fj_data
            elif fj_zkg == "True" and SBXX == 'False':
                return 'SBXX_开关为关'
            elif fj_zkg == "True" and SBXX == 'other':
                return SBXX_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'YJSF':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and YJSF == "True":
                return fj_data
            elif fj_zkg == "True" and YJSF == 'False':
                return 'YJSF开关为关'
            elif fj_zkg == "True" and YJSF == 'other':
                return YJSF_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'XQYZCFZB':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and XQYZCFZB == "True":
                return fj_data
            elif fj_zkg == "True" and XQYZCFZB == 'False':
                return 'XQYZCFZB开关为关'
            elif fj_zkg == "True" and XQYZCFZB == 'other':
                return XQYZCFZB_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'XQYLRB':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and XQYLRB == "True":
                return fj_data
            elif fj_zkg == "True" and XQYLRB == 'False':
                return 'XQYLRB开关为关'
            elif fj_zkg == "True" and XQYLRB == 'other':
                return XQYLRB_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'YBNSR':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and YBNSR == "True":
                return fj_data
            elif fj_zkg == "True" and YBNSR == 'False':
                return 'YBNSR开关为关'
            elif fj_zkg == "True" and YBNSR == 'other':
                return YBNSR_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'XGMNSR':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and XGMNSR == "True":
                return fj_data
            elif fj_zkg == "True" and XGMNSR == 'False':
                return 'XGMNSR开关为关'
            elif fj_zkg == "True" and XGMNSR == 'other':
                return XGMNSR_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'NSRZGXXJGB':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and NSRZGXXJGB == "True":
                return fj_data
            elif fj_zkg == "True" and NSRZGXXJGB == 'False':
                return 'NSRZGXXJGB开关为关'
            elif fj_zkg == "True" and NSRZGXXJGB == 'other':
                return NSRZGXXJGB_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'ZLBSCJB':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and ZLBSCJB == "True":
                return fj_data
            elif fj_zkg == "True" and ZLBSCJB == 'False':
                return 'ZLBSCJB开关为关'
            elif fj_zkg == "True" and ZLBSCJB == 'other':
                return ZLBSCJB_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'QYZCFZB':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and QYZCFZB == "True":
                return fj_data
            elif fj_zkg == "True" and QYZCFZB == 'False':
                return 'QYZCFZB开关为关'
            elif fj_zkg == "True" and QYZCFZB == 'other':
                return QYZCFZB_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'QYLRB':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and QYLRB == "True":
                return fj_data
            elif fj_zkg == "True" and QYLRB == 'False':
                return 'QYLRB开关为关'
            elif fj_zkg == "True" and QYLRB == 'other':
                return QYLRB_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'YBQYZCFZB':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and YBQYZCFZB == "True":
                return fj_data
            elif fj_zkg == "True" and YBQYZCFZB == 'False':
                return 'YBQYZCFZB开关为关'
            elif fj_zkg == "True" and YBQYZCFZB == 'other':
                return YBQYZCFZB_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'YBQYLRB':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and YBQYLRB == "True":
                return fj_data
            elif fj_zkg == "True" and YBQYLRB == 'False':
                return 'YBQYLRB开关为关'
            elif fj_zkg == "True" and YBQYLRB == 'other':
                return YBQYLRB_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'XQYLRBNB':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and XQYLRBNB == "True":
                return fj_data
            elif fj_zkg == "True" and XQYLRBNB == 'False':
                return 'XQYLRBNB开关为关'
            elif fj_zkg == "True" and XQYLRBNB == 'other':
                return XQYLRBNB_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'XYDJ':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and XYDJ == "True":
                return fj_data
            elif fj_zkg == "True" and XYDJ == 'False':
                return 'XYDJ开关为关'
            elif fj_zkg == "True" and XYDJ == 'other':
                return XYDJ_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'NSRSQ':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and NSRSQ == "True":
                return fj_data
            elif fj_zkg == "True" and NSRSQ == 'False':
                return 'NSRSQ开关为关'
            elif fj_zkg == "True" and NSRSQ == 'other':
                return NSRSQ_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'DHNSRSQXX':
            fj_data = fujian_data[tran_id]['response']
            if fj_zkg == "True" and DHNSRSQXX == "True":
                return fj_data
            elif fj_zkg == "True" and DHNSRSQXX == 'False':
                return 'DHNSRSQXX开关为关'
            elif fj_zkg == "True" and DHNSRSQXX == 'other':
                return DHNSRSQXX_response_data_zdy
            else:
                return '未命中场景'
        else:
            return '未命中开关'