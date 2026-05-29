import json
import requests


def encrypt_decrypt(content, type):
    """调用加解密接口的通用函数"""
    # 定义目标URL，这里是一个加解密接口的地址
    url = "http://119.29.173.141:8086/util/jjm"  # 请确保链接拼写正确
    # 定义请求体的数据结构
    data = {
        "qudao": "zhejiang",  # 渠道参数
        "content": content,  # 需要加密或解密的内容
        "type": type,  # 加密或解密的类型
        "key": "795681acf1a740e7"  # 加密密钥
    }
    # 将请求体数据转换为JSON格式
    data_json = json.dumps(data)
    # 定义请求头，明确指定内容类型为JSON
    headers = {
        "Content-Type": "application/json"  # 明确指定请求头
    }
    # 发送POST请求到目标URL
    response = requests.post(url, data=data_json, headers=headers, timeout=5)
    xml_data = response.text
    # 返回XML格式的数据
    return xml_data