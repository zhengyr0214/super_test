# 导入JSON处理模块
# 导入线程模块
import threading
# 导入HTTP请求模块
# 导入Kafka生产者模块
from kafka import KafkaProducer
# 导入时间模块
import time
# 导入数值计算模块
# 导入日志模块
import logging
# 导入Flask web框架
from flask import request
# 导入操作系统接口模块
# 导入应用配置
from config.config import Config  # 应用配置
from config.runtime_paths import SENDKAFKA_UPLOAD_DIR, KAFKA_SEND_RESULT_FILE
# 导入统一响应格式
from utils.response import success_response, error_response  # 统一响应格式
# 导入日期时间模块
from datetime import datetime
# 导入操作系统接口模块
import os
# 导入JSON处理模块
import json
# 导入AWS S3模块
import boto3
from config.logging_config import setup_logging
# 导入MySQL连接模块
import mysql.connector
# 在程序最开始配置日志
setup_logging(
    log_level=logging.DEBUG,
    log_dir="logs",
    console_output=True,
    file_output=True
)

logger = logging.getLogger(__name__)

# Kafka连接配置
KAFKA_BROKER = Config.KAFKA_BROKER
# Kafka主题
TOPIC = Config.KAFKA_TOPIC
# 全局主题变量
topic = ""

# S3配置
S3_URL = Config.S3_URL
AWS_ACCESS_KEY_ID = Config.S3_ACCESS_KEY_ID
AWS_SECRET_ACCESS_KEY = Config.S3_SECRET_ACCESS_KEY
BUCKET_NAME = Config.S3_BUCKET_NAME

# 上传文件路径格式
UPLOAD_DATE_FORMAT = "%Y%m%d"
UPLOAD_PATH_TEMPLATE = "xyun/preloan_data/{date}/{nsrsbh}/{lsh}/{filename}"

# 上传文件夹
UPLOAD_FOLDER = os.fspath(SENDKAFKA_UPLOAD_DIR)

# Kafka 发送结果文件
file_path = os.fspath(KAFKA_SEND_RESULT_FILE)


# 存储每个请求的发送耗时（毫秒）
durations = []
# 存储异常数量
error_count = 0
# 线程锁，用于安全地更新共享变量
lock = threading.Lock()


# 打开消息函数
def open_msg():
    # 声明使用全局变量topic
    logger.info("KAFKA消息组装-开始处理")
    try:
        global topic
        # 获取请求的JSON数据
        abc = request.get_json()
        # 从JSON数据中提取区域参数
        area = abc['parameters']['area']
        # 从JSON数据中提取清理类型参数
        cleanType = abc['parameters']['cleanType']
        # 从JSON数据中提取流水号参数
        lsh = abc['parameters']['lsh']
        # 从JSON数据中提取纳税人识别号参数
        nsrsbh = abc['parameters']['nsrsbh']
        # 从JSON数据中提取RPA通道参数
        rpaChannel = abc['parameters']['rpaChannel']
        # 从JSON数据中提取应用ID参数
        appId = abc['parameters']['appId']
        # 从JSON数据中提取主题参数
        topic = abc['parameters']['topic']
        # 构造消息体
        response = {
            "body": {
                "area": area,
                "cleanType": cleanType,
                "collectType": "0",
                "lsh": lsh,
                "modeType": "02",
                "nsrsbh": nsrsbh,
                "rpaChannel": rpaChannel,
                "appId": appId
            },
            "head": {
                "queueName": "zbx.tdm.mock_data.clean",
                "source": topic
            }
        }
        # 返回构造的消息
        logger.info("KAFKA消息组装-处理完成！响应报文如下：%s",response)
        return response
    except Exception as e:
        logger.error("获取开关状态-捕获异常！异常原因为：%s", e)
        return "程序出错了！"

# 发送消息到Kafka函数
def new_send_to_kafka(msg, producer, topic):
    """
    发送Kafka消息
    :param msg: 消息内容
    :param producer: Kafka生产者
    :param topic: Kafka主题
    """
    logger.info("发送KAKFA消息-开始处理")
    try:
        # 记录开始时间
        start_time = time.time()
        # 发送消息到Kafka
        producer.send(topic, value=json.dumps(msg).encode('utf-8'))
        # 刷新生产者确保消息发送
        producer.flush()
        # 记录结束时间
        end_time = time.time()
        # 计算耗时并转换为毫秒
        duration = (end_time - start_time) * 1000  # 转换为毫秒
        # 使用锁确保线程安全
        with lock:  # 使用锁确保线程安全
            # 将耗时添加到列表
            durations.append(duration)
        logger.info("发送KAKFA消息-处理完成！")
        # 记录调试日志
    except Exception as e:
        logger.error("发送KAKFA消息-捕获异常！异常原因为：%s", e)
        return "程序出错了！"

# 主函数
def run_kafka_main():
    logger.info("KAKFA消息主程序-开始处理")
    # 创建Kafka生产者
    producer = KafkaProducer(bootstrap_servers=KAFKA_BROKER)
    # 获取消息
    msg = open_msg()
    # 从消息头中获取主题
    topic = msg['head']['source']  # 确保topic变量被正确赋值
    # 创建线程发送消息
    thread = threading.Thread(target=new_send_to_kafka, args=(msg, producer, topic))
    # 启动线程
    thread.start()
    # 等待线程完成
    thread.join()  # 等待线程完成
    # 关闭生产者
    producer.close()
    # 获取当前时间
    end_time = datetime.now()
    # 格式化为指定格式：yyyy-mm-dd hh24:mi:ss
    formatted_time = end_time.strftime('%Y-%m-%d %H:%M:%S')
    # 构造执行结果
    test_result = {
        "title": "发送kafka消息",
        "duanyan": f"发送成功！消息报文：{msg}",
        "success": "true",
        "oktime": "",
        "datetime": formatted_time,
        "message": "通过"
    }

    # 将执行结果写入JSON文件
    # 如果文件不存在或内容损坏，先初始化空数组
    # 检查文件是否存在
    if not os.path.isfile(file_path):
        # 打印文件不存在信息
        logging.warning("KAKFA消息主程序-处理异常：文件不存在")
        # 创建文件并初始化空数组
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump([], f, ensure_ascii=False)

    # 读出来 -> list
    # 打开文件读取数据
    with open(file_path, 'r', encoding='utf-8') as f:
        # 打印文件存在信息
        try:
            # 加载JSON数据
            data = json.load(f)
            # 确保数据是列表类型
            if not isinstance(data, list):
                data = []
        # 处理JSON解析错误
        except json.JSONDecodeError:
            data = []

    # 追加当前结果
    data.append(test_result)

    # 整体写回（覆盖写，确保始终是一个合法数组）
    # 将数据写回文件
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    response = {"success": "true", "message": "通过"}
    logging.info("KAKFA消息主程序-处理完成！响应内容如下：%s",response)
    # 返回成功结果
    return response







# 获取日志函数
def get_kafka_logs():
    """获取日志内容的API端点"""
    # 记录信息日志
    logger.info("获取KAFKA日志-开始处理")
    # 日志文件路径
    try:
        # 打开日志文件
        with open(file_path, 'r', encoding='utf-8') as f:
            # 加载JSON日志数据
            logs = json.load(f)        # 直接解析成 Python list
            response = success_response(data=logs, message="日志获取成功")
            logger.info("获取KAFKA日志-处理完成！")
        # 返回成功响应
        return response
    # 处理其他异常
    except Exception as e:
        # 记录错误日志
        logger.error("获取KAFKA日志-捕获异常！异常原因为：%s",e)
        # 返回错误响应
        return "程序出错了！"



# 连接MySQL函数
def connect_mysql():
    # MySQL连接配置
    mysql_config = {
        'user': 'boshu',
        'password': 'zbx@2024$',
        'host': '10.58.11.250',
        'database': 'zbx_boshu',
        'port': 3306
    }
    # 建立数据库连接
    cnx = mysql.connector.connect(**mysql_config)
    # 记录调试日志
    logger.debug("连接数据库成功！")
    # 返回连接对象
    return cnx


# 插入xc_origin_rpa表函数
def inst_xc_origin_rpa(cnx):
    logger.info("插入上传记录-开始处理")
    try:
        # 获取请求的JSON数据
        request_data = request.get_json()
        # 提取纳税人识别号
        nsrsbh = request_data['parameters']['nsrsbh']
        # 提取流水号
        lsh = request_data['parameters']['lsh']
        # 提取区域代码
        area_code = request_data['parameters']['area']
        # 提取数据类型
        data_type = request_data['parameters']['type']
        # 提取税务数据文件名
        tax_data = request_data['parameters']['filename']
        # 提取日期
        date = request_data['parameters']['date']

        # 判断filename是否包含逗号（多个文件）
        if ',' in tax_data:
            # 分割文件名
            file_list = tax_data.split(',')
            # 为每个文件构造完整路径
            path_list = [f'xyun/preloan_data/{date}/{nsrsbh}/{lsh}/{file_name.strip()}' for file_name in file_list]
            # 用逗号拼接所有文件路径
            filename = ','.join(path_list)
        else:
            # 单个文件的情况，按原方式构造路径
            filename = f'xyun/preloan_data/{date}/{nsrsbh}/{lsh}/{tax_data}'

        # 创建数据库游标
        cursor_xc_origin_rpa = cnx.cursor()
        # SQL插入语句
        insert_xc_origin_rpa = """
        INSERT INTO zbx_boshu.xc_origin_rpa(nsrsbh, lsh, area_code, data_type, tax_data)
        VALUES (%s, %s, %s, %s, %s) """

        # 插入值
        values = (
            nsrsbh, lsh, area_code, data_type, filename
        )
        # 执行SQL语句
        cursor_xc_origin_rpa.execute(insert_xc_origin_rpa, values)
        # 格式化SQL语句用于日志记录
        formatted_sql = insert_xc_origin_rpa % tuple(map(repr, values))
        # 提交事务
        cnx.commit()
        # 记录调试日志
        logger.debug("插入成功结果至xc_origin_rpa表！")
        # 构造结果文件路径
        result_file = os.path.join(Config.TEST_RESULTS_DIR, f"kafkasend.json")
        # 获取当前时间
        end_time = datetime.now()
        # 格式化为指定格式：yyyy-mm-dd hh24:mi:ss
        formatted_time = end_time.strftime('%Y-%m-%d %H:%M:%S')
        # 构造测试结果
        test_result = {
            "title": "执行数据插入",
            "duanyan": f"执行成功！插入sql：{formatted_sql}",
            "success": "true",
            "oktime": "",
            "datetime": formatted_time,
            "message": "通过"
        }

        # 将测试结果写入JSON文件
        # 如果文件不存在或内容损坏，先初始化空数组
        # 检查文件是否存在
        if not os.path.isfile(result_file):
            # 创建文件并初始化空数组
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump([], f, ensure_ascii=False)

        # 读出来 -> list
        # 打开文件读取数据
        with open(result_file, 'r', encoding='utf-8') as f:
            try:
                # 加载JSON数据
                data = json.load(f)
                # 确保数据是列表类型
                if not isinstance(data, list):
                    data = []
            # 处理JSON解析错误
            except json.JSONDecodeError:
                data = []

        # 追加当前结果
        data.append(test_result)

        # 整体写回（覆盖写，确保始终是一个合法数组）
        # 将数据写回文件
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        response = {"success": "true", "message": "通过"}
        logger.error("插入上传记录-处理完成！响应内容如下：%s", response)
        # 返回成功结果
        return response
    except Exception as e:
        logger.error("插入上传记录-捕获异常！异常原因为：%s", e)
        # 返回错误响应
        return "程序出错了！"
    # 最终执行块
    finally:
        # 关闭游标
        cursor_xc_origin_rpa.close()


# 执行SQL插入函数
def inst_xc_origin():
    # 连接数据库
    abc = connect_mysql()
    # 执行插入操作
    bcd = inst_xc_origin_rpa(abc)
    # 返回结果
    return bcd



# 插入xc_origin_rpa表函数
def sele_xc_result_records(cnx):
    logger.info("查询清洗记录-开始处理")
    try:
        # 获取请求的JSON数据
        abc = request.get_json()
        # 提取纳税人识别号
        nsrsbh = abc['parameters']['nsrsbh']
        # 提取流水号
        lsh = abc['parameters']['lsh']
        # 创建数据库游标
        cursor_xc_result_records = cnx.cursor()
        # SQL插入语句
        sele_xc_result_records = """
        select lsh,nsrsbh,code,error_message,data_type,create_time from zbx_boshu.xc_tdm_clean_result_records where nsrsbh = %s and lsh = %s order by create_time desc"""
        # 查询条件
        values = (
            nsrsbh, lsh
        )
        # 执行SQL语句
        cursor_xc_result_records.execute(sele_xc_result_records, values)
        # 格式化SQL语句用于日志记录
        formatted_sql = sele_xc_result_records % tuple(map(repr, values))

        results = cursor_xc_result_records.fetchall()
        result_rows = []

        for row in results:
            # 假设 create_time 是 datetime 类型
            formatted_create_time = row[5].strftime('%Y-%m-%d %H:%M:%S') if isinstance(row[5], datetime) else \
            row[5]
            # 将每个查询结果存储到列表中
            result_rows.append({
                "lsh": row[0],
                "nsrsbh": row[1],
                "code": row[2],
                "error_message": row[3],
                "data_type": row[4],
                "create_time": formatted_create_time
            })
            logger.info(f"{row}")
        # 记录调试日志
        logger.debug("查询结果xc_tdm_clean_result_records表！")
        # 构造结果文件路径
        result_file = os.path.join(Config.TEST_RESULTS_DIR, f"kafkasend.json")
        # 获取当前时间
        end_time = datetime.now()
        # 格式化为指定格式：yyyy-mm-dd hh24:mi:ss
        formatted_time = end_time.strftime('%Y-%m-%d %H:%M:%S')
        # 构造测试结果
        test_result = {
            "title": "执行数据查询",
            "duanyan": f"查询成功！查询结果：{result_rows}",
            "success": "true",
            "oktime": "",
            "datetime": formatted_time,
            "message": "通过"
        }

        # 将测试结果写入JSON文件
        # 如果文件不存在或内容损坏，先初始化空数组
        # 检查文件是否存在
        if not os.path.isfile(result_file):
            # 创建文件并初始化空数组
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump([], f, ensure_ascii=False)

        # 读出来 -> list
        # 打开文件读取数据
        with open(result_file, 'r', encoding='utf-8') as f:
            try:
                # 加载JSON数据
                data = json.load(f)
                # 确保数据是列表类型
                if not isinstance(data, list):
                    data = []
            # 处理JSON解析错误
            except json.JSONDecodeError:
                data = []

        # 追加当前结果
        data.append(test_result)

        # 整体写回（覆盖写，确保始终是一个合法数组）
        # 将数据写回文件
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        response = {"success": "true", "message": "通过"}
        logger.info("查询清洗记录-处理完成！响应内容如下：%s", response)
        # 返回成功结果
        return response
    except Exception as e:
        logger.error("查询清洗记录-捕获异常！异常原因为：%s", e)
        # 返回错误响应
        return "程序出错了！"
    # 最终执行块
    finally:
        # 关闭游标
        cursor_xc_result_records.close()


# 执行SQL查询函数
def sele_xc_qx_records():
    logger.info("查询清洗结果-开始处理")
    try:
        # 连接数据库
        abc = connect_mysql()
        # 执行插入操作
        response = sele_xc_result_records(abc)
        logger.info("查询清洗结果-处理完成！响应内容如下：%s", response)
        # 返回结果
        return response
    except Exception as e:
        logger.error("查询清洗结果-捕获异常！异常原因为：%s", e)
        return "程序出错了！"






# 文件上传API
# 上传S3文件函数
def upload_s3_file():
    logger.info("S3文件上传-开始处理！")
    # 创建S3客户端
    s3_client = boto3.client(
        's3',
        endpoint_url=S3_URL,
        aws_access_key_id=AWS_ACCESS_KEY_ID,
        aws_secret_access_key=AWS_SECRET_ACCESS_KEY
    )
    """处理文件上传请求"""
    # 获取当前日期，格式为 YYYYMMDD
    current_date = datetime.now().strftime(UPLOAD_DATE_FORMAT)

    try:
        # 从请求中获取文件和参数
        # 获取上传的文件列表（多文件支持）
        files = request.files.getlist('files')  # 修改这里：获取文件列表

        # 获取表单中的parameters字段
        parameters_json = request.form.get('parameters')  # 获取表单中的parameters字段
        # 将JSON字符串解析为字典
        parameters_dict = json.loads(parameters_json)  # 将JSON字符串解析为字典
        # 提取纳税人识别号
        nsrsbh = parameters_dict.get('nsrsbh')  # 提取nsrsbh
        # 提取流水号
        lsh = parameters_dict.get('lsh')  # 提取lsh



        # 创建文件存储路径
        # 本地存储目录
        category_path = os.path.join(UPLOAD_FOLDER)  # 本地存储目录
        # 日期子目录
        date_path = os.path.join(category_path, current_date)  # 日期子目录

        # 确保目录存在
        # 如果目录不存在则创建
        os.makedirs(date_path, exist_ok=True)  # 如果目录不存在则创建

        # 用于记录上传结果
        success_count = 0
        error_count = 0
        upload_paths = []

        # 处理每个文件
        for file in files:
            if file.filename == '':
                continue

            try:
                # 获取文件名
                filename = file.filename  # 获取文件名

                # 生成文件保存路径
                file_path = os.path.join(date_path, filename)  # 生成文件保存路径

                # 保存文件到本地
                file.save(file_path)  # 保存文件到本地

                # 生成上传路径
                # 根据模板生成S3上传路径
                upload_path = UPLOAD_PATH_TEMPLATE.format(
                    date=current_date,
                    nsrsbh=nsrsbh,
                    lsh=lsh,
                    filename=filename
                )  # 根据模板生成S3上传路径

                # 上传到S3
                try:
                    # 打开文件并上传到S3
                    # 以二进制读取模式打开文件
                    with open(file_path, 'rb') as f:
                        # 上传文件到S3
                        s3_client.upload_fileobj(
                            f,
                            Bucket=BUCKET_NAME,
                            Key=upload_path
                        )
                    # 记录成功信息
                    success_count += 1
                    upload_paths.append(upload_path)

                # 处理上传异常
                except Exception as e:
                    # 记录错误信息
                    logger.error("S3文件上传-捕获异常！异常原因为：%s", e)  # 记录错误
                    error_count += 1

            except Exception as e:
                logger.error("S3文件上传-捕获异常！异常原因为：%s", e)
                error_count += 1

        # 构造结果文件路径
        result_file = os.path.join(Config.TEST_RESULTS_DIR, f"kafkasend.json")
        # 获取当前时间
        end_time = datetime.now()
        # 格式化为指定格式：yyyy-mm-dd hh24:mi:ss
        formatted_time = end_time.strftime('%Y-%m-%d %H:%M:%S')

        # 构造测试结果消息
        if error_count == 0:
            message = f"所有文件上传成功！共 {success_count} 个文件"
        else:
            message = f"文件上传完成，成功 {success_count} 个，失败 {error_count} 个"

        # 返回成功响应
        # 构造测试结果
        test_result = {
            "title": "执行S3文件上传",
            "duanyan": f"执行成功！上传路径：{', '.join(upload_paths)}",
            "success": "true" if error_count == 0 else "false",
            "oktime": "",
            "datetime": formatted_time,
            "message": message
        }

        # 将测试结果写入JSON文件
        # 如果文件不存在或内容损坏，先初始化空数组
        # 检查文件是否存在
        if not os.path.isfile(result_file):
            # 创建文件并初始化空数组
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump([], f, ensure_ascii=False)

        # 读出来 -> list
        # 打开文件读取数据
        with open(result_file, 'r', encoding='utf-8') as f:
            try:
                # 加载JSON数据
                data = json.load(f)
                # 确保数据是列表类型
                if not isinstance(data, list):
                    data = []
            # 处理JSON解析错误
            except json.JSONDecodeError:
                data = []

        # 追加当前结果
        data.append(test_result)

        # 整体写回（覆盖写，确保始终是一个合法数组）
        # 将数据写回文件
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        # 返回成功结果
        response = {
            "success": "true" if error_count == 0 else "false",
            "message": message,
            "success_count": success_count,
            "error_count": error_count
        }
        logger.info("S3文件上传-处理完成！响应内容如下：%s", response)
        return response
    # 处理异常
    except Exception as e:
        # 记录错误日志
        logger.error("S3文件上传-捕获异常！异常原因为: %s", e)  # 记录错误
        # 返回错误响应
        return "程序出错了！"  # 返回错误响应