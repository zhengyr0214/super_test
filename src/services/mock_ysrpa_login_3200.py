# -*- coding: utf-8 -*-
from flask import Flask, request, render_template, jsonify, after_this_request
import xml.etree.ElementTree as ET
import json
from mock_kg.ysrpa_jiangsu import get_jiangsu_kaig
import logging
import time
import urllib.parse
import base64
from config.logging_config import setup_logging

# 在程序最开始配置日志
setup_logging(
    log_level=logging.DEBUG,
    log_dir="logs",
    console_output=True,
    file_output=True
)

logger = logging.getLogger(__name__)


def decode_vzoom(vzoom_string):
    """
    解码 vzoom 字符串：先 URL 解码，再 Base64 解码
    """
    # 1. 首先移除字符串中的换行符
    clean_string = vzoom_string.replace('\n', '')
    # 2. URL 解码
    url_decoded = urllib.parse.unquote(clean_string)
    # 3. Base64 解码
    base64_decoded = base64.b64decode(url_decoded)
    # 4. 将字节转换为字符串（假设是 UTF-8 编码）
    final_result = base64_decoded.decode('utf-8')

    return final_result


def encode_vzoom(plain_string):
    """
    编码字符串：先 Base64 编码，再 URL 编码
    """
    # 1. 将字符串转换为字节（UTF-8 编码）
    string_bytes = plain_string.encode('utf-8')
    # 2. Base64 编码
    base64_encoded = base64.b64encode(string_bytes).decode('utf-8')
    # 3. URL 编码
    url_encoded = urllib.parse.quote(base64_encoded)

    return url_encoded

def create_login_response(nsrsbh,lsh):
    try:
        vzoom  = "PHJlcXVlc3Q%2BPG5zcnNiaD45MTMyMDExOE1BMVdDQTE3NDg8L25zcnNiaD48bHBibT5hOWNkODY2\nMi0yMzAxLTQ0MDMtODk1MS1mYThmNmE1ZDQxMWY8L2xwYm0%2BPGZyempoPjQxMjcyMzE5OTMwMjAz\nMzc4MzwvZnJ6amg%2BPGZybWM%2B5Y%2By5a2f5a2fPC9mcm1jPjxuc3JtYz7ljZfkuqzpqbDmtL7nvZHn\nu5znp5HmioDmnInpmZDlhazlj7g8L25zcm1jPjx2em9vbWlkPkFpZFQ2MjMxN2E5OGU0YjBjYjEx\nOGNhYjNlYjk8L3Z6b29taWQ%2BPC9yZXF1ZXN0Pg=="
        data = decode_vzoom(vzoom)
        root = ET.fromstring(data)
        nsrsbh_element = root.find('nsrsbh')
        nsrmc_element = root.find('nsrmc')
        frmc_element = root.find('frmc')
        frzjh_element = root.find('frzjh')
        nsrsbh_element.text = nsrsbh
        nsrmc_element.text = "MOCK企业有限公司"
        frmc_element.text = "测试员"
        frzjh_element.text = "412723000000003783"
        # 将修改后的 XML 转换为字符串
        modified_xml = ET.tostring(root, encoding='utf-8').decode('utf-8')
        enc_data = encode_vzoom(modified_xml)

        return  {
            "code": "0",
            "msg": "登录成功！",
            "data": {
                "msg": "登录成功！",
                "nsrSwjgDm": None,
                "nsrmc": "MOCK企业有限公司",
                "ip": "120.16.1.21",
                "yxqq": "20250905",
                "userId": nsrsbh,
                "shuiYin_sydm": "1",
                "content": "已签署",
                "mac": "FA-16-3E-95-20-57",
                "url": f"https://xj.zhongboxin.com/xjian-tas-ui/pages/index/taxBack?lsh={lsh}",
                "token": "a9cd8662-2301-4403-8951-fa8f6a5d411f",
                "yxqz": 1788619418445,
                "nsrsbh": nsrsbh,
                "nsrdzdah": "null",
                "djxh": "10113201010000402952",
                "time": None,
                "JG": "0000",
                "vzoom": enc_data,
                "sqlx": "0"
            }
        }
    except Exception as e:
        logger.error("YSRPA-税局响应报文-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def get_login_3200():
    logger.info("YSRPA-江苏登录-开始处理请求")
    try:
        request_data = request.get_json()
        logger.debug("YSRPA-江苏登录-接收入参：%s", request_data)
        nsrsbh = request_data['data'].get('tax_number')
        lsh = request_data['data'].get('business_serial_number')
        Response_dict = create_login_response(nsrsbh,lsh)
        time.sleep(1)
        data = request_data.get('data', {})
        sms_code = data.get('sms_code')
        response_data_pass = json.dumps(Response_dict, ensure_ascii=False)
        response_data_fail = '{"code": "-1", "msg": "失败","data":""}'
        rpa_zkg = get_jiangsu_kaig("rpa_zkg")
        rpa_js_kg = get_jiangsu_kaig("rpa_js_kg")
        rpa_js_login =get_jiangsu_kaig("rpa_js_login")
        rpa_js_login_response_data_zdy = get_jiangsu_kaig("rpa_js_login_response_data_zdy")
        if rpa_zkg == "True" and rpa_js_kg == "True" and rpa_js_login == "True":
            response = response_data_pass
            logger.info("YSRPA-江苏登录-处理完成！响应内容如下：%s", response)
            return response
        elif rpa_zkg == "True" and rpa_js_kg == "True" and rpa_js_login == "False":
            response = response_data_fail
            logger.info("YSRPA-江苏登录-处理完成！响应内容如下：%s", response)
            return response
        elif rpa_zkg == "True" and rpa_js_kg == "False":
            response = response_data_fail
            logger.info("YSRPA-江苏登录-处理完成！响应内容如下：%s", response)
            return response
        elif rpa_zkg == "False" and rpa_js_kg == "False":
            response = response_data_fail
            logger.info("YSRPA-江苏登录-处理完成！响应内容如下：%s", response)
            return response
        elif rpa_zkg == "False" and rpa_js_kg == "True":
            response = response_data_fail
            logger.info("YSRPA-江苏登录-处理完成！响应内容如下：%s", response)
            return response
        elif rpa_zkg == "True" and rpa_js_kg == "True" and rpa_js_login == "other":
            response = rpa_js_login_response_data_zdy
            logger.info("YSRPA-江苏登录-处理完成！响应内容如下：%s", response)
            return response
        else:
            response = response_data_fail
            logger.info("YSRPA-江苏登录-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("YSRPA-江苏登录-捕获异常！异常原因为：%s", e)
        return "程序出错了！"