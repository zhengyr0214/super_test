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
        self.ysrpa_zkg = "True"
        self.ysrpa_submit = "True"
        self.ysrpa_sendSmsCode = "True"
        self.ysrpa_submitSmsCode = "True"
        self.ysrpa_getPhoneNumberSecond = "True"
        self.ysrpa_sendSmsCodeSecond = "True"
        self.ysrpa_submitSmsCodeSecond = "True"
        self.ysrpa_confirmAuth = "True"
        self.ysrpa_submit_custom_response_data_zdy = ""
        self.ysrpa_sendSmsCode_custom_response_data_zdy = ""
        self.ysrpa_submitSmsCode_custom_response_data_zdy = ""
        self.ysrpa_getPhoneNumberSecond_custom_response_data_zdy = ""
        self.ysrpa_sendSmsCodeSecond_custom_response_data_zdy = ""
        self.ysrpa_submitSmsCodeSecond_custom_response_data_zdy = ""
        self.ysrpa_confirmAuth_custom_response_data_zdy = ""

    def bianliang(self, key, value):
        logger.info("变量赋值-开始处理,传入KYE为：%s,VALUS为：%s", key, value)
        try:
            old_value = getattr(self, key, '')
            if hasattr(self, key):
                setattr(self, key, value)
                logger.info("变量赋值-处理完成！变量KEY:%s赋值为:%s", key, value)
                if str(old_value) != str(value):
                    log_change("ya", key, old_value, value)
                return getattr(self, key)
            else:
                logger.warning("变量赋值-处理异常！不存在的变量名：%s", key)
                return None
        except Exception as e:
            logger.error("变量赋值-捕获异常！异常原因为：%s", e)
            return "程序出错了！"

Auth_State = AuthState()

def kaig_ysrpa_auth():
    try:
        if request.method == 'POST':
            if 'ysrpa_zkg' in request.form:
                ysrpa_zkg = request.form['ysrpa_zkg']
                Auth_State.bianliang("ysrpa_zkg", ysrpa_zkg)
            if 'ysrpa_submit' in request.form:
                ysrpa_submit = str(request.form['ysrpa_submit'])
                Auth_State.bianliang("ysrpa_submit", ysrpa_submit)
                ysrpa_submit_response_data_zdy = request.form['ysrpa_submit_custom_response']
                print(ysrpa_submit_response_data_zdy)
                Auth_State.bianliang("ysrpa_submit_custom_response_data_zdy", ysrpa_submit_response_data_zdy)
            if 'ysrpa_sendSmsCode' in request.form:
                ysrpa_sendSmsCode = str(request.form['ysrpa_sendSmsCode'])
                Auth_State.bianliang("ysrpa_sendSmsCode", ysrpa_sendSmsCode)
                ysrpa_sendSmsCode_response_data_zdy = request.form['ysrpa_sendSmsCode_custom_response']
                Auth_State.bianliang("ysrpa_sendSmsCode_custom_response_data_zdy", ysrpa_sendSmsCode_response_data_zdy)
            if 'ysrpa_submitSmsCode' in request.form:
                ysrpa_submitSmsCode = str(request.form['ysrpa_submitSmsCode'])
                Auth_State.bianliang("ysrpa_submitSmsCode", ysrpa_submitSmsCode)
                ysrpa_submitSmsCode_response_data_zdy = request.form['ysrpa_submitSmsCode_custom_response']
                Auth_State.bianliang("ysrpa_submitSmsCode_custom_response_data_zdy", ysrpa_submitSmsCode_response_data_zdy)
            if 'ysrpa_getPhoneNumberSecond' in request.form:
                ysrpa_getPhoneNumberSecond = str(request.form['ysrpa_getPhoneNumberSecond'])
                Auth_State.bianliang("ysrpa_getPhoneNumberSecond", ysrpa_getPhoneNumberSecond)
                ysrpa_getPhoneNumberSecond_response_data_zdy = request.form['ysrpa_getPhoneNumberSecond_custom_response']
                Auth_State.bianliang("ysrpa_getPhoneNumberSecond_custom_response_data_zdy", ysrpa_getPhoneNumberSecond_response_data_zdy)
            if 'ysrpa_sendSmsCodeSecond' in request.form:
                ysrpa_sendSmsCodeSecond = str(request.form['ysrpa_sendSmsCodeSecond'])
                Auth_State.bianliang("ysrpa_sendSmsCodeSecond", ysrpa_sendSmsCodeSecond)
                ysrpa_sendSmsCodeSecond_response_data_zdy = request.form['ysrpa_sendSmsCodeSecond_custom_response']
                Auth_State.bianliang("ysrpa_sendSmsCodeSecond_custom_response_data_zdy", ysrpa_sendSmsCodeSecond_response_data_zdy)
            if 'ysrpa_submitSmsCodeSecond' in request.form:
                ysrpa_submitSmsCodeSecond = str(request.form['ysrpa_submitSmsCodeSecond'])
                Auth_State.bianliang("ysrpa_submitSmsCodeSecond", ysrpa_submitSmsCodeSecond)
                ysrpa_submitSmsCodeSecond_response_data_zdy = request.form['ysrpa_submitSmsCodeSecond_custom_response']
                Auth_State.bianliang("ysrpa_submitSmsCodeSecond_custom_response_data_zdy", ysrpa_submitSmsCodeSecond_response_data_zdy)
            if 'ysrpa_confirmAuth' in request.form:
                ysrpa_confirmAuth = str(request.form['ysrpa_confirmAuth'])
                Auth_State.bianliang("ysrpa_confirmAuth", ysrpa_confirmAuth)
                ysrpa_confirmAuth_response_data_zdy = request.form['ysrpa_confirmAuth_custom_response']
                Auth_State.bianliang("ysrpa_confirmAuth_custom_response_data_zdy", ysrpa_confirmAuth_response_data_zdy)


        return render_template('ysrpa_auth.html',
                               ysrpa_zkg=Auth_State.ysrpa_zkg,
                               ysrpa_submit=Auth_State.ysrpa_submit,
                               ysrpa_sendSmsCode=Auth_State.ysrpa_sendSmsCode,
                               ysrpa_submitSmsCode=Auth_State.ysrpa_submitSmsCode,
                               ysrpa_getPhoneNumberSecond=Auth_State.ysrpa_getPhoneNumberSecond,
                               ysrpa_sendSmsCodeSecond=Auth_State.ysrpa_sendSmsCodeSecond,
                               ysrpa_submitSmsCodeSecond=Auth_State.ysrpa_submitSmsCodeSecond,
                               ysrpa_confirmAuth=Auth_State.ysrpa_confirmAuth
                               )
    except Exception as e:
        logger.error("获取开关状态-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def get_auth_kaig(var_name):
    logger.debug("获取开关变量值-开始处理")
    try:
        response = getattr(Auth_State, var_name)
        logger.debug("获取开关变量值-处理完成！传入KYE为：%s,VALUS为：%s",var_name,response)
        return response
    except Exception as e:
        logger.error("获取开关变量值-捕获异常！异常原因为：%s", e)
        return "程序出错了！"
