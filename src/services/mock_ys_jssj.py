import requests
from flask import Flask, request, render_template, jsonify, after_this_request
import json
import logging
import datetime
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

class jssj():
    def __init__(self):
        self.tysqrydm = None
        self.start_time = None
        self.last_send_time = None
        self.fr_sjh = "13188888810"
        self.cw_sjh = "13188888820"
        self.bsy_sjh = "13188888830"

    def send_mobile(self):
        request_data = request.get_data()
        parsed = json.loads(request_data.decode('utf-8'))
        self.start_time = datetime.datetime.now()
        logger.info("请求入参：%s", request_data)
        sqrydm = parsed['sqrydm']
        sqry_sjhm = parsed['sqry_sjhm']
        if self.last_send_time is not None:
            cooldown = (self.start_time  - self.last_send_time).total_seconds()
            if cooldown < 180:
                logger.warning("请求过于频繁，%.1f 秒内拒绝重复发送", 180 - cooldown)
                response_data = '{"msg": "请勿频繁发送验证码！", "JG": "9999"}'
                return response_data
        if sqry_sjhm == self.fr_sjh:
            self.tysqrydm = 10
            logger.info("请求的手机号为法人")
        if sqry_sjhm == self.cw_sjh:
            self.tysqrydm = 20
            logger.info("请求的手机号为财务")
        if sqry_sjhm == self.bsy_sjh:
            self.tysqrydm = 30
            logger.info("请求的手机号为办税员")
        if sqry_sjhm != self.bsy_sjh and sqry_sjhm != self.cw_sjh and sqry_sjhm != self.fr_sjh:
            self.tysqrydm = 30
            logger.info("请求的手机号不在列表，设置默认的身份为办税员")
        if sqrydm == self.tysqrydm:
            logger.info("验证码接口传的身份类型为：%s,身份正确！", sqrydm)
            response_data ='{"msg": "短信验证码发送成功", "JG": "0000"}'
            self.last_send_time = datetime.datetime.now()
            logger.info("响应出参：%s", response_data)
            return response_data
        else:
            logger.info("验证码接口传的身份类型为：%s,身份错误！", sqrydm)
            response_data = '{"msg": "人员证件信息匹配失败！", "JG": "9999"}'
            logger.info("响应出参：%s",response_data)
            return response_data

    def auth_login(self):
        request_data = request.get_data()
        parsed = json.loads(request_data.decode('utf-8'))
        end_date_time = datetime.datetime.now()
        delta = (end_date_time - self.start_time).total_seconds()
        logger.info("请求入参：%s", request_data)
        auth_sqrydm = parsed['sqrydm']
        sms = parsed['sms']
        logger.info("请求入参：%s", request_data)
        if delta > 60:
            logger.info("验证码提交间隔时间：%s",delta)
            response_data = '{"msg": "验证码已失效，请重新发送短信验证码！", "JG": "9999"}'
            logger.info("响应出参：%s", response_data)
            return response_data
        if auth_sqrydm == self.tysqrydm:
            if sms == "123456":
                logger.info("授权接口传的身份类型为：%s,身份正确！", self.tysqrydm)
                logger.info("授权接口传的验证码为：%s,正确！", sms)
                response_data = '{"msg": "登录成功", "JG": "0000"}'
                logger.info("响应出参：%s", response_data)
                return response_data
            else:
                logger.info("授权接口传的身份类型为：%s,身份正确！", self.tysqrydm)
                logger.info("授权接口传的验证码为：%s,错误！", sms)
                response_data = '{"msg": "验证码错误，请重新输入短信验证码！", "JG": "9999"}'
                logger.info("响应出参：%s", response_data)
                return response_data
        else:
            logger.info("授权接口传的身份类型为：%s,身份错误！", self.tysqrydm)
            response_data = '{"msg": "登录失败", "JG": "9999"}'
            logger.info("响应出参：%s",response_data)
            return response_data




