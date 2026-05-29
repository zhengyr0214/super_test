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





from mock_kg.yh_jincheng import get_jincheng_kaig,kaig_yh_jincheng

def jcyh_sq():
    # 获取请求数据
    request_data = request.get_data()
    logger.info("请求入参：%s",request_data)
    response_data_pass = '{"msg":"处理成功","code":"00000000","data":"BArHjHVWZBWZ5xL0NUgQ48yTriQyIi5NREelKkgw7VBhikjbNQwgxb6zyQFS/QMIoao1hx3IyDBEXM1uUjLrQIldRiK7WK6Op2N6bqpN4+1rhVcRsAMXpsB/nXQyICo9PyReqvFvy3cSR73fwuBH3oXliw3Fp3OrV/Gzl1LASjFu2I8bFX611rIPYWJI/VB5NxYqClBtESziMeGwCuibTXm9xQz23d8Pu9ICSdjO1a5Yj12yJsE001Kf9ype1IRiTWr0C72OpRLyYtNxv74VxljYi/xDmSLnyIKJn/rpXPDrk/fM5tPWsIUZt1NgGyKnmVqg/ZILnCP2MNodWF0jo1pYx85cNFgbSpspGtH+h3eg/ZvP7tIVvWsl0BtIw9spxyIIzEDlza45FjCS/YijBigCQ/McVStOe6EvTEVUkA=="}'
    response_data_fail = '{"code": "10000001","msg": "纳税人识别号不存在","data": ""}'
    jcyh_zkg = get_jincheng_kaig("jcyh_zkg")
    jcyh_gxsq = get_jincheng_kaig("jcyh_gxsq")
    jcyh_gxsq_response_data_zdy = get_jincheng_kaig("jcyh_gxsq_response_data_zdy")
    if jcyh_zkg == "True" and jcyh_gxsq == "True":
        logger.debug("当前开关为：True,返回成功结果！%s", response_data_pass)
        return response_data_pass
    elif jcyh_zkg == "True" and jcyh_gxsq == "False":
        logger.debug("当前开关为：False,返回失败结果！%s", response_data_fail)
        return response_data_fail
    elif jcyh_zkg == "False" and jcyh_gxsq == "True":
        logger.debug("当前开关为：False,返回失败结果！%s", response_data_fail)
        return response_data_fail
    elif jcyh_zkg == "False" and jcyh_gxsq == "False":
        logger.debug("当前开关为：False,返回失败结果！%s", response_data_fail)
        return response_data_fail
    elif jcyh_zkg == "True" and jcyh_gxsq == "other":
        logger.debug("当前开关为：other返回自定义结果！%s,", jcyh_gxsq_response_data_zdy)
        return jcyh_gxsq_response_data_zdy
    else:
        logger.debug("进入兜底,返回失败结果！%s", response_data_fail)
        return response_data_fail
