# -*- coding: utf-8 -*-
import time
import mysql.connector
import threading
from mock_bianliang.shouzhan import *
from flask import request, after_this_request
from services.mock_gg_remove_push import *
from mock_kg.rpa_ziyan import get_ziyan_kaig
import logging
import requests
from mock_bianliang.nsrmc_data import nsrmc_list
from config.logging_config import setup_logging

# 在程序最开始配置日志
setup_logging(
    log_level=logging.DEBUG,
    log_dir="logs",
    console_output=True,
    file_output=True
)

logger = logging.getLogger(__name__)

lsh = None
auth_code = None
pro_code = None
city_code = None
orderno = None
area = None
nsrsbh = None
appid = None
rpaChannel = None

test_secretKey = "MKeLr4QTxyAHc2E65+EzAQ=="
kaifa_secretKey = "LfElxwZRbM+yHu3df5tkFw=="
test_key = "04C7C7CB679EAF91A9E547DB4E6967E5EE551AA655DB5A988CB51C6012F80EDA0FC574E57017AB88DE8A101E4E515FAF9DCC943257D3BFC7C3C7A2D1F89FFA74AF"


# 连接MySQL
def connect_mysql():
    mysql_config = {
        'user': 'boshu',
        'password': 'zbx@2024$',
        'host': '10.58.11.250',
        'database': 'zbx_boshu',
        'port': 3306
    }
    cnx = mysql.connector.connect(**mysql_config)
    logger.debug("连接数据库成功！")
    return cnx

def query_mysql_temp_order(cnx, nsrsbh):
    try:
        global lsh
        cursor_temp_order = cnx.cursor()
        query_temp_order = f"SELECT lsh FROM zbx_boshu.xj_tas_temp_order WHERE nsrsbh = '{nsrsbh}' order by date_created desc LIMIT 1"
        cursor_temp_order.execute(query_temp_order)
        lsh = cursor_temp_order.fetchone()
        if lsh is None:
            pass
        else:
            count_temp_order = lsh[0]
            return count_temp_order
    finally:
        cursor_temp_order.close()

def query_mysql_temp_appid(cnx, nsrsbh, lsh):
    try:
        global appid
        cursor_temp_order = cnx.cursor()
        query_temp_order = f"SELECT app_id FROM zbx_boshu.xj_tas_temp_order WHERE nsrsbh = '{nsrsbh}' and lsh = '{lsh}' order by date_created desc LIMIT 1"
        cursor_temp_order.execute(query_temp_order)
        appid = cursor_temp_order.fetchone()
        if appid is None:
            return None
        else:
            count_temp_order = appid[0]
            return count_temp_order
    finally:
        cursor_temp_order.close()

def query_mysql_temp_order_auth_code(cnx, nsrsbh):
    try:
        global auth_code
        cursor_temp_order = cnx.cursor()
        query_temp_order = f"SELECT auth_code FROM zbx_boshu.xj_tas_temp_order WHERE nsrsbh = '{nsrsbh}' order by date_created desc LIMIT 1"
        cursor_temp_order.execute(query_temp_order)
        auth_code = cursor_temp_order.fetchone()
        if auth_code is None:
            return None
        else:
            count_temp_order = auth_code[0]
            return count_temp_order
    finally:
        cursor_temp_order.close()

def query_mysql_temp_order_pro_code(cnx, nsrsbh):
    try:
        global pro_code
        cursor_temp_order = cnx.cursor()
        query_temp_order = f"SELECT pro_code FROM zbx_boshu.xj_tas_temp_order WHERE nsrsbh = '{nsrsbh}' order by date_created desc LIMIT 1"
        cursor_temp_order.execute(query_temp_order)
        pro_code = cursor_temp_order.fetchone()
        if pro_code is None:
            return None
        else:
            count_temp_order = pro_code[0]
            return count_temp_order
    finally:
        cursor_temp_order.close()


def query_mysql_temp_order_city_code(cnx, nsrsbh, lsh):
    try:
        global city_code, area
        cursor_temp_order = cnx.cursor()
        query_temp_order = f"SELECT area_code FROM zbx_boshu.xj_tas_auth_record WHERE nsrsbh = '{nsrsbh}' and lsh = '{lsh}' order by create_time desc LIMIT 1"
        cursor_temp_order.execute(query_temp_order)
        city_code = cursor_temp_order.fetchone()  # 返回一个元组，例如 ('331000',)

        if city_code is None:
            return None

        # 从元组中提取实际值
        count_temp_order = city_code[0]
        area = count_temp_order

        return area

    finally:
        cursor_temp_order.close()

def query_mysql_temp_order_rpaChannel(cnx, nsrsbh, lsh):
    try:
        global rpaChannel
        cursor_temp_order = cnx.cursor()
        query_temp_order = f"SELECT rpa_channel FROM zbx_boshu.xj_tas_auth_record WHERE nsrsbh = '{nsrsbh}' and lsh = '{lsh}' order by create_time desc LIMIT 1"
        cursor_temp_order.execute(query_temp_order)
        rpaChannel = cursor_temp_order.fetchone()  # 返回一个元组，例如 ('331000',)

        if rpaChannel is None:
            return None
        else:
            count_temp_order = rpaChannel[0]
            return count_temp_order

    finally:
        cursor_temp_order.close()

def query_mysql_xj_tas_zy_orderno(cnx, nsrsbh, lsh):
    try:
        global orderno
        cursor_temp_order = cnx.cursor()
        query_temp_order = f"select order_no from zbx_boshu.xj_tas_zy_order where nsrsbh = '{nsrsbh}' and lsh = '{lsh}' order by create_time desc LIMIT 1"
        cursor_temp_order.execute(query_temp_order)
        orderno = cursor_temp_order.fetchone()
        if orderno is None:
            return None
        else:
            count_temp_order = orderno[0]
            return count_temp_order
    finally:
        cursor_temp_order.close()

def insert_mysql_xj_tas_record(cnx, nsrsbh, lsh, auth_code, pro_code, city_code):
    try:
        cursor_xj_tas_record = cnx.cursor()
        insert_xj_tas_record = """
        INSERT INTO zbx_boshu.xj_tas_record(nsrsbh, lsh, auth_code, pro_code, city_code, nsrmc, frmc, frzjhm, frdhhm, cert_state, cert_code, coll_source)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) """
        
        values = (
            nsrsbh, lsh, auth_code, pro_code, city_code,
            '测试企业名称', '法人名称', '445281********5117',
            '131****0424', '1', '00000000','RPA'
        )
        cursor_xj_tas_record.execute(insert_xj_tas_record, values)
        cnx.commit()
        return True
    finally:
        cursor_xj_tas_record.close()

def insert_mysql_xj_tas_record_fail(cnx, nsrsbh, lsh, auth_code, pro_code, city_code):
    try:
        cursor_xj_tas_record = cnx.cursor()
        insert_xj_tas_record = """
        INSERT INTO zbx_boshu.xj_tas_record(nsrsbh, lsh, auth_code, pro_code, city_code, nsrmc, frmc, frzjhm, frdhhm, cert_state, cert_code, coll_source)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s) """
        
        values = (
            nsrsbh, lsh, auth_code, pro_code, city_code,
            '测试企业名称', '法人名称', '445281********5117',
            '131****0424', '0', '99999999','RPA'
        )
        cursor_xj_tas_record.execute(insert_xj_tas_record, values)
        cnx.commit()
        return True
    finally:
        cursor_xj_tas_record.close()




def perform_database_operations(nsrsbh):
    global lsh,orderno,appid,city_code,rpaChannel  # 声明使用全局变量 lsh
    connection = connect_mysql()
    if connection is not None:
        # 查询 lsh
        lsh = query_mysql_temp_order(connection, nsrsbh)
        if lsh is not None:
            # 查询 auth_code, pro_code, city_code
            auth_code = query_mysql_temp_order_auth_code(connection, nsrsbh)
            pro_code = query_mysql_temp_order_pro_code(connection, nsrsbh)
            city_code = query_mysql_temp_order_city_code(connection, nsrsbh, lsh)
            orderno = query_mysql_xj_tas_zy_orderno(connection, nsrsbh, lsh)
            appid = query_mysql_temp_appid(connection, nsrsbh, lsh)
            rpaChannel = query_mysql_temp_order_rpaChannel(connection, nsrsbh, lsh)
        connection.close()

def rpa_ziyan_query(nsrsbh):
    logger.info("RPA-ZY轮询结果-开始处理")
    try:
        global lsh  # 声明使用全局变量 lsh
        request_data = request.get_data()
        logger.debug("RPA-ZY轮询结果-接收入参：%s", request_data)
        request_data_str = request_data.decode('utf-8')
        data = {"data": request_data_str, "secretKey": test_secretKey, "type": "jiemi"}
        response = requests.post("http://119.29.173.141:8086/util/zbx/jjm", json=data)
        response_json = response.json()
        response_data_pass = '{"mock_data": {"authState": "2"},"resultCode": "00000","resultMsg": "成功","success": true}'
        response_data_fail = '{"mock_data": {"authState": "3"},"resultCode": "00000","resultMsg": "成功","success": true}'
        zy_zkg = get_ziyan_kaig("zy_zkg")
        zy_querykg = get_ziyan_kaig("zy_querykg")
        zy_querykg_response_data_zdy = get_ziyan_kaig("zy_querykg_response_data_zdy")
        if zy_zkg == "True" and zy_querykg == "True":
            response = response_data_pass
            # 初始化 lsh 为 None，避免未定义错误
            lsh = None
            @after_this_request
            def after_response(response):
                # 在这里启动线程
                thread = threading.Thread(target=perform_operations, args=(nsrsbh,))
                thread.start()
                return response
            logger.info("RPA-SZ轮询结果-处理完成！响应内容如下：%s", response)
            return response
        elif zy_zkg == "True" and zy_querykg == "False":
            logger.debug("当前开关状态为: %s", zy_querykg)
            connection = connect_mysql()
            if connection is not None:
                # 执行查询
                lsh = query_mysql_temp_order(connection, nsrsbh)
                if lsh is not None:
                    logger.debug("RPA-ZY轮询结果-处理正常！temp_order表查询到流水号：%s", lsh)
                else:
                    logger.warning("RPA-ZY轮询结果-处理异常！temp_order表未查到流水号")
            else:
                logger.warning("RPA-ZY轮询结果-处理异常！连接数据库异常")
            result = insert_mysql_xj_tas_record_fail(connection, nsrsbh, lsh)
            if result:
                logger.debug("RPA-ZY轮询结果-处理正常！xj_tas_record表插入成功", result)
            else:
                logger.warning("RPA-ZY轮询结果-处理异常！xj_tas_record表插入失败")
            # 关闭数据库连接
            connection.close()
            response = response_data_fail
            logger.info("RPA-ZY轮询结果-处理完成！响应内容如下：%s", response)
            return response
        elif zy_zkg == "False" and zy_querykg == "False":
            logger.debug("当前开关状态为: %s", zy_zkg)
            connection = connect_mysql()
            if connection is not None:
                # 执行查询
                lsh = query_mysql_temp_order(connection, nsrsbh)
                if lsh is not None:
                    logger.debug("RPA-ZY轮询结果-处理正常！temp_order表查询到流水号：%s", lsh)
                else:
                    logger.warning("RPA-ZY轮询结果-处理异常！temp_order表未查到流水号")
            else:
                logger.warning("RPA-ZY轮询结果-处理异常！连接数据库异常")
            result = insert_mysql_xj_tas_record_fail(connection, nsrsbh, lsh)
            if result:
                logger.debug("RPA-ZY轮询结果-处理正常！xj_tas_record表插入成功", result)
            else:
                logger.warning("RPA-ZY轮询结果-处理异常！xj_tas_record表插入失败")
            # 关闭数据库连接
            connection.close()
            response = response_data_fail
            logger.info("RPA-ZY轮询结果-处理完成！响应内容如下：%s", response)
            return response
        elif zy_zkg == "False" and zy_querykg == "True":
            logger.debug("当前开关状态为: %s", zy_zkg)
            connection = connect_mysql()
            if connection is not None:
                # 执行查询
                lsh = query_mysql_temp_order(connection, nsrsbh)
                if lsh is not None:
                    logger.debug("RPA-ZY轮询结果-处理正常！temp_order表查询到流水号：%s", lsh)
                else:
                    logger.warning("RPA-ZY轮询结果-处理异常！temp_order表未查到流水号")
            else:
                logger.warning("RPA-ZY轮询结果-处理异常！连接数据库异常")
            result = insert_mysql_xj_tas_record_fail(connection, nsrsbh, lsh)
            if result:
                logger.debug("RPA-ZY轮询结果-处理正常！xj_tas_record表插入成功", result)
            else:
                logger.warning("RPA-ZY轮询结果-处理异常！xj_tas_record表插入失败")
            # 关闭数据库连接
            connection.close()
            response = response_data_fail
            logger.info("RPA-ZY轮询结果-处理完成！响应内容如下：%s", response)
            return response
        elif zy_zkg == "True" and zy_querykg == "other":
            logger.debug("当前开关状态为: %s", zy_querykg)
            response = zy_querykg_response_data_zdy
            logger.info("RPA-ZY轮询结果-处理完成！响应内容如下：%s", response)
            return response
        else:
            logger.debug("当前开关状态为: 其他场景")
            response = response_data_fail
            logger.info("RPA-ZY轮询结果-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("RPA-ZY轮询结果-捕获异常！异常原因为：%s", e)
        return "程序出错了！"



def perform_operations(nsrsbh):
    logger.debug("RPA-ZY执行数据库操作和Kafka消息发送-开始处理")
    """
    执行数据库操作和 Kafka 消息发送
    :param nsrsbh: 纳税人识别号
    """
    time.sleep(3)

    # 执行数据库操作
    perform_database_operations(nsrsbh)

    # 确保 lsh 已被赋值
    if lsh is not None:
        # 执行 Kafka 消息发送
        logger.debug("RPA-ZY执行数据库操作和Kafka消息发送-获取到的NSRSBH：%s", nsrsbh)
        # get_nsrmc = nsrmc(getnsrsbh)
        if nsrsbh == '91321191069505269X':
            logger.debug("RPA-ZY执行数据库操作和Kafka消息发送-命中专属报文")
            process_and_send('/home/tdops/python/super_test/qianshou/text/rpa_fp_91321191069505269X.json', nsrsbh, lsh,orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='镇江泰舸电池隔膜科技有限公司')
            process_and_send('/home/tdops/python/super_test/qianshou/text/rpa_tax_91321191069505269X.json', nsrsbh, lsh,orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='镇江泰舸电池隔膜科技有限公司')
        elif nsrsbh == '91370100306851537Q':
            logger.debug("RPA-ZY执行数据库操作和Kafka消息发送-命中专属报文")
            process_and_send('/home/tdops/python/super_test/qianshou/text/rpa_fp_91370100306851537Q.json', nsrsbh, lsh,orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='山东泽众电子科技有限公司')
            process_and_send('/home/tdops/python/super_test/qianshou/text/rpa_tax_91370100306851537Q.json', nsrsbh, lsh,orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='山东泽众电子科技有限公司')
        elif nsrsbh == '91370214753758983U':
            logger.debug("RPA-ZY执行数据库操作和Kafka消息发送-命中专属报文")
            process_and_send('/home/tdops/python/super_test/qianshou/text/rpa_fp_91370214753758983U.json', nsrsbh, lsh,orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='青岛汇川机械有限公司')
            process_and_send('/home/tdops/python/super_test/qianshou/text/rpa_tax_91370214753758983U.json', nsrsbh, lsh,orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='青岛汇川机械有限公司')
        elif nsrsbh == '91120116MA06GLLM04':
            logger.debug("RPA-ZY执行数据库操作和Kafka消息发送-命中专属报文")
            process_and_send('/home/tdops/python/super_test/qianshou/text/rpa_fp_91120116MA06GLLM04.json', nsrsbh, lsh,orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='天津星铭源新材料科技有限公司')
            process_and_send('/home/tdops/python/super_test/qianshou/text/rpa_tax_91120116MA06GLLM04.json', nsrsbh, lsh,orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='天津星铭源新材料科技有限公司')
        elif nsrsbh == '91120116MA7F84AM1F':
            logger.debug("RPA-ZY执行数据库操作和Kafka消息发送-命中专属报文")
            process_and_send('/home/tdops/python/super_test/qianshou/text/rpa_fp_91120116MA7F84AM1F.json', nsrsbh, lsh,orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='中大（天津）建设集团有限公司')
            process_and_send('/home/tdops/python/super_test/qianshou/text/rpa_tax_91120116MA7F84AM1F.json', nsrsbh, lsh,orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='中大（天津）建设集团有限公司')
        elif nsrsbh == '91320118MA1WCA1748':
            logger.debug("RPA-ZY执行数据库操作和Kafka消息发送-命中专属报文")
            process_and_send('/home/tdops/python/super_test/qianshou/text/rpa_fp_91320118MA1WCA1748.json', nsrsbh, lsh,orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='南京驰派网络科技有限公司')
            process_and_send('/home/tdops/python/super_test/qianshou/text/rpa_tax_91320118MA1WCA1748.json', nsrsbh, lsh,orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='南京驰派网络科技有限公司')
        else:
            get_nsrmc = '测试企业有限公司'
            logger.debug("RPA-ZY执行数据库操作和Kafka消息发送-命中普通报文,使用默认的企业名称")
            process_and_send('/home/tdops/python/super_test/qianshou/text/rpa_fp_new.json', nsrsbh, lsh, orderno,city_code, 'fp', appid, rpaChannel, get_nsrmc)
            process_and_send('/home/tdops/python/super_test/qianshou/text/rpa_tax_new.json', nsrsbh, lsh, orderno,city_code, 'tax', appid, rpaChannel, get_nsrmc)
    else:
        logger.warning("RPA-ZY执行数据库操作和Kafka消息发送-处理异常！lsh未被正确赋值，无法发送Kafka消息")