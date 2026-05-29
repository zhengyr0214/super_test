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
    logger.debug("解密后的报文：%s",response_json)
    nsrsbh = response_json['nsrsbh']
    logger.debug(response_json)
    return response_json

def shandong_jiami(qlyh_sdsq):
    shandong_data = {
            "shxydm":nsrsbh,
            "sqbm": "auth123456",
            "ywlsh": "123456789",
            "sqyxqq": "2025-05-30",
            "sqyxqz": "2025-05-31",
            "authTime": "2025-05-30",
            "cpbm": "cpbm",
            "taxContent": "<?xml version=\"1.0\" encoding=\"UTF-8\"?><content><lsh>fd629511e77a4ede9a94b044175d8d18</lsh><cpdm>wfyh_qhd</cpdm><nsrsbh>91370112061196350J</nsrsbh></content>",
            "extField": None
        }

    data = {"mock_data":shandong_data,"secretKey":test_secretKey,"type": "jiami"}
    logger.debug("组装加密报文：%s", data)
    response = requests.post("http://119.29.173.141:8086/util/zbx/jjm", json=data)
    logger.debug("请求加密接口响应结果：%s", response.text)
    jiamihou_data = response.text
    response_pass = {"code": "00000000","message": "请求成功","mock_data":jiamihou_data}
    response_fail = {"code": "11111111", "message": "无授权记录", "mock_data": None}
    response_error = {"code": "99999999", "message": "请求失败", "mock_data": None}
    response_data = None
    if qlyh_sdsq == "True":
        response_data = response_pass
    elif qlyh_sdsq == "False":
        response_data = response_error
    response_pass_json = json.dumps(response_data, indent=4, ensure_ascii=False)
    return response_pass_json


def qingdao_jiami(qlyh_qdsq):
    qingdao_data = {
            "shxydm": nsrsbh,
            "sqbm": "auth123456",
            "ywlsh": "123456789",
            "sqyxqq": "2025-05-30",
            "sqyxqz": "2025-05-31",
            "authTime": "2025-05-30",
            "cpbm": "cpbm",
            "taxContent": "<?xml version=\"1.0\" encoding=\"UTF-8\"?><service><head><tran_id>sqxxcx</tran_id><channel_id>YHDM</channel_id><tran_seq>4861e0d6b65e4d8aad0caa191fb63f70</tran_seq><status>00</status></head><body><bdjg>00</bdjg><nsrmc>青岛倍可石化科技有限公司</nsrmc><tyshxydm>913702110732640074</tyshxydm><createTime>2016-09-01</createTime><msg>授权成功</msg></body></service>",
            "extField": None
        }
    data = {"mock_data":qingdao_data,"secretKey":test_secretKey,"type": "jiami"}
    logger.debug("组装加密报文：%s", data)
    response = requests.post("http://119.29.173.141:8086/util/zbx/jjm", json=data)
    logger.debug("请求加密接口响应结果：%s", response.text)
    jiamihou_data = response.text
    response_pass = {"code": "00000000", "message": "请求成功", "mock_data": jiamihou_data}
    response_fail = {"code": "11111111", "message": "无授权记录", "mock_data": None}
    response_error = {"code": "99999999", "message": "请求失败", "mock_data": None}
    response_data = None
    if qlyh_qdsq == "True":
        response_data = response_pass
    elif qlyh_qdsq == "False":
        response_data = response_error
    response_pass_json = json.dumps(response_data, indent=4, ensure_ascii=False)
    return response_pass_json


def tianjin_jiami():
    tianjin_RtnCont = "<ROOT><ISSUCCESS>00</ISSUCCESS><ERRORMSG></ERRORMSG><SHXYWLSH>SQDMBHNSYHSED00120200918085101</SHXYWLSH><RZSJ>20200918085101</RZSJ></ROOT>"
    tianjin_RtnCont_data = {"qudao": "tianjin","content": tianjin_RtnCont,"type": "jiami","key": test_key}
    logger.debug("组装RtnCont加密报文：%s", tianjin_RtnCont_data)
    RtnCont_response = requests.post("http://119.29.173.141:8086/util/jjm", json=tianjin_RtnCont_data)
    logger.debug("RtnCont请求加密接口响应结果：%s", RtnCont_response.text)
    jiamihou_RtnCont_data = RtnCont_response.text
    tianjin_response_data = f"""<?xml version="1.0" encoding="UTF-8"?><service xmlns="http://www.chinatax.gov.cn/spec/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><head><tran_id>yshd.service.rzxx</tran_id><channel_id></channel_id><tran_seq>3EBD399788A700BCE053966748015DBC</tran_seq><tran_date>20190519</tran_date><tran_time>155631645</tran_time><expand><name></name><value></value></expand></head><body><![CDATA[<?xml version="1.0" encoding="UTF-8"?><TaxSession><RtnState><RtnCode>0000</RtnCode><RtnMsg><Code>2000</Code><Message>成功</Message></RtnMsg></RtnState><RtnCont>{jiamihou_RtnCont_data}</RtnCont></TaxSession>]]></body></service>"""
    tianjin_data = {
        "shxydm": nsrsbh,
        "sqbm": "auth123456",
        "ywlsh": "123456789",
        "sqyxqq": "2025-05-30",
        "sqyxqz": "2025-05-31",
        "authTime": "2025-05-30",
        "cpbm": "cpbm",
        "taxContent": tianjin_response_data,
        "extField": None
    }
    data = {"mock_data": tianjin_data, "secretKey": test_secretKey, "type": "jiami"}
    logger.debug("组装加密报文：%s", data)
    response = requests.post("http://119.29.173.141:8086/util/zbx/jjm", json=data)
    logger.debug("请求加密接口响应结果：%s", response.text)
    jiamihou_data = response.text
    response_pass = {"code": "00000000","message": "请求成功","mock_data":jiamihou_data}
    response_fail = {"code": "11111111", "message": "无授权记录", "mock_data": None}
    response_error = {"code": "99999999", "message": "请求失败", "mock_data": None}
    response_pass_json = json.dumps(response_pass, indent=4, ensure_ascii=False)
    return response_pass_json



def tianjin_jiami_RtnCont_notjiami(qlyh_tjsq):
    tianjin_RtnCont = "<ROOT><ISSUCCESS>00</ISSUCCESS><ERRORMSG></ERRORMSG><SHXYWLSH>SQDMBHNSYHSED00120200918085101</SHXYWLSH><RZSJ>20200918085101</RZSJ></ROOT>"
    tianjin_response_data = f"""<?xml version="1.0" encoding="UTF-8"?><service xmlns="http://www.chinatax.gov.cn/spec/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><head><tran_id>yshd.service.rzxx</tran_id><channel_id></channel_id><tran_seq>3EBD399788A700BCE053966748015DBC</tran_seq><tran_date>20190519</tran_date><tran_time>155631645</tran_time><expand><name></name><value></value></expand></head><body><![CDATA[<?xml version="1.0" encoding="UTF-8"?><TaxSession><RtnState><RtnCode>0000</RtnCode><RtnMsg><Code>2000</Code><Message>成功</Message></RtnMsg></RtnState><RtnCont>{tianjin_RtnCont}</RtnCont></TaxSession>]]></body></service>"""
    tianjin_data = {
        "shxydm": nsrsbh,
        "sqbm": "auth123456",
        "ywlsh": "123456789",
        "sqyxqq": "2025-05-30",
        "sqyxqz": "2025-05-31",
        "authTime": "2025-05-30",
        "cpbm": "cpbm",
        "taxContent": tianjin_response_data,
        "extField": None
    }
    data = {"mock_data": tianjin_data, "secretKey": test_secretKey, "type": "jiami"}
    logger.debug("组装加密报文：%s", data)
    response = requests.post("http://119.29.173.141:8086/util/zbx/jjm", json=data)
    logger.debug("请求加密接口响应结果：%s", response.text)
    jiamihou_data = response.text
    response_pass = {"code": "00000000","message": "请求成功","mock_data":jiamihou_data}
    response_fail = {"code": "11111111", "message": "无授权记录", "mock_data": None}
    response_error = {"code": "99999999", "message": "请求失败", "mock_data": None}
    response_data = None
    if qlyh_tjsq == "True":
        response_data = response_pass
    elif qlyh_tjsq == "False":
        response_data = response_error
    response_pass_json = json.dumps(response_data, indent=4, ensure_ascii=False)
    return response_pass_json


from super_test.qianshou.kg import qlyh

def qlyh_sq():
    global appId,timestamp,sign,content
    qlyh_zkg  = qlyh.get_kg("qlyh_zkg")
    qlyh_sdsq = qlyh.get_kg("qlyh_sdsq")
    qlyh_qdsq = qlyh.get_kg("qlyh_qdsq")
    qlyh_tjsq = qlyh.get_kg("qlyh_tjsq")
    qlyh_sdsq_response_data_zdy = qlyh.get_kg("qlyh_sdsq_response_data_zdy")
    qlyh_qdsq_response_data_zdy = qlyh.get_kg("qlyh_qdsq_response_data_zdy")
    qlyh_tjsq_response_data_zdy = qlyh.get_kg("qlyh_tjsq_response_data_zdy")
    # 获取请求数据
    request_data = request.get_data()
    logger.info("请求入参：%s",request_data)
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
    if  areaCode == "3702" and qlyh_zkg == "True" and qlyh_qdsq == "True":
        jiami_data = qingdao_jiami(qlyh_qdsq)
        logger.debug("当前开关为：%s,返回成功结果！调用青岛jiami方法加密，传入明文：%s", qlyh_qdsq,jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif  areaCode == "3702" and qlyh_zkg == "False":
        jiami_data = qingdao_jiami(qlyh_zkg)
        logger.debug("当前开关为：%s,返回失败结果！调用青岛jiami方法加密，传入明文：%s", qlyh_zkg,jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif  areaCode == "3702" and qlyh_zkg == "True" and qlyh_qdsq == "False":
        jiami_data = qingdao_jiami(qlyh_qdsq)
        logger.debug("当前开关为：%s,返回失败结果！调用青岛jiami方法加密，传入明文：%s", qlyh_qdsq,jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif  areaCode == "3702" and qlyh_zkg == "True" and qlyh_qdsq == "other":
        jiami_data = qingdao_jiami(qlyh_qdsq)
        logger.debug("当前开关为：%s,返回失败结果！调用青岛jiami方法加密，传入明文：%s", qlyh_qdsq,jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif areaCode == "3700" and qlyh_zkg == "True" and qlyh_sdsq == "True":
        jiami_data = shandong_jiami(qlyh_sdsq)
        logger.debug("当前开关为：%s,返回成功结果！调用山东jiami方法加密，传入明文：%s", qlyh_sdsq,jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif  areaCode == "3700" and qlyh_zkg == "False":
        jiami_data = shandong_jiami(qlyh_zkg)
        logger.debug("当前开关为：%s,返回失败结果！调用山东jiami方法加密，传入明文：%s", qlyh_zkg,jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif  areaCode == "3700" and qlyh_zkg == "True" and qlyh_sdsq == "False":
        jiami_data = shandong_jiami(qlyh_sdsq)
        logger.debug("当前开关为：%s,返回失败结果！调用山东jiami方法加密，传入明文：%s", qlyh_sdsq,jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif  areaCode == "3700" and qlyh_zkg == "True" and qlyh_sdsq == "other":
        jiami_data = shandong_jiami(qlyh_sdsq)
        logger.debug("当前开关为：%s,返回失败结果！调用山东jiami方法加密，传入明文：%s", qlyh_sdsq,jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif areaCode == "1200" and qlyh_zkg == "True" and qlyh_tjsq == "True":
        jiami_data = tianjin_jiami_RtnCont_notjiami(qlyh_tjsq)
        logger.debug("当前开关为：%s,返回成功结果！调用天津jiami方法加密，传入明文：%s", qlyh_tjsq,jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif  areaCode == "1200" and qlyh_zkg == "False":
        jiami_data = tianjin_jiami_RtnCont_notjiami(qlyh_zkg)
        logger.debug("当前开关为：%s,返回失败结果！调用天津jiami方法加密，传入明文：%s", qlyh_zkg,jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif  areaCode == "1200" and qlyh_zkg == "True" and qlyh_tjsq == "False":
        jiami_data = tianjin_jiami_RtnCont_notjiami(qlyh_tjsq)
        logger.debug("当前开关为：%s,返回失败结果！调用天津jiami方法加密，传入明文：%s", qlyh_tjsq,jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    elif  areaCode == "1200" and qlyh_zkg == "True" and qlyh_tjsq == "other":
        jiami_data = tianjin_jiami_RtnCont_notjiami(qlyh_tjsq)
        logger.debug("当前开关为：%s,返回失败结果！调用天津jiami方法加密，传入明文：%s", qlyh_tjsq,jiami_data)
        logger.debug("加密后的结果：%s", jiami_data)
        return jiami_data
    return "areaCode不等于3700/3702/1200"
