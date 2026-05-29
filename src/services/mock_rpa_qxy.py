# -*- coding: utf-8 -*-
from flask import Flask, request, render_template, jsonify, after_this_request
import xml.etree.ElementTree as ET
import json
from mock_kg.rpa_qxy import get_qxy_kaig
import logging
import time
import threading
from config.logging_config import setup_logging

# 在程序最开始配置日志
setup_logging(
    log_level=logging.DEBUG,
    log_dir="logs",
    console_output=True,
    file_output=True
)

logger = logging.getLogger(__name__)




def submitValidCode_qxy():
    logger.info("RPA_QXY-提交验证码-开始处理请求")
    try:
        request_data = request.get_json()
        logger.debug("RPA_QXY-提交验证码-接收入参：%s", request_data)
        get_nsrsbh = request_data.get('nsrsbh')
        response_data_pass = {
            "code": "200",
            "data": {
                "accountId": "ac014029d036750d7f15be2dedacba46",
                "areaCode": "4400",
                "tpass": {
                    "cookie": "token=eyJhbGciOiJIUzUxMiJ9.eyJsb2dpbl91c2VyX2tleSI6IjE0MDQzMGQ2ZDI0ZDQ1ZTNiYTE2OWNiYzM3N2RkZDE2In0.dzoXhfFLz_2Nb9j_w4NAxh8U6grYDMwmx-a4zXlEkyqvzX2jLFzDu9Q7mHhRtac2qqVeChT9u19YAp7myrJUZQ",
                    "localStorage": {
                        "naturepublicKey": "0416FE09ADED6E7B58E6C3C5DF9178BFA979492FC17BD6710F328C3FEADBC9E202796E92C4989DE55197114E3B06A3D67CC2DFCC392E81A795E1BA1FBE620111FE",
                        "access_token": "eyJhbGciOiJIUzUxMiJ9.eyJsb2dpbl91c2VyX2tleSI6IjE0MDQzMGQ2ZDI0ZDQ1ZTNiYTE2OWNiYzM3N2RkZDE2In0.dzoXhfFLz_2Nb9j_w4NAxh8U6grYDMwmx-a4zXlEkyqvzX2jLFzDu9Q7mHhRtac2qqVeChT9u19YAp7myrJUZQ",
                        "code": "CA26717308944C10AFA455EF9DC25779",
                        "clientId": "f91863cc09c75f6b881b8f9953035b6f",
                        "areaPrefix": "4400",
                        "new_key16": "vs8LMYpGdt!Ppb9t",
                        "natureuuid": "485321e9ffb24fab8b70ec768414ef0e",
                        "userinfo": "JTdCJTIyY2xpZW50X2lkJTIyJTNBJTIwJTIyYTU2M2Q2ZTk3NDNiNDMxZDkyNDc4NWY2YzgwMmYxM2ElMjIlMkMlMjAlMjJjbGllbnRfdHlwZSUyMiUzQSUyMCUyMjAyJTIyJTJDJTIwJTIydXNlcl90eXBlJTIyJTNBJTIwJTIyMiUyMiUyQyUyMCUyMnVzZXJfbmFtZSUyMiUzQSUyMCUyMiUyMiUyQyUyMCUyMmZ1bGxfbmFtZSUyMiUzQSUyMCUyMiU1Q3U2NzMxJTVDdTc4YTclNUN1ODJiMSUyMiUyQyUyMCUyMnRydXN0ZWRfbGV2ZWwlMjIlM0ElMjAlMjIlNUN1NTZkYiU1Q3U3ZWE3JTIyJTJDJTIwJTIybmV3RXRheEZsYWclMjIlM0ElMjAlMjIxJTIyJTJDJTIwJTIyb3ZlcnNlYXMlMjIlM0ElMjAlMjIwJTIyJTJDJTIwJTIycmVnaXN0cmF0aW9uVHlwZU9mTGV2eVN1YmplY3QlMjIlM0ElMjAlMjIxMTEwJTIyJTJDJTIwJTIyZnVuY3Rpb25NZW51ZSUyMiUzQSUyMCU1QiUyMkkwMDAwMDAwMDA5JTIyJTJDJTIwJTIySTAwMDAwMDAwMTAlMjIlMkMlMjAlMjJJMDAwMDAwMDAxMSUyMiUyQyUyMCUyMkkwMDAwMDAwMDEyJTIyJTJDJTIwJTIySTAwMDAwMDAwMjYlMjIlMkMlMjAlMjJJMDAwMDAwMDAyOSUyMiUyQyUyMCUyMkkwMDAwMDAwMDMxJTIyJTJDJTIwJTIySTAwMDAwMDAwMzIlMjIlMkMlMjAlMjJJMDAwMDAwMDAzMyUyMiUyQyUyMCUyMkkwMDAwMDAwMDM0JTIyJTJDJTIwJTIySTAwMDAwMDAwMzUlMjIlMkMlMjAlMjJJNDQwMDAwMDAwMSUyMiUyQyUyMCUyMkk0NDAwMDAwMDAyJTIyJTJDJTIwJTIySTQ0MDAwMDAwMDMlMjIlMkMlMjAlMjJJNDQwMDAwMDAwNCUyMiUyQyUyMCUyMkk0NDAwMDAwMDA1JTIyJTVEJTJDJTIwJTIyYWdyZWVtZW50TnVtYmVyJTIyJTNBJTIwJTIyJTIyJTJDJTIwJTIyZXhwaXJlc19pbiUyMiUzQSUyMDE0NDAwJTJDJTIwJTIydGF4U3RhdHVzJTIyJTNBJTIwJTIyMCUyMiUyQyUyMCUyMmJ1c2luZXNzQWRkcmVzcyUyMiUzQSUyMCUyMiU1Q3U1ZTdmJTVDdTVkZGUlNUN1NWUwMiU1Q3U4ZDhhJTVDdTc5YzAlNUN1NTMzYSU1Q3U3M2FmJTVDdTVlMDIlNUN1NGUyZCU1Q3U4ZGVmMzE2JTVDdTUzZjcyNjA1JTVDdTViYTRBODY0JTIyJTJDJTIwJTIycmVsb2NhdGlvbiUyMiUzQSUyMCUyMiUyMiUyQyUyMCUyMmxvZ2luX2xldmVsJTIyJTNBJTIwJTIyJTVDdTRlMDklNUN1N2VhNyUyMiUyQyUyMCUyMmxhc3RfdHJ1c3RlZF9kYXRhJTIyJTNBJTIwJTIyMjAyNS0xMi0yMyUyMDE5JTNBMjglM0E1MSUyMiUyQyUyMCUyMmxhc3RfdHJ1c3RlZF9kYXRlJTIyJTNBJTIwJTIyMjAyNS0xMi0yMyUyMDE5JTNBMjglM0E1MSUyMiUyQyUyMCUyMmxhc3RMb2dpblRpbWUlMjIlM0ElMjAlMjIyMDI1LTEyLTEyJTIwMTElM0ExOCUzQTIwJTIyJTJDJTIwJTIydXNlcl9pZCUyMiUzQSUyMCUyMjQ0MDA3YjVjNzQyOGRhMzg0MzAxYTQyODdlNTA3ZDRhZWM0OCUyMiUyQyUyMCUyMmVudGVycHJpc2VfaWQlMjIlM0ElMjAlMjI0NDAwNzAzMGJmZTcxZTg0NDI1YTk4ZTVjNTJjNTZkOWE4Y2YlMjIlMkMlMjAlMjJhZ2VuY3lfZW50ZXJwcmlzZV9pZCUyMiUzQSUyMCUyMiUyMiJTJDJTIwJTIydGF4X2F1dGhvcml0eV9jb2RlJTIyJTNBJTIyMTQ0MDEwNDAwNDElMjIlMkMlMjAlMjJ0YXhfYXV0aG9yaXR5X2xldmVsJTIyJTNBJTIwJTIyJTIyJTJDJTIwJTIydGF4X2F1dGhvcml0eV9uYW1lJTIyJTNBJTIyJTVDdTU2ZmQlNUN1NWJiNiU1Q3U3YTBlJTVDdTUyYTElNUN1NjAzYiU1Q3U1YzQwJTVDdTVlN2YlNUN1NWRkZSU1Q3U1ZTAyJTVDdThkOGElNUN1NzljMCU1Q3U1MzNhJTVDdTdhMGUlNUN1NTJhMSU1Q3U1YzQwJTVDdTZkMmElNUN1Njg2NSU1Q3U3YTBlJTVDdTUyYTElNUN1NjI0MCUyMiUyQyUyMCUyMnRheHBheWVyX2lkJTIyJTNBJTIyOTE0NDAxMDRNQUMyOTNZRDBLJTIyJTJDJTIwJTIyY29tcGFueV9uYW1lJTIyJTNBJTIyJTVDdTVlN2YlNUN1NWRkZSU1Q3U2NWZhJTVDdTUxNzQlNUN1OTZlOCU1Q3U4ZDM4JTVDdTY2MTMlNUN1NjcwOSU1Q3U5NjUwJTVDdTUxNmMlNUN1NTNmOCUyMiUyQyUyMCUyMmxhc3RfZmFjZV92ZXJpZnlfZGF0ZSUyMiUzQSUyMCUyMiUyMiUyQyUyMCUyMmlkX2NhcmQlMjIlM0ElMjIlNDUyNDI2MTk4MzAyMjEwMDQ0JTIyJTJDJTIwJTIyY2FyZF90eXBlJTIyJTNBJTIyMjAxJTIyJTJDJTIwJTIycmVnX251bWJlciUyMiUzQSUyMjEwMjE0NDAxMDEwMDAxNTMyMjE5JTIyJTJDJTIwJTIydHJ1c3RfY29kZSUyMiUzQSUyMjkxNDQwMTA0TUFDMjkzWUQwSyUyMiUyQyUyMCUyMnBob25lJTIyJTNBJTIyMTM0MjU2MTIxMzAlMjIlMkMlMjAlMjJtb2JpbGUlMjIlM0ElMjIxMzQyNTYxMjEzMCUyMiUyQyUyMCUyMnRheF9maWxlX25vJTIyJTNBJTIyMTAyMTQ0MDEwMDAwMDA4MDQzOTclMjIlMkMlMjAlMjJwb3NpdGlvbiUyMiUzQSUyMjAxJTIyJTJDJTIwJTIybG9naW5fdHlwZSUyMiUzQSUyMjIlMjIlMkMlMjAlMjJyZWxhdGVkVHlwZSUyMiUzQSUyMjAxJTIyJTJDJTIwJTIyY3JlZGl0Q29kZSUyMiUzQSUyMjkxNDQwMTA0TUFDMjkzWUQwSyUyMiUyQyUyMCUyMnNwcm9sZV9saXN0JTIyJTNBJTIwJTIyJTIyJTJDJTIwJTIydGF4ZXJfY29kZSUyMiUzQSUyMCUyMiUyMiUyQyUyMCUyMnRheGVyX25hbWUlMjIlM0ElMjIlNUN1NjczMSU1Q3U3OGE3JTVDdTgyYjElMjIlMkMlMjAlMjJ0YXhfaWQlMjIlM0ElMjI0NDAwN2I1Yzc0MjhkYTM4NDMwMWE0Mjg3ZTUwN2Q0YWVjNDglMjIlMkMlMjAlMjJ0YXhlcl9zdGF0dXNfY29kZSUyMiUzQSUyMCUyMiUyMiUyQyUyMCUyMnRheGVyX3N0YXR1c19uYW1lJTIyJTNBJTIwJTIyJTIyJTJDJTIwJTIyYWdlbmN5Q3JlZGl0Q29kZSUyMiUzQSUyMCUyMiUyMiUyQyUyMCUyMmFnZW5jeU5hbWUlMjIlM0ElMjAlMjIlMjIlMkMlMjAlMjJhZ2VuY3lSZWdfbnVtYmVyJTIyJTNBJTIwJTIyJTIyJTJDJTIwJTIyYXJlYVByZWZpeCUyMiUzQSUyMjQ0MDAlMjIlMkMlMjAlMjJhcmVhUHJlTmFtZSUyMiUzQSUyMiU1Q3U1ZTdmJTVDdTRlMWMlNUN1NzcwMSUyMiUyQyUyMCUyMmVudGVycHJpc2VfdHlwZSUyMiUzQSUyMjAlMjIlMkMlMjAlMjJpbml0aWFsX2VudGVycHJpc2VfdHlwZSUyMiUzQSUyMjAlMjIlMkMlMjAlMjJjcm9zc0luc3BlY3Rpb25OdW1iZXIlMjIlM0ElMjAlMjIlMjIlMkMlMjAlMjJwcm9qZWN0TmFtZSUyMiUzQSUyMCUyMiUyMiUyQyUyMCUyMmNyb3NzUmVnaW9uYWxQcm9wZXJ0eVRheFN1YmplY3RSZWdpc3RyYXRpb25NYXJrJTIyJTNBJTIwJTIyJTIyJTJDJTIwJTIyZ2VuZGVyJTIyJTNBJTIyMCUyMiUyQyUyMCUyMm5hdGlvbmFsaXR5JTIyJTNBJTIyMTU2JTIyJTJDJTIwJTIyc3RhcnREYXRlJTIyJTNBJTIyJTIyJTJDJTIwJTIyZW5kRGF0ZSUyMiUzQSUyMiUyMiUyQyUyMCUyMmJpcnRoZGF0ZSUyMiUzQSUyMiUyMiUyQyUyMCUyMmFkZHJlc3MlMjIlM0ElMjIlMjIlMkMlMjAlMjJlbWFpbCUyMiUzQSUyMiUyMiUyQyUyMCUyMmVudGVycHJpc2VTdGF0dXMlMjIlM0ElMjIwMSUyMiUyQyUyMCUyMmFnZW5jeVRheHBheWVyX2lkJTIyJTNBJTIyJTIyJTJDJTIwJTIyYWdlbmN5VGF4cGF5ZXJTdGF0dXNDb2RlJTIyJTNBJTIyJTIyJTJDJTIwJTIydGF4cGF5ZXJTdGF0dXNDb2RlJTIyJTNBJTIyMDMlMjIlMkMlMjAlMjJyZWdpc3Rlcl90aW1lJTIyJTNBJTIyMjAyMi0xMC0xNiUyMDEwJTNBMDglM0EyNiUyMiUyQyUyMCUyMmFnZW5jeVR5cGUlMjIlM0ElMjIlMjIlMkMlMjAlMjJpc0hhdmVQc3clMjIlM0ElMjIxJTIyJTJDJTIwJTIyY29tcGV0ZW50X3RheF9idXJlYXVfY29kZSUyMiUzQSUyMjE0NDAxMDQwMDAwJTIyJTJDJTIwJTIyY29tcGV0ZW50X3RheF9idXJlYXVfbmFtZSUyMiUzQSUyMiU1Q3U1NmZkJTVDdTViYjYlNUN1N2EwZSU1Q3U1MmExJTVDdTYwM2IlNUN1NWM0MCU1Q3U1ZTdmJTVDdTVkZGUlNUN1NWUwMiU1Q3U4ZDhhJTVDdTc5YzAlNUN1NTMzYSU1Q3U3YTBlJTVDdTUyYTElNUN1NWM0MCUyMiUyQyUyMCUyMm1haW5JZGVudGl0eSUyMiUzQSUyMjElMjIlMkMlMjAlMjJvdXRnb2luZ0J1c2luZXNzQ2VydGlmaWNhdGVVVUlEJTIyJTNBJTIyJTIyJTJDJTIwJTIydGF4X2F1dGhvcml0eV9hYmJyZXZpYXRpb24lMjIlM0ElMjIlNUN1NWU3ZiU1Q3U1ZGRlJTVDdTVlMDIlNUN1OGQ4YSU1Q3U3OWMwJTVDdTUzM2ElNUN1N2EwZSU1Q3U1MmExJTVDdTVjNDAlNUN1NmQyYSU1Q3U2ODY1JTVDdTdhMGUlNUN1NTJhMSU1Q3U2MjQwJTIyJTJDJTIwJTIyY29tcGV0ZW50X3RheF9idXJlYXVfYWJicmV2aWF0aW9uJTIyJTNBJTIyJTVDdTVlN2YlNUN1NWRkZSU1Q3U1ZTAyJTVDdThkOGElNUN1NzljMCU1Q3U1MzNhJTVDdTdhMGUlNUN1NTJhMSU1Q3U1YzQwJTIyJTJDJTIwJTIybGFuZyUyMiUzQSUyMiUyMiUyQyUyMCUyMnJhcmVseSUyMiUzQSUyMjAlMjIlMkMlMjAlMjJtb2JpbGVUeXBlJTIyJTNBJTIySiUyMiUyQyUyMCUyMmFyZWFOYW1lJTIyJTNBJTIyJTVDdTVlN2YlNUN1NGUxYyUyMiU3RA==",
                        "key": "qoGhinB6lXar2CvV",
                        "timestamp": "20251223192851",
                        "token": "eyJhbGciOiJIUzUxMiJ9.eyJsb2dpbl91c2VyX2tleSI6IjE0MDQzMGQ2ZDI0ZDQ1ZTNiYTE2OWNiYzM3N2RkZDE2In0.dzoXhfFLz_2Nb9j_w4NAxh8U6grYDMwmx-a4zXlEkyqvzX2jLFzDu9Q7mHhRtac2qqVeChT9u19YAp7myrJUZQ"
                    }
                },
                "nsrsbh_name": "测试企业有限公司",
                "nsrsbh": get_nsrsbh,
                "etax": {
                    "access_token": "eyJhbGciOiJIUzUxMiJ9.eyJsb2dpbl91c2VyX2tleSI6IjE0MDQzMGQ2ZDI0ZDQ1ZTNiYTE2OWNiYzM3N2RkZDE2In0.dzoXhfFLz_2Nb9j_w4NAxh8U6grYDMwmx-a4zXlEkyqvzX2jLFzDu9Q7mHhRtac2qqVeChT9u19YAp7myrJUZQ",
                    "cookie": "C3VK=decf61;tpass_c5djdncfa7nj4n2cajna2j68cndbj2fc=eyJhbGciOiJIUzUxMiJ9.eyJsb2dpbl91c2VyX2tleSI6IjlhOGQ3NDIxYjBlYzQ2ZWZiNmM1Nzg2MDFjMjViNTk5In0.KoHP34dBOCBlYj-x2NINt7DMAhJ4G_hgs_BwZ5Nh4oH7Gy2HvSCCPTs1tSIo-vNfNrUc6sX8ASAZKLck8eKe-w",
                    "localStorage": ""
                },
                "individualId": "0626cf2b26e2cf333193b55a7c5c7deb",
                "dppt": {
                    "cookie": "refer=etax.guangdong.chinatax.gov.cn;DTSwUOYx7MiWN=f124108469baeeb58d02d6388b6fe09d1b8a6aa88713abdb482ac3ffc839d517;lzkqow39189=9dacc5700c8948048ac72776aadd42e9;SSO_SECURITY_CHECK_TOKEN=6b3194c74ea744e1869edee49d0f41ae;dzfp-ssotoken=5cd5d7353c0442349d04becc0ce88bb4"
                },
                "username": "测试名称"
            },
            "success": True,
            "message": "税务数字账户登录成功"
        }
        response_data_fail = f'{{"code": 100,"data": "{{}}","success":false,"message":"失败"}}'
        rpa_qxy_zkg = get_qxy_kaig("rpa_qxy_zkg")
        submitValidCode_qxy = get_qxy_kaig("submitValidCode_qxy")
        submitValidCode_qxy_response_data_zdy = get_qxy_kaig("submitValidCode_qxy_custom_response_data_zdy")
        if rpa_qxy_zkg == "True" :
            if submitValidCode_qxy == "True":
                response = response_data_pass
                logger.info("RPA_QXY-提交验证码-处理完成！响应内容如下：%s", response)
                return response
            elif submitValidCode_qxy == "False":
                response = response_data_fail
                logger.info("RPA_QXY-提交验证码-处理完成！响应内容如下：%s", response)
                return response
            elif submitValidCode_qxy == "other":
                response = submitValidCode_qxy_response_data_zdy
                logger.info("RPA_QXY-提交验证码-处理完成！响应内容如下：%s", response)
                return response
        elif rpa_qxy_zkg == "False" :
            response = response_data_fail
            logger.info("RPA_QXY-提交验证码-处理完成！响应内容如下：%s", response)
            return response
        else:
            response = response_data_fail
            logger.info("RPA_QXY-提交验证码-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("RPA_QXY-提交验证码-捕获异常！异常原因为：%s", e)
        return "程序出错了！"

def login_qxy():
    logger.info("RPA_QXY-提交登录-开始处理请求")
    try:
        request_data = request.get_json()
        get_nsrsbh = request_data.get('nsrsbh')
        logger.debug("RPA_QXY-提交登录-接收入参：%s", request_data)
        response_data_pass = {
            "code": "200",
            "data": {
                "accountId": "5c92c11e2c7a6fbbb3b5531351364bad",
                "areaCode": "4300",
                "tpass": {
                    "cookie": "token=eyJhbGciOiJIUzUxMiJ9.eyJsb2dpbl91c2VyX2tleSI6IjE1MzQwMTg4MWMxMDQ2YjhiMTZjMTYyMDIwMDMzYjhmIn0.P-XL8cs2SUmNJ6qJ3cJMj4cx47EdrrzwuD6KKWeeq0-AA5P9fMu69Sakf1JIiL1G_fs--BY7EmlCAz8wQ1BQFg",
                    "localStorage": {
                        "naturepublicKey": "04E003BB3A27E0417CF272D605990BDCE022761AB10C97165A5BB0C6C1C8657E4E14AD657570AB1CB65F3374BC9B6EA17AF10126BF2A85405DA4D78D147F5984FA",
                        "access_token": "eyJhbGciOiJIUzUxMiJ9.eyJsb2dpbl91c2VyX2tleSI6IjE1MzQwMTg4MWMxMDQ2YjhiMTZjMTYyMDIwMDMzYjhmIn0.P-XL8cs2SUmNJ6qJ3cJMj4cx47EdrrzwuD6KKWeeq0-AA5P9fMu69Sakf1JIiL1G_fs--BY7EmlCAz8wQ1BQFg",
                        "code": "23D2E09CAA8B4F47A9A6A1AE216AD67C",
                        "clientId": "uau7c23c98e347ab8452c2u486bbf53e",
                        "areaPrefix": "4300",
                        "new_key16": "vs8LMYpGdt!Ppb9t",
                        "natureuuid": "94d7edaa00e04bd880e8997608833b0c",
                        "userinfo": "JTdCJTIyY2xpZW50X2lkJTIyJTNBJTIwJTIyemVkNWNhYmE4Ymo1NDRkY2JlYmI4YmVqYWJmNzJiNGQlMjIlMkMlMjAlMjJjbGllbnRfdHlwZSUyMiUzQSUyMCUyMjAyJTIyJTJDJTIwJTIydXNlcl90eXBlJTIyJTNBJTIwJTIyMiUyMiUyQyUyMCUyMnVzZXJfbmFtZSUyMiUzQSUyMCUyMiUyMiUyQyUyMCUyMmZ1bGxfbmFtZSUyMiUzQSUyMCUyMiU1Q3U1ZGU2JTVDdTUzZjYlNUN1Njc5NyUyMiUyQyUyMCUyMnRydXN0ZWRfbGV2ZWwlMjIlM0ElMjAlMjIlNUN1NTZkYiU1Q3U3ZWE3JTIyJTJDJTIwJTIybmV3RXRheEZsYWclMjIlM0ElMjAlMjIxJTIyJTJDJTIwJTIyb3ZlcnNlYXMlMjIlM0ElMjAlMjIwJTIyJTJDJTIwJTIycmVnaXN0cmF0aW9uVHlwZU9mTGV2eVN1YmplY3QlMjIlM0ElMjAlMjIxMTIwJTIyJTJDJTIwJTIyZnVuY3Rpb25NZW51ZSUyMiUzQSUyMCU1QiUyMkkwMDAwMDAwMDA5JTIyJTJDJTIwJTIySTAwMDAwMDAwMTAlMjIlMkMlMjAlMjJJMDAwMDAwMDAxMSUyMiUyQyUyMCUyMkkwMDAwMDAwMDEyJTIyJTJDJTIwJTIySTAwMDAwMDAwMjYlMjIlMkMlMjAlMjJJMDAwMDAwMDAyOSUyMiUyQyUyMCUyMkkwMDAwMDAwMDMxJTIyJTJDJTIwJTIySTAwMDAwMDAwMzIlMjIlMkMlMjAlMjJJMDAwMDAwMDAzMyUyMiUyQyUyMCUyMkkwMDAwMDAwMDM0JTIyJTJDJTIwJTIySTAwMDAwMDAwMzUlMjIlNUQlMkMlMjAlMjJhZ3JlZW1lbnROdW1iZXIlMjIlM0ElMjAlMjIlMjIlMkMlMjAlMjJleHBpcmVzX2luJTIyJTNBJTIwMzYwMCUyQyUyMCUyMnRheFN0YXR1cyUyMiUzQSUyMCUyMjAlMjIlMkMlMjAlMjJidXNpbmVzc0FkZHJlc3MlMjIlM0ElMjAlMjIlNUN1NmU1NiU1Q3U1MzU3JTVDdTc3MDElNUN1NjgyYSU1Q3U2ZDMyJTVDdTVlMDIlNUN1ODMzNiU1Q3U5Njc1JTVDdTUzYmYlNUN1ODY0ZSU1Q3U4ZTFlJTVDdTk1NDclNUN1NWU3MyU1Q3U2YzM0JTVDdTc5M2UlNUN1NTMzYSUyMiUyQyUyMCUyMnJlbG9jYXRpb24lMjIlM0ElMjAlMjIlMjIlMkMlMjAlMjJsb2dpbl9sZXZlbCUyMiUzQSUyMCUyMiU1Q3U0ZThjJTVDdTdlYTclMjIlMkMlMjAlMjJsYXN0X3RydXN0ZWRfZGF0YSUyMiUzQSUyMCUyMjIwMjUtMTItMTQlMjAxMCUzQTEwJTNBNDMlMjIlMkMlMjAlMjJsYXN0X3RydXN0ZWRfZGF0ZSUyMiUzQSUyMCUyMjIwMjUtMTItMTQlMjAxMCUzQTEwJTNBNDMlMjIlMkMlMjAlMjJsYXN0TG9naW5UaW1lJTIyJTNBJTIwJTIyMjAyNS0xMi0xNCUyMDA5JTNBMjMlM0EzOCUyMiUyQyUyMCUyMnVzZXJfaWQlMjIlM0ElMjAlMjI0NDAwY2Q4ZTBmY2YyOTM4NGEyZDg2MTJmZTIzN2MxN2RiNzIlMjIlMkMlMjAlMjJlbnRlcnByaXNlX2lkJTIyJTNBJTIwJTIyNDMwMDM0MTc2Y2JhNzI5NzQxNWZiZjU0ODk2MDNjN2NiMDk1JTIyJTJDJTIwJTIyYWdlbmN5X2VudGVycHJpc2VfaWQlMjIlM0ElMjAlMjIlMjIlMkMlMjAlMjJ0YXhfYXV0aG9yaXR5X2NvZGUlMjIlM0ElMjAlMjIxNDMwMjI0MzQwMCUyMiUyQyUyMCUyMnRheF9hdXRob3JpdHlfbGV2ZWwlMjIlM0ElMjAlMjIlMjIlMkMlMjAlMjJ0YXhfYXV0aG9yaXR5X25hbWUlMjIlM0ElMjAlMjIlNUN1NTZmZCU1Q3U1YmI2JTVDdTdhMGUlNUN1NTJhMSU1Q3U2MDNiJTVDdTVjNDAlNUN1ODMzNiU1Q3U5Njc1JTVDdTUzYmYlNUN1N2EwZSU1Q3U1MmExJTVDdTVjNDAlNUN1NjAxZCU1Q3U4MDZhJTVDdTdhMGUlNUN1NTJhMSU1Q3U2MjQwJTIyJTJDJTIwJTIydGF4cGF5ZXJfaWQlMjIlM0ElMjAlMjI5MjQzMDIyNE1BN01KRFdFN1UlMjIlMkMlMjAlMjJjb21wYW55X25hbWUlMjIlM0ElMjAlMjIlNUN1ODMzNiU1Q3U5Njc1JTVDdTUzYmYlNUN1OGZkMCU1Q3U2NjY4JTVDdTkxZDElNUN1NWM1ZSU1Q3U1MjM2JTVDdTU0YzElNUN1NTM4MiUyMiUyQyUyMCUyMmxhc3RfZmFjZV92ZXJpZnlfZGF0ZSUyMiUzQSUyMCUyMiUyMiUyQyUyMCUyMmlkX2NhcmQlMjIlM0ElMjAlMjI0MzAyMjQxOTk4MDEwNTMzMTclMjIlMkMlMjAlMjJjYXJkX3R5cGUlMjIlM0ElMjAlMjIyMDElMjIlMkMlMjAlMjJyZWdfbnVtYmVyJTIyJTNBJTIwJTIyMTAyMTQzMDIwMTAwMDAyNzEyODglMjIlMkMlMjAlMjJ0cnVzdF9jb2RlJTIyJTNBJTIwJTIyOTI0MzAyMjRNQTdNSkRXRTdVJTIyJTJDJTIwJTIycGhvbmUlMjIlM0ElMjAlMjIxODg2NzMwOTIzMyUyMiUyQyUyMCUyMm1vYmlsZSUyMiUzQSUyMCUyMjE4ODY3MzA5MjMzJTIyJTJDJTIwJTIydGF4X2ZpbGVfbm8lMjIlM0ElMjAlMjI5MjQzMDIyNE1BN01KRFdFN1UlMjIlMkMlMjAlMjJwb3NpdGlvbiUyMiUzQSUyMCUyMjAzJTIyJTJDJTIwJTIybG9naW5fdHlwZSUyMiUzQSUyMCUyMjElMjIlMkMlMjAlMjJyZWxhdGVkVHlwZSUyMiUzQSUyMCUyMjAzJTIyJTJDJTIwJTIyY3JlZGl0Q29kZSUyMiUzQSUyMCUyMjkyNDMwMjI0TUE3TUpEV0U3VSUyMiUyQyUyMCUyMnNwcm9sZV9saXN0JTIyJTNBJTIwJTIyJTIyJTJDJTIwJTIydGF4ZXJfY29kZSUyMiUzQSUyMCUyMiUyMiUyQyUyMCUyMnRheGVyX25hbWUlMjIlM0ElMjAlMjIlNUN1NWRlNiU1Q3U1M2Y2JTVDdTY3OTclMjIlMkMlMjAlMjJ0YXhfaWQlMjIlM0ElMjAlMjI0NDAwY2Q4ZTBmY2YyOTM4NGEyZDg2MTJmZTIzN2MxN2RiNzIlMjIlMkMlMjAlMjJ0YXhlcl9zdGF0dXNfY29kZSUyMiUzQSUyMCUyMiUyMiUyQyUyMCUyMnRheGVyX3N0YXR1c19uYW1lJTIyJTNBJTIwJTIyJTIyJTJDJTIwJTIyYWdlbmN5Q3JlZGl0Q29kZSUyMiUzQSUyMCUyMiUyMiUyQyUyMCUyMmFnZW5jeU5hbWUlMjIlM0ElMjAlMjIlMjIlMkMlMjAlMjJhZ2VuY3lSZWdfbnVtYmVyJTIyJTNBJTIwJTIyJTIyJTJDJTIwJTIyYXJlYVByZWZpeCUyMiUzQSUyMCUyMjQzMDAlMjIlMkMlMjAlMjJhcmVhUHJlTmFtZSUyMiUzQSUyMCUyMiU1Q3U2ZTU2JTVDdTUzNTclNUN1NzcwMSUyMiUyQyUyMCUyMmVudGVycHJpc2VfdHlwZSUyMiUzQSUyMCUyMjAlMjIlMkMlMjAlMjJpbml0aWFsX2VudGVycHJpc2VfdHlwZSUyMiUzQSUyMCUyMjAlMjIlMkMlMjAlMjJjcm9zc0luc3BlY3Rpb25OdW1iZXIlMjIlM0ElMjAlMjIlMjIlMkMlMjAlMjJwcm9qZWN0TmFtZSUyMiUzQSUyMCUyMiUyMiUyQyUyMCUyMmNyb3NzUmVnaW9uYWxQcm9wZXJ0eVRheFN1YmplY3RSZWdpc3RyYXRpb25NYXJrJTIyJTNBJTIwJTIyJTIyJTJDJTIwJTIyZ2VuZGVyJTIyJTNBJTIwJTIyMSUyMiUyQyUyMCUyMm5hdGlvbmFsaXR5JTIyJTNBJTIwJTIyMTU2JTIyJTJDJTIwJTIyc3RhcnREYXRlJTIyJTNBJTIwJTIyJTIyJTJDJTIwJTIyZW5kRGF0ZSUyMiUzQSUyMCUyMiUyMiUyQyUyMCUyMmJpcnRoZGF0ZSUyMiUzQSUyMCUyMiUyMiUyQyUyMCUyMmFkZHJlc3MlMjIlM0ElMjAlMjIlMjIlMkMlMjAlMjJlbWFpbCUyMiUzQSUyMCUyMiUyMiUyQyUyMCUyMmVudGVycHJpc2VTdGF0dXMlMjIlM0ElMjAlMjIwMSUyMiUyQyUyMCUyMmFnZW5jeVRheHBheWVyX2lkJTIyJTNBJTIwJTIyJTIyJTJDJTIwJTIyYWdlbmN5VGF4cGF5ZXJTdGF0dXNDb2RlJTIyJTNBJTIwJTIyJTIyJTJDJTIwJTIydGF4cGF5ZXJTdGF0dXNDb2RlJTIyJTNBJTIwJTIyMDMlMjIlMkMlMjAlMjJyZWdpc3Rlcl90aW1lJTIyJTNBJTIwJTIyMjAyMi0wNy0wMSUyMDE3JTNBMTUlM0EzNiUyMiUyQyUyMCUyMmFnZW5jeVR5cGUlMjIlM0ElMjAlMjIlMjIlMkMlMjAlMjJpc0hhdmVQc3clMjIlM0ElMjAlMjIxJTIyJTJDJTIwJTIyY29tcGV0ZW50X3RheF9idXJlYXVfY29kZSUyMiUzQSUyMCUyMjE0MzAyMjQwMDAwJTIyJTJDJTIwJTIyY29tcGV0ZW50X3RheF9idXJlYXVfbmFtZSUyMiUzQSUyMCUyMiU1Q3U1NmZkJTVDdTViYjYlNUN1N2EwZSU1Q3U1MmExJTVDdTYwM2IlNUN1NWM0MCU1Q3U4MzM2JTVDdTk2NzUlNUN1NTNiZiU1Q3U3YTBlJTVDdTUyYTElNUN1NWM0MCUyMiUyQyUyMCUyMm1haW5JZGVudGl0eSUyMiUzQSUyMCUyMjElMjIlMkMlMjAlMjJvdXRnb2luZ0J1c2luZXNzQ2VydGlmaWNhdGVVVUlEJTIyJTNBJTIwJTIyJTIyJTJDJTIwJTIydGF4X2F1dGhvcml0eV9hYmJyZXZpYXRpb24lMjIlM0ElMjAlMjIlNUN1ODMzNiU1Q3U5Njc1JTVDdTUzYmYlNUN1N2EwZSU1Q3U1MmExJTVDdTVjNDAlNUN1NjAxZCU1Q3U4MDZhJTVDdTdhMGUlNUN1NTJhMSU1Q3U2MjQwJTIyJTJDJTIwJTIyY29tcGV0ZW50X3RheF9idXJlYXVfYWJicmV2aWF0aW9uJTIyJTNBJTIwJTIyJTVDdTgzMzYlNUN1OTY3NSU1Q3U1M2JmJTVDdTdhMGUlNUN1NTJhMSU1Q3U1YzQwJTIyJTJDJTIwJTIybGFuZyUyMiUzQSUyMCUyMiUyMiUyQyUyMCUyMnJhcmVseSUyMiUzQSUyMCUyMjAlMjIlMkMlMjAlMjJhcmVhTmFtZSUyMiUzQSUyMCUyMiU1Q3U2ZTU2JTVDdTUzNTclMjIlN0Q=",
                        "key": "nebiTYWE1VmdJapw",
                        "timestamp": "20251214101042",
                        "token": "eyJhbGciOiJIUzUxMiJ9.eyJsb2dpbl91c2VyX2tleSI6IjE1MzQwMTg4MWMxMDQ2YjhiMTZjMTYyMDIwMDMzYjhmIn0.P-XL8cs2SUmNJ6qJ3cJMj4cx47EdrrzwuD6KKWeeq0-AA5P9fMu69Sakf1JIiL1G_fs--BY7EmlCAz8wQ1BQFg"
                    }
                },
                "nsrsbh_name": "测试企业有限公司",
                "nsrsbh": get_nsrsbh,
                "etax": {
                    "access_token": "eyJhbGciOiJIUzUxMiJ9.eyJsb2dpbl91c2VyX2tleSI6IjE1MzQwMTg4MWMxMDQ2YjhiMTZjMTYyMDIwMDMzYjhmIn0.P-XL8cs2SUmNJ6qJ3cJMj4cx47EdrrzwuD6KKWeeq0-AA5P9fMu69Sakf1JIiL1G_fs--BY7EmlCAz8wQ1BQFg",
                    "cookie": "C3VK=decf61;tpass_ue7c9954acea492784ac6g78939gc2e9=eyJhbGciOiJIUzUxMiJ9.eyJsb2dpbl91c2VyX2tleSI6IjU3MTUyNGJmMzExMjRhZmU5MmYyYTc0MjVhNWRjZjRkIn0.d1stRBlgxkVoZ_pz2d20v16wtElUX-LsTfH4FkX9oraMhfmvcWG5rkejFTpk_7wgFZHXTUVQp0uHPHTyq74DZQ;MM_mq4qQammP3BA4=ZWJlY2Y1OGIyNmFhZTJhMFRKPjSgPuFeTLA8WCAcnvNyNoCpg2O7LWTUf6rt03ZLKXtsn4pubJjM4HMgER85zOTP3k_v33cvQqREv5u9xDY;R8z1ETxCbJcfKium=1d3b28243eb75bc11285b318800af750;R8z1ETxCbJcfKiun=56ac4bfa47eaf36f6620b1003815a530",
                    "localStorage": ""
                },
                "individualId": "9a3ea7f16c3a958b1a6e6fb672d1665c",
                "dppt": {
                    "cookie": "refer=etax.hunan.chinatax.gov.cn;DTSwUOYx7MiWN=70abecb918c086053a6e8e3700607edccbfc8ceccb4d375093162747374c6eb2;MM_mq4qQammP3BA4=NzJkMmU0Y2U5MGQ4YjE5MhdOrhkLwZlT5wo_z2yMTVMhrfLss6DU5h1a2Z_PMLXl53l7_9JQ_NvTuyZ4NcLvxHK6nQmYBl4tTjAW9YMQjfY;R8z1ETxCbJcfKiun=4f3175b6fb4bd085bdcb816e071b71b3;lzkqow39189=8fca561efab34f07a5f3004fa9104894;SSO_SECURITY_CHECK_TOKEN=d6d84c0f886d4034957b12ba10bbde77;dzfp-ssotoken=731968d402f64f4b8df1fa65a7168f2e;R8z1ETxCbJcfKium=d6bbac4ee17b532af33571e597351c79"
                },
                "username": "测试名称"
            },
            "success": True,
            "message": "税务数字账户登录成功"
        }
        response_data_fail = {"code": "100", "data": {},"success": False, "message": "失败"}
        response_data_pass_2 = {"code": "200", "data": {"msg": "成功", "mobile": "13100000001", "taskId": 2003395250755964930},"success": True, "message": "成功"}
        rpa_qxy_zkg = get_qxy_kaig("rpa_qxy_zkg")
        login_qxy = get_qxy_kaig("login_qxy")
        login_qxy_response_data_zdy = get_qxy_kaig("login_qxy_custom_response_data_zdy")
        if rpa_qxy_zkg == "True":
            if login_qxy == "True" and get_nsrsbh =="914401012345678910":
                response = response_data_pass_2
                logger.info("RPA_QXY-提交登录-处理完成！命中发送验证码账号,响应内容如下：%s", response)
                return response
            elif login_qxy == "True" and get_nsrsbh !="914401012345678910":
                response = response_data_pass
                logger.info("RPA_QXY-提交登录-处理完成！响应内容如下：%s", response)
                return response
            elif login_qxy == "False":
                response = response_data_fail
                logger.info("RPA_QXY-提交登录-处理完成！响应内容如下：%s", response)
                return response
            elif login_qxy == "other":
                response = login_qxy_response_data_zdy
                logger.info("RPA_QXY-提交登录-处理完成！响应内容如下：%s", response)
                return response
        elif rpa_qxy_zkg == "False":
            response = response_data_fail
            logger.info("RPA_QXY-提交登录-处理完成！响应内容如下：%s", response)
            return response
        else:
            response = response_data_fail
            logger.info("RPA_QXY-提交登录-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("YSRPA-浙江登录-捕获异常！异常原因为：%s", e)
        return "程序出错了！"