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

class ZhejiangState:
    def __init__(self):
        self.rpa_zkg = "True"
        self.rpa_zj_kg = "True"
        self.rpa_zj_get_sms_code = "True"
        self.rpa_zj_login = "True"
        self.rpa_zj_get_sms_code_response_data_zdy = ""
        self.rpa_zj_login_response_data_zdy = ""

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
                    log_change("zj", key, old_value, value)
                logger.info("变量赋值-处理完成！变量KEY:%s赋值为:%s", key, value)
                return getattr(self, key)
            else:
                logger.warning("变量赋值-处理异常！不存在的变量名：%s", key)
                return None
        except Exception as e:
            logger.error("变量赋值-捕获异常！异常原因为：%s", e)
            return "程序出错了！"

Zhejiang_state = ZhejiangState()

def kaig_rpays_zhejiang():
    try:
        if request.method == 'POST':
            if 'rpa_zkg' in request.form:
                rpa_zkg = request.form['rpa_zkg']
                Zhejiang_state.bianliang("rpa_zkg", rpa_zkg)
            if 'rpa_zj_kg' in request.form:
                rpa_zj_kg = str(request.form['rpa_zj_kg'])
                Zhejiang_state.bianliang("rpa_zj_kg", rpa_zj_kg)
            if 'rpa_zj_get_sms_code' in request.form:
                rpa_zj_get_sms_code = str(request.form['rpa_zj_get_sms_code'])
                Zhejiang_state.bianliang("rpa_zj_get_sms_code", rpa_zj_get_sms_code)
                rpa_zj_get_sms_code_response_data_zdy = request.form['rpa_zj_get_sms_code_custom_response']
                Zhejiang_state.bianliang("rpa_zj_get_sms_code_response_data_zdy", rpa_zj_get_sms_code_response_data_zdy)
            if 'rpa_zj_login' in request.form:
                ysrpa_zhejiang_login = str(request.form['rpa_zj_login'])
                Zhejiang_state.bianliang("rpa_zj_login", ysrpa_zhejiang_login)
                rpa_zj_login_response_data_zdy = request.form['rpa_zj_login_custom_response']
                Zhejiang_state.bianliang("rpa_zj_login_response_data_zdy", rpa_zj_login_response_data_zdy)


        return render_template('rpays_zhejiang.html',
                               rpa_zkg=Zhejiang_state.rpa_zkg,
                               rpa_zj_kg=Zhejiang_state.rpa_zj_kg,
                               rpa_zj_get_sms_code=Zhejiang_state.rpa_zj_get_sms_code,
                               rpa_zj_login=Zhejiang_state.rpa_zj_login
                               )
    except Exception as e:
        logger.error("获取开关状态-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def get_zhejiang_kaig(var_name):
    logger.debug("获取开关变量值-开始处理")
    try:
        response = getattr(Zhejiang_state, var_name)
        logger.debug("获取开关变量值-处理完成！传入KYE为：%s,VALUS为：%s",var_name,response)
        return response
    except Exception as e:
        logger.error("获取开关变量值-捕获异常！异常原因为：%s", e)
        return "程序出错了！"
