# -*- coding: utf-8 -*-
from flask import Flask, request, render_template, jsonify, after_this_request
import xml.etree.ElementTree as ET
import json
from mock_kg.ysrpa_zhejiang import get_zhejiang_kaig
import logging
import time
from config.logging_config import setup_logging

# 在程序最开始配置日志
setup_logging(
    log_level=logging.DEBUG,
    log_dir="logs",
    console_output=True,
    file_output=True
)

logger = logging.getLogger(__name__)

def get_login_3300():
    logger.info("YSRPA-浙江登录-开始处理")
    try:
        request_data = request.get_json()
        logger.debug("YSRPA-浙江登录-接收入参：%s", request_data)
        time.sleep(1)
        data = request_data.get('data', {})
        response_data_pass = '{"code": "0", "msg": "成功","data":"http://www.baidu.com/xx?xmlParams=zQlNEhgicBkx4KIsRbFeN8ru4fcB%2BUoCGPUEMHK0wBpyK%2B%2BzJfrs2BeBP0v%2FziokRq9v8JlCIAWSwyT3wIUoi%2FkP26f%2FHGd4v1Atxs45zHjJkGkLQfEaJZa5oJbSUHc3BqfphhV3jdCndj9sgojNWXgKt%2FYY39Zd0Gz%2FA5e5VAMuUa5kiHFHDm6F6RsX8mLAbHwFmpR05gngaL9Mpzcy2poBnx2TtGpUUbxsgkuvaUUGq7RKwsbJfCCLb15Htdrva9z5XrFngq9lRjuJrvMK%2BDg4ginGux9nscFChcGeGo96ZW%2FZc0D1Ee9CZbqa6yigN7Ei%2Fyq63%2Fi01xR0zDl8qnWJzSd26cfynHqj1jPTMqfbWK2%2FCi%2FiQy1O9L1zHtzYpUqDCBA9w34DlDy5z40nhGwCPJUzqFcwBpaeDalFrz1R0WHgGWFtg3yJUUx30fb5urycix2xtWecXMuQ4%2FUSnuoyY3PSOBm5BU6vp2xslZtw2OGu627TU208A4X1fKTEob%2BB8pvabRJA5F6YjSLlTG4gPJ03%2B4KiX8Zsb7QRLJd689ErFMaMZnvlwTHi9%2BH2sb7w2z1V94gKM78awb4aMuSXYcCvQjTj39%2FNZKmr1kFRq0yCZrdJIaazVgSC2xXon6IrYbfNUqGmmpv%2BgKlYEg5NhCkT8y8UbAzr15UQyrJzGwRF0T414rqB8aquF66%2B1ntr4FZrlYOKz5d7gRNiIVrAd7lOknwf3VWKQtD4f9iwcpnp%2BonPMeJhatXngIeDf2fYR%2BXZAAyQWh7WjhDDB114qCUBxFUS0DGNBBtluP5s0a8WHyaGXHAq8gGGgIO0d0QYVN00vlc55bAS4EK0TrPnSNNXtXdlaQdTm8P%2F9VSZy6PVfT7VxgjWvT7QxCylDEhlQYK6TuKs4q4aGJS1wLm7MMGKHDh349fdnfyT%2Bz6my7giKUSr%2BwLy0h9VIFuQuTUHBLluv1eFb%2FoVFCgT0qVKA8CrqNWO3js%2Bivq9nsFPc0MQZlTuvtqb%2BcH3eEFqPxLwRbFjtGM%2BWuT2pVcq9KVFfVfkt%2BsmIaCE2YHaL%2FqurcuYX8OXZtXouMVZm9zoRllB1%2BzEHEc4dE%2BF05SXbQHfkE5F5zW1kYvbWVzm1YAMX27uDS8DRyqfsk6coa3%2Bx75%2B8Ajm9ZOiHAiK3reJ3zMO9Ivn66xR2C3eaHuMrGHY6CXwu6%2BIgyl4KtdsI6RprBlbyqoHJCgkm4cqkwXwhrdkHprL2vTgkxbR1O7RcmlXNjc8HajZRZ3nIwnhHBepNXAQqJ%2BICIbd51lNBPcdMFj9zJNsfXPIZJZfwVprXz4GM8bEomFyfBJ0PRmna22VLx%2FQqtXMMFO24Terwp1XlA%3D%3D"}'
        response_data_fail = '{"code": "-1", "msg": "失败","data":""}'
        rpa_zkg = get_zhejiang_kaig("rpa_zkg")
        rpa_zj_kg = get_zhejiang_kaig("rpa_zj_kg")
        rpa_zj_login = get_zhejiang_kaig("rpa_zj_login")
        rpa_zj_login_response_data_zdy = get_zhejiang_kaig("rpa_zj_login_response_data_zdy")
        if rpa_zkg == "True" and rpa_zj_kg == "True" and rpa_zj_login == "True":
            response = response_data_pass
            logger.info("YSRPA-浙江登录-处理完成！响应内容如下：%s", response)
            return response
        elif rpa_zkg == "True" and rpa_zj_kg == "True" and rpa_zj_login == "False":
            response = response_data_fail
            logger.info("YSRPA-浙江登录-处理完成！响应内容如下：%s", response)
            return response
        elif rpa_zkg == "True" and rpa_zj_kg == "False":
            response = response_data_fail
            logger.info("YSRPA-浙江登录-处理完成！响应内容如下：%s", response)
            return response
        elif rpa_zkg == "False" and rpa_zj_kg == "False":
            response = response_data_fail
            logger.info("YSRPA-浙江登录-处理完成！响应内容如下：%s", response)
            return response
        elif rpa_zkg == "False" and rpa_zj_kg == "True":
            response = response_data_fail
            logger.info("YSRPA-浙江登录-处理完成！响应内容如下：%s", response)
            return response
        elif rpa_zkg == "True" and rpa_zj_kg == "True" and rpa_zj_login == "other":
            response = rpa_zj_login_response_data_zdy
            logger.info("YSRPA-浙江登录-处理完成！响应内容如下：%s", response)
            return response
        else:
            response = response_data_fail
            logger.info("YSRPA-浙江登录-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("YSRPA-浙江登录-捕获异常！异常原因为：%s", e)
        return "程序出错了！"