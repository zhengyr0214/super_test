# -*- coding: utf-8 -*-
import requests
from flask import Flask,request,g
import json
import logging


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


app_id = None
timestamp = None
sign = None
content = None
nsrsbh = None


test_secretKey = "MKeLr4QTxyAHc2E65+EzAQ=="
kaifa_secretKey = "LfElxwZRbM+yHu3df5tkFw=="
test_key = "04C7C7CB679EAF91A9E547DB4E6967E5EE551AA655DB5A988CB51C6012F80EDA0FC574E57017AB88DE8A101E4E515FAF9DCC943257D3BFC7C3C7A2D1F89FFA74AF"

def jiema(str):
    global nsrsbh
    data = {"mock_data":str,"secretKey":test_secretKey,"type": "jiemi"}
    response = requests.post("http://119.29.173.141:8086/util/zbx/jjm", json=data)
    response_json = json.loads(response.text)
    nsrsbh = response_json['nsrsbh']
    logger.debug(response_json)
    return response_json



def qingdao_jiami(qlyh_qdyzm):
    qingdao_data = {
        "taxContent": "<?xml version=\"1.0\" encoding=\"UTF-8\"?><service><head><tran_id>sendcodes</tran_id><channel_id>YHDM</channel_id><tran_seq>4861e0d6b65e4d8aad0caa191fb63f70</tran_seq><status>00</status></head><body><success>00</success><msg>接收成功</msg></body></service>",
        "extField": None
    }
    data = {"mock_data":qingdao_data,"secretKey":test_secretKey,"type": "jiami"}
    logger.debug("组装加密报文：%s", data)
    response = requests.post("http://119.29.173.141:8086/util/zbx/jjm", json=data)
    logger.debug("请求加密接口响应结果：%s", response.text)
    jiamihou_data = response.text
    response_pass = {"code": "00000000","message": "发送成功","mock_data":jiamihou_data}
    response_error = {"code": "99999999", "message": "发送失败", "mock_data": None}
    response_data = None
    if qlyh_qdyzm == "True":
        response_data = response_pass
    elif qlyh_qdyzm == "False":
        response_data = response_error
    response_pass_json = json.dumps(response_data, indent=4, ensure_ascii=False)
    return response_pass_json




from super_test.qianshou.kg import qlyh
def qlyh_yzm():
    global appId, timestamp, sign, content
    qlyh_zkg = qlyh.get_kg("qlyh_zkg")
    qlyh_qdyzm = qlyh.get_kg("qlyh_qdyzm")
    qlyh_qdyzm_response_data_zdy = qlyh.get_kg("qlyh_qdyzm_response_data_zdy")
    # 获取请求数据
    request_data = request.get_json()
    logger.info("请求入参：%s", request_data)
    appId = request_data['appId']
    logger.debug("获取入参appId：%s", appId)
    timestamp = request_data['timestamp']
    logger.debug("获取入参timestamp：%s", timestamp)
    sign = request_data['sign']
    logger.debug("获取入参sign：%s", sign)
    content = request_data['content']
    jiemi_data = jiema(content)
    logger.debug("调用jiemi方法解密，传入密文：%s", content)
    logger.debug("解密后的结果：%s", jiemi_data)
    areaCode = jiemi_data['areaCode']
    logger.debug("获取解密后的areaCode：%s", areaCode)
    if areaCode == "3702" and qlyh_zkg == "True" and qlyh_qdyzm == "True":
        jiami_data = qingdao_jiami(qlyh_qdyzm)
        logger.debug("当前开关为：%s,返回成功结果！调用青岛jiami方法加密，传入明文：%s", qlyh_qdyzm, jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif areaCode == "3702" and qlyh_zkg == "False":
        jiami_data = qingdao_jiami(qlyh_zkg)
        logger.debug("当前开关为：%s,返回失败结果！调用青岛jiami方法加密，传入明文：%s", qlyh_zkg, jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif areaCode == "3702" and qlyh_zkg == "True" and qlyh_qdyzm == "False":
        jiami_data = qingdao_jiami(qlyh_qdyzm)
        logger.debug("当前开关为：%s,返回失败结果！调用青岛jiami方法加密，传入明文：%s", qlyh_qdyzm, jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif areaCode == "3702" and qlyh_zkg == "True" and qlyh_qdyzm == "other":
        jiami_data = qingdao_jiami(qlyh_qdyzm)
        logger.debug("当前开关为：%s,返回失败结果！调用青岛jiami方法加密，传入明文：%s", qlyh_qdyzm, jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
    return "areaCode不等于3702"
