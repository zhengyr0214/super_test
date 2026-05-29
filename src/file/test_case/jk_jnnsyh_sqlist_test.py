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

name = "接口_江南农商银行_全部授权列表"

data = {
    "appId": "e392562e88c94e1a98558d05924e48e1",
    "timestamp": "1753235252068",
    "sign": "7b08eee7bd31ee195b4e6f61bc510501e1b5a953140949206b1cb319e85d7289",
    "content": "geuykh77HlUQxg0dH+h9fQ=="
}


def run_jk_jnnsyh_sqlist_test():
    try:
        start_time = datetime.now()
        response = requests.post('http://test.shujiankeji.cn/xjian-front/api/auth/queryRecords',json=data)
        #requests 会自动用 latin-1 解码成 str，我们先还原成 bytes
        raw_bytes = response.content  # 或者 resp.text.encode('latin-1')
        #重新编码成 base64
        b64_str = base64.b64encode(raw_bytes).decode('ascii')
        end_time = datetime.now()
        oktime = end_time - start_time
        total_seconds = oktime.total_seconds()  # 转换为秒
        formatted_seconds = f"{total_seconds:.2f}"  # 保留两位小数
        # 格式化为指定格式：yyyy-mm-dd hh24:mi:ss
        formatted_time = end_time.strftime('%Y-%m-%d %H:%M:%S')
        with open('/home/tdops/python/super_test_new/src/file/江南农商银行_接口_全部授权列表.xlsx', 'wb') as f:
            f.write(base64.b64decode(b64_str))
        df = pd.read_excel('/home/tdops/python/super_test_new/src/file/江南农商银行_接口_全部授权列表.xlsx', sheet_name=0)
        last_record = df.iloc[-1]  # 取最后一行（Series）
        auth_time = pd.to_datetime(last_record['授权时间'], errors='coerce')  # 容错写法
        logger.info("最近一笔授权时间为：%s",auth_time)
        today_zero = datetime.combine(date.today(), datetime.min.time())
        if auth_time > today_zero:
            jg = "通过"
        else:
            jg = f"最近一笔授权时间为：{auth_time}"

        assert jg == "通过", jg

        return {
                    "title": name,
                    "duanyan": f"获取授权列表断言通过,最近一笔授权时间：{auth_time}",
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


