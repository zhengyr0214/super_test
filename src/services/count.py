import os
import requests
import json
from flask import Flask, request, jsonify, render_template,send_file
import logging
import datetime
import xmind
import pandas as pd


from config.logging_config import setup_logging

# 在程序最开始配置日志
setup_logging(
    log_level=logging.DEBUG,
    log_dir="logs",
    console_output=True,
    file_output=True
)

logger = logging.getLogger(__name__)

# 数据存储文件
bug = '/home/tdops/python/super_test_new/src/file/bugs.json'
anli = '/home/tdops/python/super_test_new/src/naotu-file'
versions = '/home/tdops/python/super_test_new/src/file/versions.txt'
requirementsfile = '/home/tdops/python/super_test_new/src/file/requirements.txt'
word = "/home/tdops/python/super_test_new/src/file/word.txt"


#案例
def get_files_in_directory(directory):
    # 创建一个列表来存储所有文件的路径

    file_list = []

    # 遍历指定目录及其所有子目录
    for root, dirs, files in os.walk(directory):
        for file in files:
            # 获取文件的完整路径
            file_path = os.path.join(root, file)
            file_list.append(file_path)
    logger.info("文件路径",file_list)
    return file_list

def count_expected_results(directory):
    logger.info("测试计划案例统计-开始处理")
    file_list = get_files_in_directory(directory)
    total_row_count = 0
    skipped_files = []

    for file_path in file_list:
        try:
            if file_path.lower().endswith('.xlsx') or file_path.lower().endswith('.xls'):
                # 读取 Excel 文件
                xls = pd.ExcelFile(file_path)
                for sheet_name in xls.sheet_names:
                    df = pd.read_excel(file_path, sheet_name=sheet_name)
                    # 检查是否包含“预期结果”列
                    if '预期结果' in df.columns:
                        # 统计“预期结果”列的行数（不包括表头）
                        row_count = len(df)
                        total_row_count += row_count
        except Exception as e:
            skipped_files.append(file_path)
    logger.info("测试计划案例统计-处理完成！响应内容如下：%s", total_row_count)
    return total_row_count



#版本数
def post_banben():
    logger.info("测试计划版本统计-开始处理")
    try:
        with open(versions, 'r', encoding='utf-8') as file:
            # 加载JSON数据
            order_data = json.load(file)
            # 构建响应数据结构
            versions_data = {"success": True, "data": order_data}
            # 初始化统计变量
            title_count = 0

            # 遍历数据并进行处理
            for item in versions_data["data"]:
                if "title" in item:
                    title_count += 1  # 每次找到 title 键时，计数加1
        logger.info("测试计划版本统计-处理完成！响应内容如下：%s", title_count)
        return title_count
    except Exception as e:
        logger.error("测试计划版本统计-捕获异常！异常原因为：%s", e)
        return "程序出错了！"

#需求数
def post_xuqiu():
    logger.info("测试计划需求统计-开始处理")
    try:
        with open(requirementsfile, 'r', encoding='utf-8') as file:
            # 加载JSON数据
            order_data = json.load(file)
            # 构建响应数据结构
            xuqiu_data = {"success": True, "data": order_data}
        # 将响应数据转换为JSON字符串
            # 初始化统计变量
            title_count = 0

            # 遍历数据并进行处理
            for item in xuqiu_data["data"]:
                if "title" in item:
                    title_count += 1  # 每次找到 title 键时，计数加1
        # 打印调用日志
        logger.info("测试计划需求统计-处理完成！响应内容如下：%s", title_count)
        return title_count
    except Exception as e:
        logger.error("测试计划需求统计-捕获异常！异常原因为：%s", e)
        return "程序出错了！"

#文档数
def post_wendang():
    logger.info("测试计划文档统计-开始处理")
    try:
        with open(word, 'r', encoding='utf-8') as file:
            # 加载JSON数据
            order_data = json.load(file)
            # 构建响应数据结构
            xuqiu_data = {"success": True, "data": order_data}
        # 将响应数据转换为JSON字符串
            # 初始化统计变量
            title_count = 0

            # 遍历数据并进行处理
            for item in xuqiu_data["data"]:
                if "id" in item:
                    title_count += 1  # 每次找到 title 键时，计数加1
        # 打印调用日志
        logger.info("测试计划文档统计-处理完成！响应内容如下：%s", title_count)
        return title_count
    except Exception as e:
        logger.error("测试计划文档统计-捕获异常！异常原因为：%s", e)
        return "程序出错了！"



#bug数
def load_bugs():
    """从文件加载BUG数据"""
    with open(bug, 'r', encoding='utf-8') as f:
        logger.debug("加载BUG,返回列表")
        return json.load(f)


def get_stats():
    """获取统计信息"""
    bugs = load_bugs()

    # 计算统计数据
    total_bugs = len(bugs)
    logger.debug("总计BUG数：%s",total_bugs)

    return total_bugs




def get_api_count():
    logger.info("获取首页统计-开始处理！")
    try:
        al = count_expected_results(anli)
        bb = post_banben()
        xq = post_xuqiu()
        bug = get_stats()
        wd = post_wendang()
        response  = jsonify({"dangban":"23","anli": al,"bug":bug,"xuqiu":xq,"banben":bb,"wendang":wd})
        logger.debug("获取首页统计-处理完成！响应内容如下：%s", response.get_json())
        return response
    except Exception as e:
        logger.error("获取首页统计-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


