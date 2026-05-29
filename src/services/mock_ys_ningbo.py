# -*- coding: utf-8 -*-
from super_test.qianshou.bianliang.ningbo import *
from flask import Flask, request, render_template, jsonify, after_this_request
import xml.etree.ElementTree as ET
import json

def ningbo_request():
    #打开宁波.json文件
    with open('C:\\Users\Administrator\PycharmProjects\pythonProject3\千手\data\\ningbo.json', 'r',encoding='utf-8') as file:
        #赋值给变量getNSRJCXX_data
        get_data = json.load(file)
        #获取请求报文中data
        xml_data = request.data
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
        if substring == "qysqxxQuery":
            qysqxxQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and qysqxxQuery == "True":
                return qysqxxQuery_data
                print("请求入参：", root)
                print("响应出参：", qysqxxQuery_data)
            elif nb_zkg == "True" and qysqxxQuery == 'False':
                return 'qysqxxQuery开关为关'
            elif nb_zkg  == "True" and qysqxxQuery == 'other':
                return qysqxxQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'nsrjcxxQuery':
            nsrjcxxQuery = get_data[tran_id]['response']
            if nb_zkg == "True" and nsrjcxxQuery == "True":
                return nsrjcxxQuery
            elif nb_zkg == "True" and nsrjcxxQuery == 'False':
                return 'nsrjcxxQuery开关为关'
            elif nb_zkg == "True" and nsrjcxxQuery == 'other':
                return nsrjcxxQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'nsrxxkzQuery':
            nsrxxkzQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and nsrxxkzQuery == "True":
                return nsrxxkzQuery_data
            elif nb_zkg == "True" and nsrxxkzQuery == 'False':
                return 'nsrxxkzQuery开关为关'
            elif nb_zkg == "True" and nsrxxkzQuery == 'other':
                return nsrxxkzQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'pzjgxxQuery':
            pzjgxxQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and pzjgxxQuery == "True":
                return pzjgxxQuery_data
            elif nb_zkg == "True" and pzjgxxQuery == 'False':
                return 'pzjgxxQuery开关为关'
            elif nb_zkg == "True" and pzjgxxQuery == 'other':
                return pzjgxxQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'bgdjmxQuery':
            bgdjmxQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and bgdjmxQuery == "True":
                return bgdjmxQuery_data
            elif nb_zkg == "True" and bgdjmxQuery == 'False':
                return 'bgdjmxQuery开关为关'
            elif nb_zkg == "True" and bgdjmxQuery == 'other':
                return bgdjmxQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'tzfxxQuery':
            tzfxxQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and tzfxxQuery == "True":
                return tzfxxQuery_data
            elif nb_zkg == "True" and tzfxxQuery == 'False':
                return 'tzfxxQuery开关为关'
            elif nb_zkg == "True" and tzfxxQuery == 'other':
                return tzfxxQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'fzjgxxQuery':
            fzjgxxQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and fzjgxxQuery == "True":
                return fzjgxxQuery_data
            elif nb_zkg == "True" and fzjgxxQuery == 'False':
                return 'fzjgxxQuery开关为关'
            elif nb_zkg == "True" and fzjgxxQuery == 'other':
                return fzjgxxQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'sbxxQuery':
            sbxxQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and sbxxQuery == "True":
                return sbxxQuery_data
            elif nb_zkg == "True" and sbxxQuery == 'False':
                return 'sbxxQuery开关为关'
            elif nb_zkg == "True" and sbxxQuery == 'other':
                return sbxxQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'ybnsrQuery':
            ybnsrQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and ybnsrQuery == "True":
                return ybnsrQuery_data
            elif nb_zkg == "True" and ybnsrQuery == 'False':
                return 'ybnsrQuery开关为关'
            elif nb_zkg == "True" and ybnsrQuery == 'other':
                return ybnsrQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'xgmnsrQuery':
            xgmnsrQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and xgmnsrQuery == "True":
                return xgmnsrQuery_data
            elif nb_zkg == "True" and xgmnsrQuery == 'False':
                return 'xgmnsrQuery开关为关'
            elif nb_zkg == "True" and xgmnsrQuery == 'other':
                return xgmnsrQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'zlbscjbQuery':
            zlbscjbQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and zlbscjbQuery == "True":
                return zlbscjbQuery_data
            elif nb_zkg == "True" and zlbscjbQuery == 'False':
                return 'zlbscjbQuery开关为关'
            elif nb_zkg == "True" and zlbscjbQuery == 'other':
                return zlbscjbQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'qyzcfzbQuery':
            qyzcfzbQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and qyzcfzbQuery == "True":
                return qyzcfzbQuery_data
            elif nb_zkg == "True" and qyzcfzbQuery == 'False':
                return 'qyzcfzbQuery开关为关'
            elif nb_zkg == "True" and qyzcfzbQuery == 'other':
                return qyzcfzbQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'qylrbQuery':
            qylrbQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and qylrbQuery == "True":
                return qylrbQuery_data
            elif nb_zkg == "True" and qylrbQuery == 'False':
                return 'qylrbQuery开关为关'
            elif nb_zkg == "True" and qylrbQuery == 'other':
                return qylrbQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'ybqyzcfzbQuery':
            ybqyzcfzbQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and ybqyzcfzbQuery == "True":
                return ybqyzcfzbQuery_data
            elif nb_zkg == "True" and ybqyzcfzbQuery == 'False':
                return 'ybqyzcfzbQuery开关为关'
            elif nb_zkg == "True" and ybqyzcfzbQuery == 'other':
                return ybqyzcfzbQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'ybqylrbQuery':
            ybqylrbQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and ybqylrbQuery == "True":
                return ybqylrbQuery_data
            elif nb_zkg == "True" and ybqylrbQuery == 'False':
                return 'ybqylrbQuery开关为关'
            elif nb_zkg == "True" and ybqylrbQuery == 'other':
                return ybqylrbQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'xqyzcfzbQuery':
            xqyzcfzbQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and xqyzcfzbQuery == "True":
                return xqyzcfzbQuery_data
            elif nb_zkg == "True" and xqyzcfzbQuery == 'False':
                return 'xqyzcfzbQuery开关为关'
            elif nb_zkg == "True" and xqyzcfzbQuery == 'other':
                return xqyzcfzbQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'xqylrbQuery':
            xqylrbQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and xqylrbQuery == "True":
                return xqylrbQuery_data
            elif nb_zkg == "True" and xqylrbQuery == 'False':
                return 'xqylrbQuery开关为关'
            elif nb_zkg == "True" and xqylrbQuery == 'other':
                return xqylrbQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'xqylrbnbQuery':
            xqylrbnbQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and xqylrbnbQuery == "True":
                return xqylrbnbQuery_data
            elif nb_zkg == "True" and xqylrbnbQuery == 'False':
                return 'xqylrbnbQuery开关为关'
            elif nb_zkg == "True" and xqylrbnbQuery == 'other':
                return xqylrbnbQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'qyzsxxQuery':
            qyzsxxQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and qyzsxxQuery == "True":
                return qyzsxxQuery_data
            elif nb_zkg == "True" and qyzsxxQuery == 'False':
                return 'qyzsxxQuery开关为关'
            elif nb_zkg == "True" and qyzsxxQuery == 'other':
                return qyzsxxQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'xydjQuery':
            xydjQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and xydjQuery == "True":
                return xydjQuery_data
            elif nb_zkg == "True" and xydjQuery == 'False':
                return 'xydjQuery开关为关'
            elif nb_zkg == "True" and xydjQuery == 'other':
                return xydjQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'qyqsxxQuery':
            qyqsxxQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and qyqsxxQuery == "True":
                return qyqsxxQuery_data
            elif nb_zkg == "True" and qyqsxxQuery == 'False':
                return 'qyqsxxQuery开关为关'
            elif nb_zkg == "True" and qyqsxxQuery == 'other':
                return qyqsxxQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'qywfwzQuery':
            qywfwzQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and qywfwzQuery == "True":
                return qywfwzQuery_data
            elif nb_zkg == "True" and qywfwzQuery == 'False':
                return 'qywfwzQuery开关为关'
            elif nb_zkg == "True" and qywfwzQuery == 'other':
                return qywfwzQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'gtscjynssbQuery':
            gtscjynssbQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and gtscjynssbQuery == "True":
                return gtscjynssbQuery_data
            elif nb_zkg == "True" and gtscjynssbQuery == 'False':
                return 'gtscjynssbQuery开关为关'
            elif nb_zkg == "True" and gtscjynssbQuery == 'other':
                return gtscjynssbQuery_response_data_zdy
            else:
                return '未命中场景'
        elif substring == 'ajxxQuery':
            ajxxQuery_data = get_data[tran_id]['response']
            if nb_zkg == "True" and ajxxQuery == "True":
                return ajxxQuery_data
            elif nb_zkg == "True" and ajxxQuery == 'False':
                return 'ajxxQuery开关为关'
            elif nb_zkg == "True" and ajxxQuery == 'other':
                return ajxxQuery_response_data_zdy
            else:
                return '未命中场景'
        else:
            return '未命中开关'