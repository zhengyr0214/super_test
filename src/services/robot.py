"""
Flask测试执行服务入口文件
提供测试执行、健康检查、日志查看的API接口
"""
# -*- coding: utf-8 -*-

# 导入标准库模块
from flask import request, render_template  # Flask核心模块

from config.config import Config  # 应用配置
from utils.logger import logger  # 日志记录器
from utils.response import success_response, error_response  # 统一响应格式
import importlib  # 动态导入模块
import time  # 时间处理
import json  # JSON处理
import os  # 文件系统操作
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
# 初始化Flask应用

# ----------------------------
# 初始化操作
# ----------------------------

# ----------------------------
# 路由定义部分
# ----------------------------


def get_robothtml():
    return render_template('robot.html')


def run_robot():
    """执行测试的API端点
    流程:
        1. 接收JSON请求数据
        2. 验证测试类型参数
        3. 动态加载对应测试模块
        4. 执行测试用例
        5. 保存测试结果到文件
        6. 返回测试结果

    返回:
        JSON响应: 包含测试结果或错误信息
    """
    # 从请求中获取JSON数据
    logger.info("自动化程序运行-开始处理")
    try:
        data = request.json
        # 获取测试类型参数（如：functional, performance等）
        test_type = data.get('test_type')
        # 获取测试用例路径参数（可选）
        test_case_path = data.get('test_case_path', f"file.test_case.{test_type}_test")
        # 参数校验：测试类型不能为空
        if not test_type:
            return error_response(message="测试类型不能为空")

        # ----------------------------
        # 动态加载测试模块
        # ----------------------------
        # 根据test_case_path动态导入对应的测试模块
        test_module = None
        try:
            test_module = importlib.import_module(test_case_path)
        except ImportError:
            # 处理模块不存在的情况
            return error_response(message=f"未找到测试模块: {test_case_path}")

        # ----------------------------
        # 执行测试用例
        # ----------------------------
        logger.info(f"开始执行测试: {test_type}")
        # 动态调用测试模块中的执行函数（命名约定：run_{test_type}_test）
        test_result = getattr(test_module, f"run_{test_type}_test")()

        # ----------------------------
        # 保存测试结果
        # ----------------------------
        # 生成时间戳用于文件名
        timestamp = time.strftime("%Y%m%d%H%M%S")
        # 构建结果文件路径（示例：results/functional_20231101120000.json）
        result_file = os.path.join(Config.TEST_RESULTS_DIR, f"自动化执行结果.json")

        # 将测试结果写入JSON文件
        # 如果文件不存在或内容损坏，先初始化空数组
        if not os.path.isfile(result_file):
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump([], f, ensure_ascii=False)

        # 读出来 -> list
        with open(result_file, 'r', encoding='utf-8') as f:
            try:
                data = json.load(f)
                if not isinstance(data, list):
                    data = []
            except json.JSONDecodeError:
                data = []

        # 追加当前结果
        data.append(test_result)

        # 整体写回（覆盖写，确保始终是一个合法数组）
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        logger.info("自动化程序运行-处理完成！响应报文如下：%s",test_result)
        # 返回成功响应（包含测试结果数据）

        return test_result
    except Exception as e:
        logger.error("自动化程序运行-捕获异常！异常原因为：%s", e)
        return "程序出错了！"



def get_robotlogs():
    """获取日志内容的API端点"""
    logger.info("自动化程序运行日志-开始处理")
    file_path = "/home/tdops/python/super_test_new/src/test_results/自动化执行结果.json"
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            logs = json.load(f)        # 直接解析成 Python list
        response = success_response(data=logs, message="日志获取成功")
        logger.info("自动化程序运行日志-处理完成！响应报文如下：%s", response)
        return response
    except Exception as e:
        logger.error(f"自动化程序运行日志-捕获异常！异常原因为：%s",e)
        return "程序出错了！"

