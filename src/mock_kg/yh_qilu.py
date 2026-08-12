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

class QiluState:
    def __init__(self):
        self.qlyh_zkg = True
        self.qlyh_sdsq = True
        self.qlyh_qdsq = True
        self.qlyh_tjsq = True
        self.qlyh_qdyzm = True
        self.qlyh_sdqx = True
        self.qlyh_qdqx = True
        self.qlyh_tjqx = True
        self.qlyh_sdsq_response_data_zdy = True
        self.qlyh_qdsq_response_data_zdy = True
        self.qlyh_tjsq_response_data_zdy = True
        self.sz_applykg_response_data_zdy = True
        self.qlyh_qdyzm_response_data_zdy = True
        self.qlyh_sdqx_response_data_zdy = True
        self.qlyh_qdqx_response_data_zdy = True
        self.qlyh_tjqx_response_data_zdy = True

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
                    log_change("ql", key, old_value, value)
                logger.info("变量赋值-处理完成！变量KEY:%s赋值为:%s", key, value)
                return getattr(self, key)
            else:
                logger.warning("变量赋值-处理异常！不存在的变量名：%s", key)
                return None
        except Exception as e:
            logger.error("变量赋值-捕获异常！异常原因为：%s", e)
            return "程序出错了！"

Qilu_State = QiluState()

def kaig_yh_qilu():
    try:
        if request.method == 'POST':
            if 'qlyh_zkg' in request.form:
                qlyh_zkg = request.form['qlyh_zkg']
                Qilu_State.bianliang("qlyh_zkg", qlyh_zkg)
            if 'qlyh_sdsq' in request.form:
                qlyh_sdsq = str(request.form['qlyh_sdsq'])
                Qilu_State.bianliang("qlyh_sdsq", qlyh_sdsq)
                qlyh_sdsq_response_data_zdy = request.form['qlyh_sdsq_custom_response']
                Qilu_State.bianliang("qlyh_sdsq_response_data_zdy", qlyh_sdsq_response_data_zdy)
            if 'qlyh_qdsq' in request.form:
                qlyh_qdsq = str(request.form['qlyh_qdsq'])
                Qilu_State.bianliang("qlyh_qdsq", qlyh_qdsq)
                qlyh_qdsq_response_data_zdy = request.form['qlyh_qdsq_custom_response']
                Qilu_State.bianliang("qlyh_qdsq_response_data_zdy", qlyh_qdsq_response_data_zdy)
            if 'qlyh_tjsq' in request.form:
                qlyh_tjsq = str(request.form['qlyh_tjsq'])
                Qilu_State.bianliang("qlyh_tjsq", qlyh_tjsq)
                qlyh_tjsq_response_data_zdy = request.form['qlyh_tjsq_custom_response']
                Qilu_State.bianliang("sqlyh_tjsq_response_data_zdy", qlyh_tjsq_response_data_zdy)
            if 'qlyh_qdyzm' in request.form:
                qlyh_qdyzm = str(request.form['qlyh_qdyzm'])
                Qilu_State.bianliang("qlyh_qdyzm", qlyh_qdyzm)
                qlyh_qdyzm_response_data_zdy = request.form['qlyh_qdyzm_custom_response']
                Qilu_State.bianliang("qlyh_qdyzm_response_data_zdy", qlyh_qdyzm_response_data_zdy)
            if 'qlyh_sdqx' in request.form:
                qlyh_sdqx = str(request.form['qlyh_sdqx'])
                Qilu_State.bianliang("qlyh_sdqx", qlyh_sdqx)
                qlyh_sdqx_response_data_zdy = request.form['qlyh_sdqx_custom_response']
                Qilu_State.bianliang("qlyh_sdqx_response_data_zdy", qlyh_sdqx_response_data_zdy)
            if 'qlyh_qdqx' in request.form:
                qlyh_qdqx = str(request.form['qlyh_qdqx'])
                Qilu_State.bianliang("qlyh_qdqx", qlyh_qdqx)
                qlyh_qdqx_response_data_zdy = request.form['qlyh_qdqx_custom_response']
                Qilu_State.bianliang("qlyh_qdqx_custom_response_data_zdy", qlyh_qdqx_response_data_zdy)
            if 'qlyh_tjqx' in request.form:
                qlyh_tjqx = str(request.form['qlyh_tjqx'])
                Qilu_State.bianliang("qlyh_tjqx", qlyh_tjqx)
                qlyh_tjqx_response_data_zdy = request.form['qlyh_tjqx_custom_response']
                Qilu_State.bianliang("qlyh_tjqx_custom_response_data_zdy", qlyh_tjqx_response_data_zdy)

        return render_template('qlyh.html',
                               qlyh_zkg=Qilu_State.qlyh_zkg,
                               qlyh_sdsq=Qilu_State.qlyh_sdsq,
                               qlyh_qdsq=Qilu_State.qlyh_qdsq,
                               qlyh_tjsq=Qilu_State.qlyh_tjsq,
                               qlyh_qdyzm=Qilu_State.qlyh_qdyzm,
                               qlyh_sdqx=Qilu_State.qlyh_sdqx,
                               qlyh_qdqx=Qilu_State.qlyh_qdqx,
                               qlyh_tjqx=Qilu_State.qlyh_tjqx
                               )
    except Exception as e:
        logger.error("获取开关状态-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def get_qilu_kaig(var_name):
    logger.debug("获取开关变量值-开始处理")
    try:
        response = getattr(Qilu_State, var_name)
        logger.debug("获取开关变量值-处理完成！传入KYE为：%s,VALUS为：%s",var_name,response)
        return response
    except Exception as e:
        logger.error("获取开关变量值-捕获异常！异常原因为：%s", e)
        return "程序出错了！"
