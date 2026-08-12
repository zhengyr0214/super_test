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


class ShouzhanState:
    def __init__(self):
        self.sz_zkg = "True"
        self.sz_kyxkg = "True"
        self.sz_applykg = "True"
        self.sz_submitkg = "True"
        self.sz_sendMobileCodekg = "True"
        self.sz_codesubmitkg = "True"
        self.sz_querykg = "True"
        self.sz_kyxkg_response_data_zdy = "True"
        self.sz_applykg_response_data_zdy = "True"
        self.sz_submitkg_response_data_zdy = "True"
        self.sz_sendMobileCodekg_response_data_zdy = "True"
        self.sz_codesubmitkg_response_data_zdy = "True"
        self.sz_querykg_response_data_zdy = "True"
        self.sz_diqu = None
        self.sz_sjh = "131****0424"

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
                    log_change("sz", key, old_value, value)
                logger.info("变量赋值-处理完成！变量KEY:%s赋值为:%s", key, value)
                return getattr(self, key)
            else:
                logger.warning("变量赋值-处理异常！不存在的变量名：%s", key)
                return None
        except Exception as e:
            logger.error("变量赋值-捕获异常！异常原因为：%s", e)
            return "程序出错了！"

Shouzhan_state = ShouzhanState()

def rpa_shouzhan():
    try:
        if request.method == 'POST':
            # 更新 sz_zkg 的值
            if 'sz_zkg' in request.form:
                sz_zkg = request.form['sz_zkg']
                Shouzhan_state.bianliang("sz_zkg", sz_zkg)
            # 更新 sz_kyxkg 的值
            if 'sz_kyxkg' in request.form:
                sz_kyxkg = str(request.form['sz_kyxkg'])
                Shouzhan_state.bianliang("sz_kyxkg", sz_kyxkg)
                sz_kyxkg_response_data_zdy = request.form['sz_kyxkg_custom_response']
                Shouzhan_state.bianliang("sz_kyxkg_response_data_zdy", sz_kyxkg_response_data_zdy)
            if 'sz_applykg' in request.form:
                sz_applykg = str(request.form['sz_applykg'])
                Shouzhan_state.bianliang("sz_applykg", sz_applykg)
                sz_applykg_response_data_zdy = request.form['sz_applykg_custom_response']
                Shouzhan_state.bianliang("sz_applykg_response_data_zdy", sz_applykg_response_data_zdy)
            if 'sz_submitkg' in request.form:
                sz_submitkg = str(request.form['sz_submitkg'])
                Shouzhan_state.bianliang("sz_submitkg", sz_submitkg)
                sz_submitkg_response_data_zdy = request.form['sz_submitkg_custom_response']
                Shouzhan_state.bianliang("sz_submitkg_response_data_zdy", sz_submitkg_response_data_zdy)
            if 'sz_sendMobileCodekg' in request.form:
                sz_sendMobileCodekg = str(request.form['sz_sendMobileCodekg'])
                Shouzhan_state.bianliang("sz_sendMobileCodekg", sz_sendMobileCodekg)
                sz_sendMobileCodekg_response_data_zdy = request.form['sz_sendMobileCodekg_custom_response']
                Shouzhan_state.bianliang("sz_sendMobileCodekg_response_data_zdy", sz_sendMobileCodekg_response_data_zdy)
            if 'sz_codesubmitkg' in request.form:
                sz_codesubmitkg = str(request.form['sz_codesubmitkg'])
                Shouzhan_state.bianliang("sz_codesubmitkg", sz_codesubmitkg)
                sz_codesubmitkg_response_data_zdy = request.form['sz_codesubmitkg_custom_response']
                Shouzhan_state.bianliang("sz_codesubmitkg_response_data_zdy", sz_codesubmitkg_response_data_zdy)
            if 'sz_querykg' in request.form:
                sz_querykg = str(request.form['sz_querykg'])
                Shouzhan_state.bianliang("sz_querykg", sz_querykg)
                sz_querykg_response_data_zdy = request.form['sz_querykg_custom_response']
                Shouzhan_state.bianliang("sz_querykg_response_data_zdy", sz_querykg_response_data_zdy)

        return render_template('shouzhan.html',
                               sz_zkg=Shouzhan_state.sz_zkg,
                               sz_kyxkg=Shouzhan_state.sz_kyxkg,
                               sz_kyxkg_custom=Shouzhan_state.sz_kyxkg_response_data_zdy,
                               sz_applykg=Shouzhan_state.sz_applykg,
                               sz_applykg_custom=Shouzhan_state.sz_applykg_response_data_zdy,
                               sz_submitkg=Shouzhan_state.sz_submitkg,
                               sz_submitkg_custom=Shouzhan_state.sz_submitkg_response_data_zdy,
                               sz_sendMobileCodekg=Shouzhan_state.sz_sendMobileCodekg,
                               sz_sendMobileCodekg_custom=Shouzhan_state.sz_sendMobileCodekg_response_data_zdy,
                               sz_codesubmitkg=Shouzhan_state.sz_codesubmitkg,
                               sz_codesubmitkg_custom=Shouzhan_state.sz_codesubmitkg_response_data_zdy,
                               sz_querykg=Shouzhan_state.sz_querykg,
                               sz_querykg_custom=Shouzhan_state.sz_querykg_response_data_zdy)
    except Exception as e:
        logger.error("获取开关状态-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def get_shouzhan_kaig(var_name):
    logger.debug("获取开关变量值-开始处理")
    try:
        response = getattr(Shouzhan_state, var_name)
        logger.debug("获取开关变量值-处理完成！传入KYE为：%s,VALUS为：%s",var_name,response)
        return response
    except Exception as e:
        logger.error("获取开关变量值-捕获异常！异常原因为：%s", e)
        return "程序出错了！"

