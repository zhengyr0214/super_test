# -*- coding: utf-8 -*-
from time import sleep
import requests
import time
import unittest
import json
import logging
import base64
import pandas as pd
from datetime import datetime, date
from test_case.jnnsyh_jiajiemi import *

# 创建日志记录器
logger = logging.getLogger(__name__)
# 设置日志级别
logger.setLevel(logging.DEBUG)
# 创建日志处理器（输出到控制台）
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.DEBUG)
# 创建日志处理器（输出到文件）
file_handler = logging.FileHandler('app.log')
file_handler.setLevel(logging.DEBUG)

# 设置日志格式
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console_handler.setFormatter(formatter)
file_handler.setFormatter(formatter)

# 将日志处理器添加到记录器
logger.addHandler(console_handler)
logger.addHandler(file_handler)

name = "接口_江南农商银行_订单状态"

request_data = {
    "appId": "e392562e88c94e1a98558d05924e48e1",
    "timestamp": "1744791827304",
    "sign": "c3b5c5a4e257c595d97bd97550328614b5248f14ed3952514bda6639aa0049f7",
    "content": "UsC19iNOUVlcjKcoHXl+8fRfQzndc87hPvLFwpVl8NVKtMWO8wGYi/J46wp+yT3f"
}


def run_jk_jnnsyh_orderstatus_test():
    try:
        start_time = datetime.now()
        response = requests.post('http://test.shujiankeji.cn/xjian-front/api/order/orderStatus',json=request_data)
        data_json = response.json()
        data = data_json['data']
        jiemi_data = encrypt_decrypt(data)
        jiemi_data_json = json.loads(jiemi_data)
        print(jiemi_data_json)
        authtime_str = jiemi_data_json['authList']['authTime']
        orderMsg  = jiemi_data_json['authList']['orderMsg']
        orderStatus = jiemi_data_json['authList']['orderStatus']
        authtime = datetime.strptime(authtime_str, '%Y-%m-%d %H:%M:%S')
        logger.info("最近一笔授权时间为：%s",authtime)
        today_zero = datetime.combine(date.today(), datetime.min.time())
        if authtime > today_zero:
            jg = "通过"
        else:
            jg = f"最近一笔授权时间为：{authtime}"

        assert jg == "通过" and orderMsg == "授权成功" and orderStatus == "1000", "断言失败,当天无授权记录"
        end_time = datetime.now()
        oktime = end_time - start_time
        total_seconds = oktime.total_seconds()  # 转换为秒
        formatted_seconds = f"{total_seconds:.2f}"  # 保留两位小数
        # 格式化为指定格式：yyyy-mm-dd hh24:mi:ss
        formatted_time = end_time.strftime('%Y-%m-%d %H:%M:%S')

        return {
            "title": name,
            "duanyan": f"短信发送断言通过,最近一笔授权时间：{authtime},授权状态：{orderStatus},授权描述：{orderMsg}",
            "success": "true",
            "oktime": formatted_seconds,
            "datetime": formatted_time,
            "message":"通过"
        }

    except AssertionError as e:
        logger.error("AssertionError：", e)
        end_time = datetime.now()
        oktime = end_time - start_time
        total_seconds = oktime.total_seconds()  # 转换为秒
        formatted_seconds = f"{total_seconds:.2f}"  # 保留两位小数
        # 格式化为指定格式：yyyy-mm-dd hh24:mi:ss
        formatted_time = end_time.strftime('%Y-%m-%d %H:%M:%S')
        return {
                "title": name,
                "duanyan": f"提交授权断言不通过,响应结果：{e}",
                "success": "false",
                "oktime": formatted_seconds,
                "datetime": formatted_time,
                "message":"不通过"
            }
    except TypeError as e:
        logger.error("TypeError：", e)
        end_time = datetime.now()
        oktime = end_time - start_time
        total_seconds = oktime.total_seconds()  # 转换为秒
        formatted_seconds = f"{total_seconds:.2f}"  # 保留两位小数
        # 格式化为指定格式：yyyy-mm-dd hh24:mi:ss
        formatted_time = end_time.strftime('%Y-%m-%d %H:%M:%S')
        return {
                "title": name,
                "duanyan": f"提交授权断言不通过,响应结果：{e}",
                "success": "false",
                "oktime": formatted_seconds,
                "datetime": formatted_time,
                "message":"不通过"
            }

    except Exception as e:
        logger.error("Exception：", e)
        end_time = datetime.now()
        oktime = end_time - start_time
        total_seconds = oktime.total_seconds()  # 转换为秒
        formatted_seconds = f"{total_seconds:.2f}"  # 保留两位小数
        # 格式化为指定格式：yyyy-mm-dd hh24:mi:ss
        formatted_time = end_time.strftime('%Y-%m-%d %H:%M:%S')
        return {
                "title": name,
                "duanyan": f"提交授权断言不通过,响应结果：{e}",
                "success": "false",
                "oktime": formatted_seconds,
                "datetime": formatted_time,
                "message":"不通过"
            }


