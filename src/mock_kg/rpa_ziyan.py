# -*- coding: utf-8 -*-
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


class ZiyanState:
    def __init__(self):
        self.zy_zkg = "True"
        self.zy_kyxkg = "True"
        self.zy_applykg = "True"
        self.zy_submitkg = "True"
        self.zy_sendMobileCodekg = "True"
        self.zy_codesubmitkg = "True"
        self.zy_querykg = "True"
        self.zy_kyxkg_response_data_zdy = "True"
        self.zy_applykg_response_data_zdy = "True"
        self.zy_submitkg_response_data_zdy = "True"
        self.zy_sendMobileCodekg_response_data_zdy = "True"
        self.zy_codesubmitkg_response_data_zdy = "True"
        self.zy_querykg_response_data_zdy = "True"
        self.zy_diqu = None
        self.zy_sjh = "131****0424"


    def bianliang(self, key, value):
        logger.info("变量赋值-开始处理,传入KYE为：%s,VALUS为：%s", key, value)
        try:
            old_value = getattr(self, key, '')
            if hasattr(self, key):
                setattr(self, key, value)
                logger.info("变量赋值-处理完成！变量KEY:%s赋值为:%s", key, value)
                # 记录修改日志
                if str(old_value) != str(value):
                    log_change("zy", key, old_value, value)
                return getattr(self, key)
            else:
                logger.warning("变量赋值-处理异常！不存在的变量名：%s", key)
                return None
        except Exception as e:
            logger.error("变量赋值-捕获异常！异常原因为：%s", e)
            return "程序出错了！"

ziyan_state = ZiyanState()

def rpa_ziyan():
    try:
        if request.method == 'POST':
            # 更新 zy_zkg 的值
            if 'zy_zkg' in request.form:
                zy_zkg = request.form['zy_zkg']
                ziyan_state.bianliang("zy_zkg", zy_zkg)
            # 更新 zy_kyxkg 的值
            if 'zy_kyxkg' in request.form:
                zy_kyxkg = str(request.form['zy_kyxkg'])
                ziyan_state.bianliang("zy_kyxkg", zy_kyxkg)
                zy_kyxkg_response_data_zdy = request.form['zy_kyxkg_custom_response']
                ziyan_state.bianliang("zy_kyxkg_response_data_zdy", zy_kyxkg_response_data_zdy)
            if 'zy_applykg' in request.form:
                zy_applykg = str(request.form['zy_applykg'])
                ziyan_state.bianliang("zy_applykg", zy_applykg)
                zy_applykg_response_data_zdy = request.form['zy_applykg_custom_response']
                ziyan_state.bianliang("zy_applykg_response_data_zdy", zy_applykg_response_data_zdy)
            if 'zy_submitkg' in request.form:
                zy_submitkg = str(request.form['zy_submitkg'])
                ziyan_state.bianliang("zy_submitkg", zy_submitkg)
                zy_submitkg_response_data_zdy = request.form['zy_submitkg_custom_response']
                ziyan_state.bianliang("zy_submitkg_response_data_zdy", zy_submitkg_response_data_zdy)
            if 'zy_sendMobileCodekg' in request.form:
                zy_sendMobileCodekg = str(request.form['zy_sendMobileCodekg'])
                ziyan_state.bianliang("zy_sendMobileCodekg", zy_sendMobileCodekg)
                zy_sendMobileCodekg_response_data_zdy = request.form['zy_sendMobileCodekg_custom_response']
                ziyan_state.bianliang("zy_sendMobileCodekg_response_data_zdy", zy_sendMobileCodekg_response_data_zdy)
            if 'zy_codesubmitkg' in request.form:
                zy_codesubmitkg = str(request.form['zy_codesubmitkg'])
                ziyan_state.bianliang("zy_codesubmitkg", zy_codesubmitkg)
                zy_codesubmitkg_response_data_zdy = request.form['zy_codesubmitkg_custom_response']
                ziyan_state.bianliang("zy_codesubmitkg_response_data_zdy", zy_codesubmitkg_response_data_zdy)
            if 'zy_querykg' in request.form:
                zy_querykg = str(request.form['zy_querykg'])
                ziyan_state.bianliang("zy_querykg", zy_querykg)
                zy_querykg_response_data_zdy = request.form['zy_querykg_custom_response']
                ziyan_state.bianliang("zy_querykg_response_data_zdy", zy_querykg_response_data_zdy)

        return render_template('ziyan.html',
                               zy_zkg=ziyan_state.zy_zkg,
                               zy_kyxkg=ziyan_state.zy_kyxkg,
                               zy_kyxkg_custom=ziyan_state.zy_kyxkg_response_data_zdy,
                               zy_applykg=ziyan_state.zy_applykg,
                               zy_applykg_custom=ziyan_state.zy_applykg_response_data_zdy,
                               zy_submitkg=ziyan_state.zy_submitkg,
                               zy_submitkg_custom=ziyan_state.zy_submitkg_response_data_zdy,
                               zy_sendMobileCodekg=ziyan_state.zy_sendMobileCodekg,
                               zy_sendMobileCodekg_custom=ziyan_state.zy_sendMobileCodekg_response_data_zdy,
                               zy_codesubmitkg=ziyan_state.zy_codesubmitkg,
                               zy_codesubmitkg_custom=ziyan_state.zy_codesubmitkg_response_data_zdy,
                               zy_querykg=ziyan_state.zy_querykg,
                               zy_querykg_custom=ziyan_state.zy_querykg_response_data_zdy)
    except Exception as e:
        logger.error("获取开关状态-捕获异常！异常原因为：%s", e)
        return "程序出错了！"

def get_ziyan_kaig(var_name):
    logger.debug("获取开关变量值-开始处理")
    try:
        response = getattr(ziyan_state, var_name)
        logger.debug("获取开关变量值-处理完成！传入KYE为：%s,VALUS为：%s",var_name,response)
        return response
    except Exception as e:
        logger.error("获取开关变量值-捕获异常！异常原因为：%s", e)
        return "程序出错了！"
