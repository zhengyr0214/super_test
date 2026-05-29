import json
from time import sleep

import lz4.block
import base64
from kafka import KafkaProducer
import boto3
import datetime
import os
import pymysql  # 添加pymysql库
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

area = None
data_type = None
tax_data = None
upload_path = None

# Kafka连接配置
KAFKA_BROKER = '10.58.16.74:9192'
TOPIC = 'zbx.tdm.data.clean'  # 调整后的Kafka队列

# S3配置
S3_URL = "http://10.57.80.105:9000"
AWS_ACCESS_KEY_ID = '3SKiYDem1kantG738e0T'
AWS_SECRET_ACCESS_KEY = 'neobR6kionXG71S8wC48mBNmD6ZOywwwBLnms4JQ'
BUCKET_NAME = 'asiatrip'

# 上传文件路径格式
UPLOAD_DATE_FORMAT = "%Y%m%d"
UPLOAD_PATH_TEMPLATE = "xyun/preloan_data/{date}/{nsrsbh}/{lsh}/{filename}"

formatted_date = None


# MySQL配置
def connect_mysql():
    mysql_config = {
        'user': 'boshu',
        'password': 'zbx@2024$',
        'host': '10.58.11.250',
        'database': 'zbx_boshu',
        'port': 3306
    }
    return mysql_config


def replace_nsrsbh(json_data, new_nsrsbh, new_lsh, get_nsrmc):
    """
    替换json数据中的nsrsbh值
    :param json_data: 要替换的json数据
    :param new_nsrsbh: 新的nsrsbh值
    :param new_lsh: 新的lsh值
    """
    if isinstance(json_data, dict):
        # 使用字典的副本进行遍历
        for key in list(json_data.keys()):
            value = json_data[key]
            if key == 'nsrsbh':
                json_data[key] = new_nsrsbh
            elif key == 'taxpayerId':
                json_data[key] = new_nsrsbh
            elif key == 'nsrmc':
                json_data[key] = get_nsrmc
            elif key == 'taxpayerName':
                json_data[key] = get_nsrmc
            elif key == 'lsh':
                json_data[key] = new_lsh
            elif key == 'qd_gfsbh':
                json_data[key] = new_nsrsbh
            elif key == 'qd_gfmc':
                json_data[key] = get_nsrmc
            elif key == 'kj_xfsbh':
                json_data[key] = new_nsrsbh
            elif key == 'kj_xfmc':
                json_data[key] = get_nsrmc
            else:
                replace_nsrsbh(value, new_nsrsbh, new_lsh,get_nsrmc)
    elif isinstance(json_data, list):
        for item in json_data:
            replace_nsrsbh(item, new_nsrsbh, new_lsh,get_nsrmc)

def compress_string(data):
    """
    压缩字符串数据
    :param data: 要压缩的数据
    :return: 压缩后的数据和原始数据字节长度
    """
    str_json = json.dumps(data)
    input_bytes = str_json.encode('utf-8')
    compressed_data = lz4.block.compress(input_bytes)
    return compressed_data, len(input_bytes)


def assemble_kafka_message(lsh, nsrsbh, area , data_type,appid,rpaChannel):
    """
    组装Kafka消息报文
    :param lsh: 流水号
    :param nsrsbh: 纳税人识别号
    :param area: 区域
    :param data_type: 数据类型
    :return: 组装后的Kafka消息
    """
    global formatted_date
    return {
        "body": {
            "area": area,
            "cleanType": "rpa",
            "lsh": lsh,
            "modeType": "02",
            "nsrsbh": nsrsbh,
            "rpaChannel": rpaChannel,
            "appId": appid,
            "collectType": "0"
        },
        "head": {
            "queueName": TOPIC,
            "source": "ZBXTDC"
        }
    }

current_date = datetime.datetime.now()
formatted_date = current_date.strftime('%Y%m%d')


def upload_to_s3(s3_client, json_data, data_type, orderno, new_nsrsbh, new_lsh):
    """
    将JSON数据上传到S3
    :param s3_client: S3客户端
    :param json_data: 要上传的JSON数据
    :param data_type: 数据类型（fp或tax）
    :param orderno: 订单号
    :param nsrsbh: 纳税人识别号
    :param lsh: 流水号
    """
    # 生成上传路径
    global upload_path
    filename = f"{data_type}_{orderno}.json"
    upload_path = UPLOAD_PATH_TEMPLATE.format(
        date=formatted_date,
        nsrsbh=new_nsrsbh,
        lsh=new_lsh,
        filename=filename
    )
    #upload_path_str = json.dumps(upload_path, ensure_ascii=False)
    #print(upload_path_str)

    # 将JSON数据转换为字符串
    json_str = json.dumps(json_data, ensure_ascii=False)

    # 上传到S3
    try:
        s3_client.put_object(
            Bucket=BUCKET_NAME,
            Key=upload_path,
            Body=json_str.encode('utf-8')
        )
        logger.debug("成功上传文件到S3：%s", upload_path)
    except Exception as e:
        logger.debug("上传文件到S3失败：%s", e)


def send_to_kafka(producer, topic, message):
    """
    发送Kafka消息
    :param producer: Kafka生产者
    :param topic: 主题
    :param message: 消息内容
    """
    str_message = json.dumps(message)
    producer.send(topic, str_message.encode('utf-8'))





def insert_to_mysql(new_nsrsbh, new_lsh, area, data_type, upload_path):
    """
    将数据插入到MySQL数据库
    :param json_data: 要插入的JSON数据
    :param new_nsrsbh: 新的nsrsbh值
    :param new_lsh: 新的lsh值
    """
    mysql_config = connect_mysql()
    connection = None
    try:
        # 连接到MySQL数据库
        connection = pymysql.connect(
            user=mysql_config['user'],
            password=mysql_config['password'],
            host=mysql_config['host'],
            database=mysql_config['database'],
            port=mysql_config['port']
        )
        cursor = connection.cursor()

        # 构建插入SQL语句
        # 假设数据库表名为`tax_data`，字段根据实际情况调整
        sql = """
        INSERT INTO zbx_boshu.xc_origin_rpa (nsrsbh, lsh, area_code, data_type, tax_data)
        VALUES (%s, %s, %s, %s, %s)
        """
        data_tuple = (new_nsrsbh, new_lsh, area, data_type, upload_path)

        # 执行SQL语句
        cursor.execute(sql, data_tuple)
        connection.commit()
        logger.debug("插入数据至xc_origin_rpa表")
    finally:
        connection.close()


def process_and_send(file_path, new_nsrsbh, new_lsh, orderno , area, data_type,appid,rpaChannel,get_nsrmc):
    logger.debug("上传S3及发送KAFKA-开始处理")
    try:
        """
        处理文件并发送到Kafka，同时上传到S3，并插入到MySQL数据库
        :param file_path: 文件路径
        :param new_nsrsbh: 新的纳税人识别号
        :param new_lsh: 新的流水号
        :param data_type: 数据类型（fp或tax）
        :param area: 区域
        """
        # 创建Kafka生产者
        producer = KafkaProducer(bootstrap_servers=KAFKA_BROKER)

        # 创建S3客户端
        s3_client = boto3.client(
            's3',
            endpoint_url=S3_URL,
            aws_access_key_id=AWS_ACCESS_KEY_ID,
            aws_secret_access_key=AWS_SECRET_ACCESS_KEY
        )
        try:
            # 读取文件
            with open(file_path, 'r', encoding='utf-8') as f:
                json_data = json.load(f)
            # 替换nsrsbh和lsh
            if get_nsrmc == "测试企业有限公司":
                replace_nsrsbh(json_data, new_nsrsbh, new_lsh, get_nsrmc)  # 这里需要缩进
            # 上传到S3
            upload_to_s3(s3_client, json_data, data_type, orderno, new_nsrsbh, new_lsh)
        finally:
            # 插入到MySQL数据库
            insert_to_mysql(new_nsrsbh, new_lsh, area, data_type, upload_path)
            sleep(5)
            # 组装Kafka消息
            kafka_message = assemble_kafka_message(new_lsh, new_nsrsbh, area, data_type,appid,rpaChannel)
            # 发送Kafka消息
            if data_type == "tax":
                send_to_kafka(producer, TOPIC, kafka_message)
                logger.debug("上传S3及发送KAFKA-处理完成！发送到Kafka队列名：%s,消息内容：%s",TOPIC,kafka_message)
            else:
                pass
            # 关闭Kafka生产者
            producer.close()

    except Exception as e:
        logger.error("RPA-ZY轮询结果-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


