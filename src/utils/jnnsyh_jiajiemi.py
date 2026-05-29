import json
import requests


def encrypt_decrypt(data):
    """调用加解密接口的通用函数"""
    # 定义目标URL，这里是一个加解密接口的地址
    url = "http://119.29.173.141:8086/util/zbx/jjm"  # 请确保链接拼写正确
    # 定义请求体的数据结构
    data = {
        "sign": "02a5981e7ca373d2c23a6f4e33583866d5b62e4694376210ab7057579843b84c",  # 渠道参数
        "mock_data": data,  # 需要加密或解密的内容
        "type": "jiemi",  # 加密或解密的类型
        "secretKey": "y9xv6eySyrv31CKRwIndyQ=="  # 加密密钥
    }
    # 将请求体数据转换为JSON格式
    data_json = json.dumps(data)
    # 定义请求头，明确指定内容类型为JSON
    headers = {
        "Content-Type": "application/json"  # 明确指定请求头
    }
    # 发送POST请求到目标URL
    response = requests.post(url, data=data_json, headers=headers, timeout=5)
    return response.text