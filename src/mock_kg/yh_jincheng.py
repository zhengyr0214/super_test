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

class JinchengState:
    def __init__(self):
        self.jcyh_zkg = "True"
        self.jcyh_gxsq = "True"
        self.jcyh_gxsq_response_data_zdy = "True"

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
                    log_change("jc", key, old_value, value)
                logger.info("变量赋值-处理完成！变量KEY:%s赋值为:%s", key, value)
                return getattr(self, key)
            else:
                logger.warning("变量赋值-处理异常！不存在的变量名：%s", key)
                return None
        except Exception as e:
            logger.error("变量赋值-捕获异常！异常原因为：%s", e)
            return "程序出错了！"

Jincheng_State = JinchengState()

def kaig_yh_jincheng():
    try:
        if request.method == 'POST':
            if 'jcyh_zkg' in request.form:
                jcyh_zkg = request.form['jcyh_zkg']
                Jincheng_State.bianliang("jcyh_zkg", jcyh_zkg)
            if 'jcyh_gxsq' in request.form:
                jcyh_gxsq = str(request.form['jcyh_gxsq'])
                Jincheng_State.bianliang("jcyh_gxsq", jcyh_gxsq)
                jcyh_gxsq_response_data_zdy = request.form['jcyh_gxsq_custom_response']
                Jincheng_State.bianliang("jcyh_gxsq_response_data_zdy", jcyh_gxsq_response_data_zdy)

        return render_template('qlyh.html',
                               jcyh_zkg=Jincheng_State.jcyh_zkg,
                               jcyh_gxsq=Jincheng_State.jcyh_gxsq
                               )
    except Exception as e:
        logger.error("获取开关状态-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def get_jincheng_kaig(var_name):
    logger.debug("获取开关变量值-开始处理")
    try:
        response = getattr(Jincheng_State, var_name)
        logger.debug("获取开关变量值-处理完成！传入KYE为：%s,VALUS为：%s",var_name,response)
        return response
    except Exception as e:
        logger.error("获取开关变量值-捕获异常！异常原因为：%s", e)
        return "程序出错了！"
