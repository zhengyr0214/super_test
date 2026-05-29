# -*- coding: utf-8 -*-
import time
import mysql.connector
import threading
from mock_bianliang.shouzhan import *
from flask import request, after_this_request
from services.mock_gg_remove_push import *
from mock_kg.rpa_shouzhan import get_shouzhan_kaig
import logging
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
            logger.debug("xj_tas_temp_order表中lsh为空！%s",cursor_temp_order)
            pass
        else:
            count_temp_order = lsh[0]
            logger.debug("获取到lsh：%s", count_temp_order)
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
            logger.debug("xj_tas_temp_order表中appid为空！%s", cursor_temp_order)
            return None
        else:
            count_temp_order = appid[0]
            logger.debug("获取到appid：%s", count_temp_order)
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
            logger.debug("xj_tas_temp_order表中auth_code为空！%s", cursor_temp_order)
            return None
        else:
            count_temp_order = auth_code[0]
            logger.debug("获取到auth_code：%s", count_temp_order)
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
            logger.debug("xj_tas_temp_order表中pro_code为空！%s", cursor_temp_order)
            return None
        else:
            count_temp_order = pro_code[0]
            logger.debug("获取到pro_code：%s", count_temp_order)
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
            logger.debug("xj_tas_auth_record表中city_code为空！%s", cursor_temp_order)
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
            logger.debug("xj_tas_temp_order表中rpaChannel为空！%s", cursor_temp_order)
            return None
        else:
            count_temp_order = rpaChannel[0]
            logger.debug("获取到rpaChannel：%s", count_temp_order)
            return count_temp_order

    finally:
        cursor_temp_order.close()

def query_mysql_xj_tas_sz_orderno(cnx, nsrsbh, lsh):
    try:
        global orderno
        cursor_temp_order = cnx.cursor()
        query_temp_order = f"select order_no from zbx_boshu.xj_tas_sz_order where nsrsbh = '{nsrsbh}' and lsh = '{lsh}' order by create_time desc LIMIT 1"
        cursor_temp_order.execute(query_temp_order)
        orderno = cursor_temp_order.fetchone()
        if orderno is None:
            logger.debug("xj_tas_sz_order表中orderno为空！%s", cursor_temp_order)
            return None
        else:
            count_temp_order = orderno[0]
            logger.debug("获取到orderno：%s", count_temp_order)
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
        logger.debug("插入成功结果至xj_tas_record表！")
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
        logger.debug("插入失败结果至xj_tas_record表！")
        return True
    finally:
        cursor_xj_tas_record.close()




def perform_database_operations(nsrsbh):
    """
    执行数据库操作
    :param nsrsbh: 纳税人识别号
    """
    global lsh,orderno,appid,city_code,rpaChannel  # 声明使用全局变量 lsh
    connection = connect_mysql()
    if connection is not None:
        # 查询 lsh
        lsh = query_mysql_temp_order(connection, nsrsbh)
        if lsh is not None:
            logger.debug("查询lsh：%s",lsh)
            # 查询 auth_code, pro_code, city_code
            auth_code = query_mysql_temp_order_auth_code(connection, nsrsbh)
            pro_code = query_mysql_temp_order_pro_code(connection, nsrsbh)
            city_code = query_mysql_temp_order_city_code(connection, nsrsbh, lsh)
            orderno = query_mysql_xj_tas_sz_orderno(connection, nsrsbh, lsh)
            appid = query_mysql_temp_appid(connection, nsrsbh, lsh)
            rpaChannel = query_mysql_temp_order_rpaChannel(connection, nsrsbh, lsh)
        else:
            logger.debug("未查到流水号，结束流程！")
        connection.close()

def rpa_shouzhan_query(nsrsbh):
    logger.info("RPA-SZ轮询结果-开始处理")
    try:
        global lsh  # 声明使用全局变量 lsh
        request_data = request.get_json()
        logger.debug("RPA-SZ轮询结果-接收入参：%s", request_data)
        response_data_pass = '{"data": {"authState": "2"},"resultCode": "00000","resultMsg": "成功","success": true}'
        response_data_fail = '{"data": {"authState": "3"},"resultCode": "00000","resultMsg": "成功","success": true}'
        sz_zkg = get_shouzhan_kaig("sz_zkg")
        sz_querykg = get_shouzhan_kaig("sz_querykg")
        sz_querykg_response_data_zdy = get_shouzhan_kaig("sz_querykg_response_data_zdy")
        if sz_zkg == "True" and sz_querykg == "True":
            logger.debug("当前开关状态为: %s", sz_zkg)
            response = response_data_pass
            # 初始化 lsh 为 None，避免未定义错误
            lsh = None
            logger.debug("开始处理KAFKA！")
            @after_this_request
            def after_response(response):
                # 在这里启动线程
                thread = threading.Thread(target=perform_operations, args=(nsrsbh,))
                thread.start()
                logger.debug("完成线程启动！")
                return response
            logger.info("RPA-SZ轮询结果-处理完成！响应内容如下：%s", response)
            return response
        elif sz_zkg == "True" and sz_querykg == "False":
            connection = connect_mysql()
            if connection is not None:
                # 执行查询
                lsh = query_mysql_temp_order(connection, nsrsbh)
                if lsh is not None:
                    logger.debug("RPA-SZ轮询结果-处理正常！temp_order表查询到流水号：%s", lsh)

                else:
                    logger.warning("RPA-SZ轮询结果-处理异常！temp_order表未查到流水号")
            else:
                logger.warning("RPA-SZ轮询结果-处理异常！连接数据库异常")

            result = insert_mysql_xj_tas_record_fail(connection, nsrsbh, lsh)
            if result:
                logger.debug("RPA-SZ轮询结果-处理正常！xj_tas_record表插入成功", result)
            else:
                logger.warning("RPA-SZ轮询结果-处理异常！xj_tas_record表插入失败")

            # 关闭数据库连接
            connection.close()
            response = response_data_fail
            logger.info("RPA-SZ轮询结果-处理完成！响应内容如下：%s", response)
            return response
        elif sz_zkg == "False" and sz_querykg == "False":
            connection = connect_mysql()
            if connection is not None:
                # 执行查询
                lsh = query_mysql_temp_order(connection, nsrsbh)
                if lsh is not None:
                    logger.debug("RPA-SZ轮询结果-处理正常！temp_order表查询到流水号：%s", lsh)
                else:
                    logger.warning("RPA-SZ轮询结果-处理异常！temp_order表未查到流水号")
            else:
                logger.warning("RPA-SZ轮询结果-处理异常！连接数据库异常")
            result = insert_mysql_xj_tas_record_fail(connection, nsrsbh, lsh)
            if result:
                logger.debug("RPA-SZ轮询结果-处理正常！xj_tas_record表插入成功", result)
            else:
                logger.warning("RPA-SZ轮询结果-处理异常！xj_tas_record表插入失败")
            # 关闭数据库连接
            connection.close()
            response = response_data_fail
            logger.info("RPA-SZ轮询结果-处理完成！响应内容如下：%s", response)
            return response
        elif sz_zkg == "False" and sz_querykg == "True":
            logger.debug("当前开关状态为: %s", sz_zkg)
            connection = connect_mysql()
            if connection is not None:
                # 执行查询
                lsh = query_mysql_temp_order(connection, nsrsbh)
                if lsh is not None:
                    logger.debug("RPA-SZ轮询结果-处理正常！temp_order表查询到流水号：%s", lsh)
                else:
                    logger.warning("RPA-SZ轮询结果-处理异常！temp_order表未查到流水号")
            else:
                logger.warning("RPA-SZ轮询结果-处理异常！连接数据库异常")
            result = insert_mysql_xj_tas_record_fail(connection, nsrsbh, lsh)
            if result:
                logger.debug("RPA-SZ轮询结果-处理正常！xj_tas_record表插入成功", result)
            else:
                logger.warning("RPA-SZ轮询结果-处理异常！xj_tas_record表插入失败")
            # 关闭数据库连接
            connection.close()
            response = response_data_fail
            logger.info("RPA-SZ轮询结果-处理完成！响应内容如下：%s", response)
            return response
        elif sz_zkg == "True" and sz_querykg == "other":
            response = sz_querykg_response_data_zdy
            logger.info("RPA-SZ轮询结果-处理完成！响应内容如下：%s", response)
            return response
        else:
            response = response_data_fail
            logger.info("RPA-SZ轮询结果-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("RPA-SZ轮询结果-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def perform_operations(nsrsbh):
    """
    执行数据库操作和 Kafka 消息发送
    :param nsrsbh: 纳税人识别号
    """
    logger.info("RPA-SZ发送KAFKA-开始处理")
    time.sleep(3)

    # 执行数据库操作
    perform_database_operations(nsrsbh)

    # 确保 lsh 已被赋值
    if lsh is not None:
        # 执行 Kafka 消息发送
        logger.debug("获取到的NSRSBH：%s", nsrsbh)
        # get_nsrmc = nsrmc(getnsrsbh)
        if nsrsbh == '91321191069505269X':
            logger.debug("命中专属报文")
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_fp_91321191069505269X.json', nsrsbh, lsh,orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='镇江泰舸电池隔膜科技有限公司')
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_tax_91321191069505269X.json', nsrsbh, lsh,orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='镇江泰舸电池隔膜科技有限公司')
            logger.info("RPA-SZ发送KAFKA-处理完成！")
        elif nsrsbh == '91370100306851537Q':
            logger.debug("命中专属报文")
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_fp_91370100306851537Q.json', nsrsbh, lsh,orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='山东泽众电子科技有限公司')
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_tax_91370100306851537Q.json', nsrsbh, lsh,orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='山东泽众电子科技有限公司')
            logger.info("RPA-SZ发送KAFKA-处理完成！")
        elif nsrsbh == '91370214753758983U':
            logger.debug("命中专属报文")
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_fp_91370214753758983U.json', nsrsbh, lsh,orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='青岛汇川机械有限公司')
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_tax_91370214753758983U.json', nsrsbh, lsh,orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='青岛汇川机械有限公司')
            logger.info("RPA-SZ发送KAFKA-处理完成！")
        elif nsrsbh == '91120116MA06GLLM04':
            logger.debug("命中专属报文")
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_fp_91120116MA06GLLM04.json', nsrsbh, lsh,orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='天津星铭源新材料科技有限公司')
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_tax_91120116MA06GLLM04.json', nsrsbh, lsh,orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='天津星铭源新材料科技有限公司')
            logger.info("RPA-SZ发送KAFKA-处理完成！")
        elif nsrsbh == '91120116MA7F84AM1F':
            logger.debug("命中专属报文")
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_fp_91120116MA7F84AM1F.json', nsrsbh, lsh,orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='中大（天津）建设集团有限公司')
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_tax_91120116MA7F84AM1F.json', nsrsbh, lsh,orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='中大（天津）建设集团有限公司')
            logger.info("RPA-SZ发送KAFKA-处理完成！")
        elif nsrsbh == '91320118MA1WCA1748':
            logger.debug("命中专属报文")
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_fp_91320118MA1WCA1748.json', nsrsbh, lsh,orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='南京驰派网络科技有限公司')
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_tax_91320118MA1WCA1748.json', nsrsbh, lsh,orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='南京驰派网络科技有限公司')
            print(process_and_send)
            logger.info("RPA-SZ发送KAFKA-处理完成！")
        elif nsrsbh == '91320404MA1Q1G9D51':
            logger.debug("命中专属报文")
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_fp_91320404MA1Q1G9D51.json', nsrsbh, lsh,orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='常州程功冷冻食品有限公司')
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_tax_91320404MA1Q1G9D51.json', nsrsbh, lsh,orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='常州程功冷冻食品有限公司')
            print(process_and_send)
            logger.info("RPA-SZ发送KAFKA-处理完成！")
        elif nsrsbh == '91320404MA1MD16J61':
            logger.debug("命中专属报文")
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_fp_91320404MA1MD16J61.json', nsrsbh,lsh, orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='常州市欧翔化工有限公司')
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_tax_91320404MA1MD16J61.json', nsrsbh,lsh, orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='常州市欧翔化工有限公司')
            print(process_and_send)
            logger.info("RPA-SZ发送KAFKA-处理完成！")
        elif nsrsbh == '91320411MA7GYTG789':
            logger.debug("命中专属报文")
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_fp_91320411MA7GYTG789.json', nsrsbh,lsh, orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='西瓷电子新材料（常州）有限公司')
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_tax_91320411MA7GYTG789.json', nsrsbh,lsh, orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='西瓷电子新材料（常州）有限公司')
            print(process_and_send)
            logger.info("RPA-SZ发送KAFKA-处理完成！")
        elif nsrsbh == '91320411MA22K5G4X7':
            logger.debug("命中专属报文")
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_fp_91320411MA22K5G4X7.json', nsrsbh,lsh, orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='振联国际商贸（常州）有限公司')
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_tax_91320411MA22K5G4X7.json', nsrsbh,lsh, orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='振联国际商贸（常州）有限公司')
            print(process_and_send)
            logger.info("RPA-SZ发送KAFKA-处理完成！")
        elif nsrsbh == '91320412MA1NAQKL4T':
            logger.debug("命中专属报文")
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_fp_91320412MA1NAQKL4T.json', nsrsbh,lsh, orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='常州安迪维换热器有限公司')
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_tax_91320412MA1NAQKL4T.json', nsrsbh,lsh, orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='常州安迪维换热器有限公司')
            print(process_and_send)
            logger.info("RPA-SZ发送KAFKA-处理完成！")
        elif nsrsbh == '91320412MA1WBLWGXH':
            logger.debug("命中专属报文")
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_fp_91320412MA1WBLWGXH.json', nsrsbh,lsh, orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='常州德梵新材料有限公司')
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_tax_91320412MA1WBLWGXH.json', nsrsbh,lsh, orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='常州德梵新材料有限公司')
            print(process_and_send)
            logger.info("RPA-SZ发送KAFKA-处理完成！")
        elif nsrsbh == '91320413MA1NEYPP27':
            logger.debug("命中专属报文")
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_fp_91320413MA1NEYPP27.json', nsrsbh,lsh, orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='江苏科莎卫浴科技有限公司')
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_tax_91320413MA1NEYPP27.json', nsrsbh,lsh, orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='江苏科莎卫浴科技有限公司')
            print(process_and_send)
            logger.info("RPA-SZ发送KAFKA-处理完成！")
        elif nsrsbh == '91320412067644521M':
            logger.debug("命中专属报文")
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_fp_91320412067644521M.json', nsrsbh,lsh, orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='常州灵特阻燃材料有限公司')
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_tax_91320412067644521M.json', nsrsbh,lsh, orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='常州灵特阻燃材料有限公司')
            print(process_and_send)
            logger.info("RPA-SZ发送KAFKA-处理完成！")
        elif nsrsbh == '91320412729000339C':
            logger.debug("命中专属报文")
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_fp_91320412729000339C.json', nsrsbh,lsh, orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='常州市华一架空地板股份有限公司')
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_tax_91320412729000339C.json', nsrsbh,lsh, orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='常州市华一架空地板股份有限公司')
            print(process_and_send)
            logger.info("RPA-SZ发送KAFKA-处理完成！")
        elif nsrsbh == '91320500664911448W':
            logger.debug("命中专属报文")
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_fp_91320500664911448W.json', nsrsbh,lsh, orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='苏州玖隆再生科技集团股份有限公司')
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_tax_91320500664911448W.json', nsrsbh,lsh, orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='苏州玖隆再生科技集团股份有限公司')
            print(process_and_send)
            logger.info("RPA-SZ发送KAFKA-处理完成！")
        elif nsrsbh == '91321181331043726B':
            logger.debug("命中专属报文")
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_fp_91321181331043726B.json', nsrsbh,lsh, orderno, city_code, 'fp', appid, rpaChannel, get_nsrmc='丹阳市彤宇服饰有限公司')
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_tax_91321181331043726B.json', nsrsbh,lsh, orderno, city_code, 'tax', appid, rpaChannel, get_nsrmc='丹阳市彤宇服饰有限公司')
            print(process_and_send)
            logger.info("RPA-SZ发送KAFKA-处理完成！")
        else:
            get_nsrmc = '测试企业有限公司'
            logger.debug("命中普通报文,使用默认的企业名称")
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_fp_new.json', nsrsbh, lsh, orderno,city_code, 'fp', appid, rpaChannel, get_nsrmc)
            process_and_send('/home/tdops/python/super_test_new/src/mock_text/rpa_tax_new.json', nsrsbh, lsh, orderno,city_code, 'tax', appid, rpaChannel, get_nsrmc)
            logger.info("RPA-SZ发送KAFKA-处理完成！")
    else:
        logger.debug("lsh未被正确赋值，无法发送Kafka消息")