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
lsh = None


test_secretKey = "MKeLr4QTxyAHc2E65+EzAQ=="
kaifa_secretKey = "LfElxwZRbM+yHu3df5tkFw=="
test_key = "04C7C7CB679EAF91A9E547DB4E6967E5EE551AA655DB5A988CB51C6012F80EDA0FC574E57017AB88DE8A101E4E515FAF9DCC943257D3BFC7C3C7A2D1F89FFA74AF"

def jiema(str):
    global nsrsbh,lsh
    data = {"data":str,"secretKey":test_secretKey,"type": "jiemi"}
    response = requests.post("http://119.29.173.141:8086/util/zbx/jjm", json=data)
    response_json = json.loads(response.text)
    logger.debug("解密后的报文：%s",response_json)
    nsrsbh = response_json['nsrsbh']
    logger.debug(response_json)
    return response_json

def shandong_jiami(qlyh_sdqx):
    shandong_data = {
        "shxydm": nsrsbh,
        "frmc": "山东法人名称",
        "frzjhm": "370102200506063701",
        "nsrmc": "山东企业名称",
        "frdhhm": "18102020202",
        "cleanTime": "2025-03-16 10:00:00",
        "cleanStatus": "00000000",
        "cleanMsg": "清洗成功",
    }

    data = {"data":shandong_data,"secretKey":test_secretKey,"type": "jiami"}
    logger.debug("组装加密报文：%s", data)
    response = requests.post("http://119.29.173.141:8086/util/zbx/jjm", json=data)
    logger.debug("请求加密接口响应结果：%s", response.text)
    jiamihou_data = response.text
    response_pass = {"code": "00000000","message": "请求成功","data":jiamihou_data}
    response_error = {"code": "99999999", "message": "无清洗记录", "data": None}
    response_data = None
    if qlyh_sdqx == "True":
        response_data = response_pass
    elif qlyh_sdqx == "False":
        response_data = response_error
    response_pass_json = json.dumps(response_data, indent=4, ensure_ascii=False)
    return response_pass_json


def qingdao_jiami(qlyh_qdqx):
    qingdao_data = {
        "shxydm": nsrsbh,
        "frmc": "青岛法人名称",
        "frzjhm": "370202200506063702",
        "nsrmc": "青岛企业名称",
        "frdhhm": "18102020202",
        "cleanTime": "2025-03-16 10:00:00",
        "cleanStatus": "00000000",
        "cleanMsg": "清洗成功",
    }
    data = {"data":qingdao_data,"secretKey":test_secretKey,"type": "jiami"}
    logger.debug("组装加密报文：%s", data)
    response = requests.post("http://119.29.173.141:8086/util/zbx/jjm", json=data)
    logger.debug("请求加密接口响应结果：%s", response.text)
    jiamihou_data = response.text
    response_pass = {"code": "00000000","message": "请求成功","data":jiamihou_data}
    response_error = {"code": "99999999", "message": "无清洗记录", "data": None}
    response_data = None
    if qlyh_qdqx == "True":
        response_data = response_pass
    elif qlyh_qdqx == "False":
        response_data = response_error
    response_pass_json = json.dumps(response_data, indent=4, ensure_ascii=False)
    return response_pass_json


def tianjin_jiami(qlyh_tjqx):
    tianjin_data = {
        "shxydm": nsrsbh,
        "frmc": "天津法人名称",
        "frzjhm": "120802200506061221",
        "nsrmc": "天津企业名称",
        "frdhhm": "18102020202",
        "cleanTime": "2025-03-16 10:00:00",
        "cleanStatus": "00000000",
        "cleanMsg": "清洗成功",
    }
    data = {"data": tianjin_data, "secretKey": test_secretKey, "type": "jiami"}
    logger.debug("组装加密报文：%s", data)
    response = requests.post("http://119.29.173.141:8086/util/zbx/jjm", json=data)
    logger.debug("请求加密接口响应结果：%s", response.text)
    jiamihou_data = response.text
    response_pass = {"code": "00000000","message": "请求成功","data":jiamihou_data}
    response_error = {"code": "99999999", "message": "无清洗记录", "data": None}
    response_data = None
    if qlyh_tjqx == "True":
        response_data = response_pass
    elif qlyh_tjqx == "False":
        response_data = response_error
    response_pass_json = json.dumps(response_data, indent=4, ensure_ascii=False)
    return response_pass_json




from mock_bianliang.qlyh import qlyh
def qlyh_qx():
    global appId,timestamp,sign,content
    qlyh_zkg = kaig_yh_qilu.get_kg("qlyh_zkg")
    qlyh_sdqx = kaig_yh_qilu.get_kg("qlyh_sdqx")
    qlyh_qdqx = kaig_yh_qilu.get_kg("qlyh_qdqx")
    qlyh_tjqx = kaig_yh_qilu.get_kg("qlyh_tjqx")
    qlyh_sdqx_response_data_zdy = kaig_yh_qilu.get_kg("qlyh_sdqx_response_data_zdy")
    qlyh_qdqx_response_data_zdy = kaig_yh_qilu.get_kg("qlyh_qdqx_response_data_zdy")
    qlyh_tjqx_response_data_zdy = kaig_yh_qilu.get_kg("qlyh_tjqx_response_data_zdy")
    # 获取请求数据
    request_data = request.get_data()
    logger.info("调用清洗方法，请求入参：%s",request_data)
    # 将字节数据解码为字符串
    data_str = request_data.decode("utf-8")
    logger.debug("将字节数据解码为字符串：%s",data_str)
    # 将字符串转成json
    data_json = json.loads(data_str)
    logger.debug("将字符串转成json：%s", data_json)
    appId = data_json['appId']
    logger.debug("获取入参appId：%s",appId)
    timestamp = data_json['timestamp']
    logger.debug("获取入参timestamp：%s",timestamp)
    sign = data_json['sign']
    logger.debug("获取入参sign：%s", sign)
    content = data_json['content']
    jiemi_data = jiema(content)
    logger.debug("调用jiemi方法解密，传入密文：%s", content)
    logger.debug("解密后的结果：%s", jiemi_data)
    areaCode = jiemi_data['areaCode']
    logger.debug("获取解密后的areaCode：%s", areaCode)
    if areaCode == "3702" and qlyh_zkg == "True" and qlyh_qdqx == "True":
        jiami_data = qingdao_jiami(qlyh_qdqx)
        logger.debug("当前开关为：%s,返回成功结果！调用青岛jiami方法加密，传入明文：%s", qlyh_qdqx, jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif areaCode == "3702" and qlyh_zkg == "False":
        jiami_data = qingdao_jiami(qlyh_zkg)
        logger.debug("当前开关为：%s,返回失败结果！调用青岛jiami方法加密，传入明文：%s", qlyh_zkg, jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif areaCode == "3702" and qlyh_zkg == "True" and qlyh_qdqx == "False":
        jiami_data = qingdao_jiami(qlyh_qdqx)
        logger.debug("当前开关为：%s,返回失败结果！调用青岛jiami方法加密，传入明文：%s", qlyh_qdqx, jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif areaCode == "3702" and qlyh_zkg == "True" and qlyh_qdqx == "other":
        jiami_data = qingdao_jiami(qlyh_qdqx)
        logger.debug("当前开关为：%s,返回失败结果！调用青岛jiami方法加密，传入明文：%s", qlyh_qdqx, jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif areaCode == "3700" and qlyh_zkg == "True" and qlyh_sdqx == "True":
        jiami_data = shandong_jiami(qlyh_sdqx)
        logger.debug("当前开关为：%s,返回成功结果！调用山东jiami方法加密，传入明文：%s", qlyh_sdqx, jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif areaCode == "3700" and qlyh_zkg == "False":
        jiami_data = shandong_jiami(qlyh_zkg)
        logger.debug("当前开关为：%s,返回失败结果！调用山东jiami方法加密，传入明文：%s", qlyh_zkg, jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif areaCode == "3700" and qlyh_zkg == "True" and qlyh_sdqx == "False":
        jiami_data = shandong_jiami(qlyh_sdqx)
        logger.debug("当前开关为：%s,返回失败结果！调用山东jiami方法加密，传入明文：%s", qlyh_sdqx, jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif areaCode == "3700" and qlyh_zkg == "True" and qlyh_sdqx == "other":
        jiami_data = shandong_jiami(qlyh_sdqx)
        logger.debug("当前开关为：%s,返回失败结果！调用山东jiami方法加密，传入明文：%s", qlyh_sdqx, jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif areaCode == "1200" and qlyh_zkg == "True" and qlyh_tjqx == "True":
        jiami_data = tianjin_jiami(qlyh_tjqx)
        logger.debug("当前开关为：%s,返回成功结果！调用天津jiami方法加密，传入明文：%s", qlyh_tjqx, jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif areaCode == "1200" and qlyh_zkg == "False":
        jiami_data = tianjin_jiami(qlyh_zkg)
        logger.debug("当前开关为：%s,返回失败结果！调用天津jiami方法加密，传入明文：%s", qlyh_zkg, jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif areaCode == "1200" and qlyh_zkg == "True" and qlyh_tjqx == "False":
        jiami_data = tianjin_jiami(qlyh_tjqx)
        logger.debug("当前开关为：%s,返回失败结果！调用天津jiami方法加密，传入明文：%s", qlyh_tjqx, jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif areaCode == "1200" and qlyh_zkg == "True" and qlyh_tjqx == "other":
        jiami_data = tianjin_jiami(qlyh_tjqx)
        logger.debug("当前开关为：%s,返回失败结果！调用天津jiami方法加密，传入明文：%s", qlyh_tjqx, jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    return "areaCode不等于3700/3702/1200"
