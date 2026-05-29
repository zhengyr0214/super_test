from flask import Flask, request, jsonify, render_template,send_file
from flask_cors import CORS
import json
import os
from datetime import datetime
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

file_path = "/home/tdops/python/super_test_new/src/file/order.txt"

word = {
  "success": True,
  "document": {
    "id": 1,
    "title": "新文档",
    "content": "<h1>新文档</h1><p>这里是新文档的内容，您可以在这里开始编辑...</p>",
    "lastEdited": "2025-05-28T12:00:00Z"
  }
}

DOCUMENT_FILE = "/home/tdops/python/super_test_new/src/file/word.txt"

word = "/home/tdops/python/super_test_new/src/file/word.txt"


def get_banklist():
    logger.info("获取登记项目-开始处理")
    try:
        with open(file_path,'r',encoding='utf-8') as file:
            txt = file.read()
            logger.debug("登记项目：%s", txt)
        data = json.loads(txt)
        # 提取 projects 列表
        projects = data.get('projects', [])
        response = jsonify({
                "success": True,
                "projects": projects
            })
        logger.info("获取登记项目-处理完成！响应内容如下：%s",response)
        return response
    except Exception as e:
        logger.error("获取登记项目-捕获异常！异常原因为：%s", e)
        return "程序出错了！"



def add_banklist():
    logger.info("新增登记项目-开始处理")
    try:
        data = request.get_json()
        json_data = json.dumps(data, ensure_ascii=False, indent=4)
        with open(file_path,'w',encoding='utf-8') as file:
            file.write(json_data)
        response = jsonify({
            "success": True,
            "message": "提交订单成功"
        })
        logger.info("新增登记项目-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("新增登记项目-捕获异常！异常原因为：%s", e)
        return "程序出错了！"



# 添加新文档
def add_word():
    logger.info("新增WIKI文档-开始处理")
    try:
        data = request.get_json()
        doc_id = data.get('id')
        title = data.get('title')
        content = data.get('content')
        lastEdited = data.get('lastEdited')
        response = jsonify({
            "success": True,
            "document": {"id": doc_id, "title": title, "content": content, "lastEdited": lastEdited},
            "message": "文档已添加！"
        })
        logger.info("新增WIKI文档-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("新增WIKI文档-捕获异常！异常原因为：%s", e)
        return "程序出错了！"



def get_documents():
    logger.info("获取WIKI文档列表-开始处理")
    try:
        with open(DOCUMENT_FILE, 'r', encoding='utf-8') as file:
            content = file.read()

        # 如果文件内容为空，返回空列表
        if not content.strip():
            return {
                "success": True,
                "documents": []
            }

        # 解析 JSON 数组
        docs = json.loads(content)

        response =  {
            "success": True,
            "documents": docs
        }
        logger.info("获取WIKI文档列表-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("获取WIKI文档列表-捕获异常！异常原因为：%s", e)
        return "程序出错了！"




def get_document(number,data):
    logger.info("保存WIKI文档-开始处理")
    try:
        json_data = json.dumps(data, ensure_ascii=False, indent=4)
        with open(word,'a',encoding='utf-8') as file:
            file.seek(0, 2)  # 移动到文件末尾
            if file.tell() != 0:
                file.write(',\n')  # 如果文件不是空的，写入换行和逗号
            file.write(json_data)
        response = jsonify({
            "success": True,
            "number": number,
            "message": "文档已保存！"
        })
        logger.info("保存WIKI文档-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("保存WIKI文档-捕获异常！异常原因为：%s", e)
        return "程序出错了！"






# 更新文档
def update_document(doc_id, data):
    logger.info("更新WIKI文档-开始处理")
    try:
        title = data.get('title')
        content = data.get('content')
        lastEdited = data.get('lastEdited')

        # 读取现有文档列表
        with open(DOCUMENT_FILE, 'r', encoding='utf-8') as file:
            docs = json.load(file)

        # 更新文档
        updated = False
        for doc in docs:
            if doc["id"] == doc_id:
                doc["title"] = title
                doc["content"] = content
                doc["lastEdited"] = lastEdited
                updated = True
                break

        if updated:
            # 写回文件
            with open(DOCUMENT_FILE, 'w', encoding='utf-8') as file:
                json.dump(docs, file, ensure_ascii=False, indent=4)

            response = jsonify({
                "success": True,
                "document": doc,
                "message": "文档已更新！"
            })
            logger.info("更新WIKI文档-处理完成！响应内容如下：%s", response)
            return response
        else:
            # 如果文档未找到，创建新文档
            new_doc = {
                "id": data.get('id'),
                "title": title,
                "content": content,
                "lastEdited": lastEdited
            }
            docs.append(new_doc)

            # 写回文件
            with open(DOCUMENT_FILE, 'w', encoding='utf-8') as file:
                json.dump(docs, file, ensure_ascii=False, indent=4)

            response = jsonify({
                "success": True,
                "document": new_doc,
                "message": "文档已创建！"
            })
            logger.info("更新WIKI文档-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("更新WIKI文档-捕获异常！异常原因为：%s", e)
        return "程序出错了！"
