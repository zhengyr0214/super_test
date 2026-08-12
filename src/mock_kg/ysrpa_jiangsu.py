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

class JiangsuState:
    def __init__(self):
        self.rpa_zkg = "True"
        self.rpa_js_kg = "True"
        self.rpa_js_get_sms_code = "True"
        self.rpa_js_login = "True"
        self.rpa_js_get_sms_code_response_data_zdy = ""
        self.rpa_js_login_response_data_zdy = ""

    def bianliang(self, key, value):
        old_value = getattr(self, key, "")
        # 检查传入的变量名是否存在于 shouzhan_state 实例中
        logger.info("变量赋值-开始处理,传入KYE为：%s,VALUS为：%s", key, value)
        try:
            if hasattr(self, key):
                # 修改实例变量的值
                setattr(self, key, value)
                # 记录修改
                if str(old_value) != str(value):
                    from datetime import datetime
                    log_change("js", key, old_value, value)
                logger.info("变量赋值-处理完成！变量KEY:%s赋值为:%s", key, value)
                return getattr(self, key)
            else:
                logger.warning("变量赋值-处理异常！不存在的变量名：%s", key)
                return None
        except Exception as e:
            logger.error("变量赋值-捕获异常！异常原因为：%s", e)
            return "程序出错了！"

Jiangsu_State = JiangsuState()

def kaig_rpays_jiangsu():
    try:
        if request.method == 'POST':
            if 'rpa_zkg' in request.form:
                rpa_zkg = request.form['rpa_zkg']
                Jiangsu_State.bianliang("rpa_zkg", rpa_zkg)
            if 'rpa_js_kg' in request.form:
                rpa_js_kg = str(request.form['rpa_js_kg'])
                Jiangsu_State.bianliang("rpa_js_kg", rpa_js_kg)
            if 'rpa_js_get_sms_code' in request.form:
                rpa_js_get_sms_code = str(request.form['rpa_js_get_sms_code'])
                Jiangsu_State.bianliang("rpa_js_get_sms_code", rpa_js_get_sms_code)
                rpa_js_get_sms_code_response_data_zdy = request.form['rpa_js_get_sms_code_custom_response']
                Jiangsu_State.bianliang("rpa_js_get_sms_code_response_data_zdy", rpa_js_get_sms_code_response_data_zdy)
            if 'rpa_js_login' in request.form:
                rpa_js_login = str(request.form['rpa_js_login'])
                Jiangsu_State.bianliang("rpa_js_login", rpa_js_login)
                rpa_js_login_response_data_zdy = request.form['rpa_js_login_custom_response']
                Jiangsu_State.bianliang("rpa_js_login_response_data_zdy", rpa_js_login_response_data_zdy)


        return render_template('rpays_jiangsu.html',
                               rpa_zkg=Jiangsu_State.rpa_zkg,
                               rpa_js_kg=Jiangsu_State.rpa_js_kg,
                               rpa_js_get_sms_code=Jiangsu_State.rpa_js_get_sms_code,
                               rpa_js_login=Jiangsu_State.rpa_js_login
                               )
    except Exception as e:
        logger.error("获取开关状态-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def get_jiangsu_kaig(var_name):
    logger.debug("获取开关变量值-开始处理")
    try:
        response = getattr(Jiangsu_State, var_name)
        logger.debug("获取开关变量值-处理完成！传入KYE为：%s,VALUS为：%s",var_name,response)
        return response
    except Exception as e:
        logger.error("获取开关变量值-捕获异常！异常原因为：%s", e)
        return "程序出错了！"
