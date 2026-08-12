from flask import request, render_template
import logging
from config.logging_config import setup_logging

# 在程序最开始配置日志
setup_logging(
    log_level=logging.DEBUG,
    log_dir="logs",
    console_output=True,
    file_output=True
)

logger = logging.getLogger(__name__)
from .mock_logger import log_change

class AuthState:
    def __init__(self):
        self.rpa_qxy_zkg = "True"
        self.login_qxy = "True"
        self.submitValidCode_qxy = "True"
        self.login_qxy_custom_response_data_zdy = ""
        self.submitValidCode_qxy_custom_response_data_zdy = ""

    def bianliang(self, key, value):
        logger.info("变量赋值-开始处理,传入KYE为：%s,VALUS为：%s", key, value)
        try:
            old_value = getattr(self, key, '')
            if hasattr(self, key):
                setattr(self, key, value)
                logger.info("变量赋值-处理完成！变量KEY:%s赋值为:%s", key, value)
                if str(old_value) != str(value):
                    log_change("qx", key, old_value, value)
                return getattr(self, key)
            else:
                logger.warning("变量赋值-处理异常！不存在的变量名：%s", key)
                return None
        except Exception as e:
            logger.error("变量赋值-捕获异常！异常原因为：%s", e)
            return "程序出错了！"

Auth_State = AuthState()

def kaig_rpa_qxy():
    try:
        if request.method == 'POST':
            if 'rpa_qxy_zkg' in request.form:
                rpa_qxy_zkg = request.form['rpa_qxy_zkg']
                Auth_State.bianliang("rpa_qxy_zkg", rpa_qxy_zkg)
            if 'login_qxy' in request.form:
                login_qxy = str(request.form['login_qxy'])
                Auth_State.bianliang("login_qxy", login_qxy)
                login_qxy_response_data_zdy = request.form['login_qxy_custom_response']
                Auth_State.bianliang("login_qxy_custom_response_data_zdy", login_qxy_response_data_zdy)
            if 'submitValidCode_qxy' in request.form:
                submitValidCode_qxy = str(request.form['submitValidCode_qxy'])
                Auth_State.bianliang("submitValidCode_qxy", submitValidCode_qxy)
                submitValidCode_qxy_response_data_zdy = request.form['submitValidCode_qxy_custom_response']
                Auth_State.bianliang("submitValidCode_qxy_custom_response_data_zdy", submitValidCode_qxy_response_data_zdy)


        return render_template('rpa_qxy.html',
                               rpa_qxy_zkg=Auth_State.rpa_qxy_zkg,
                               login_qxy=Auth_State.login_qxy,
                               login_qxy_custom=Auth_State.login_qxy_custom_response_data_zdy,
                               submitValidCode_qxy=Auth_State.submitValidCode_qxy,
                               submitValidCode_qxy_custom=Auth_State.submitValidCode_qxy_custom_response_data_zdy
                               )
    except Exception as e:
        logger.error("获取开关状态-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def get_qxy_kaig(var_name):
    logger.debug("获取开关变量值-开始处理")
    try:
        response = getattr(Auth_State, var_name)
        logger.debug("获取开关变量值-处理完成！传入KYE为：%s,VALUS为：%s",var_name,response)
        return response
    except Exception as e:
        logger.error("获取开关变量值-捕获异常！异常原因为：%s", e)
        return "程序出错了！"
