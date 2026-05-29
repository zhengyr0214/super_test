import json
import os
import uuid

from flask import request, jsonify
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

versions = '/home/tdops/python/super_test_new/src/file/versions.txt'
requirementsfile = '/home/tdops/python/super_test_new/src/file/requirements.txt'
anli = '/home/tdops/python/super_test_new/src/naotu-file'
plan_txt = "/home/tdops/python/super_test_new/src/file/plan.txt"
userfile = "/home/tdops/python/super_test_new/src/file/renyuan.txt"


def post_testjihua_banben():
    try:
        with open(versions, 'r', encoding='utf-8') as file:
            # 加载JSON数据
            order_data = json.load(file)

        # 处理数据：将title改为name，并构建list结构
        processed_list = []
        for item in order_data:
            if "title" in item:
                # 创建新对象，将title改为name
                new_item = {
                    "name": item["title"],
                    "id": item.get("id", "")
                }
                processed_list.append(new_item)

        # 构建最终响应 - 注意字段名改为 list
        response_data = {
            "success": True,
            "list": processed_list  # 这里改为 list
        }

        # 打印调用日志
        print("versions，响应报文：", response_data)

        return jsonify(response_data)

    except Exception as e:
        print(f"处理版本数据时出错: {str(e)}")
        return jsonify({"success": False, "message": f"处理失败: {str(e)}"})


def post_testjihua_xuqiu():
    try:
        with open(requirementsfile, 'r', encoding='utf-8') as file:
            # 加载JSON数据
            order_data = json.load(file)

        # 处理数据：将title改为name，并构建list结构
        processed_list = []
        for item in order_data:
            if "title" in item:
                # 创建新对象，将title改为name
                new_item = {
                    "name": item["title"],
                    "id": item.get("id", "")
                }
                processed_list.append(new_item)

        # 构建最终响应
        response_data = {
            "success": True,
            "list": processed_list  # 使用 list 字段
        }

        # 打印调用日志
        print("xuqiu_data，响应报文：", response_data)

        return jsonify(response_data)

    except Exception as e:
        print(f"处理需求数据时出错: {str(e)}")
        return jsonify({"success": False, "message": f"处理失败: {str(e)}"})


def get_files_in_directory(directory):
    # 创建一个列表来存储所有文件的路径
    file_list = []

    # 遍历指定目录及其所有子目录
    for root, dirs, files in os.walk(directory):
        for file in files:
            # 获取文件的完整路径
            file_path = os.path.join(root, file)
            file_list.append(file_path)

    return file_list


def generate_response(directory):
    # 获取所有文件
    files = get_files_in_directory(directory)

    # 构建响应报文
    response = {
        "success": True,
        "list": [],
        "message": "操作成功"
    }

    # 用于跟踪已处理的文件名（去除后缀后）
    processed_names = set()

    # 为每个文件生成唯一的 id 并赋值 name
    for file in files:
        # 获取文件名（带后缀）
        file_name = os.path.basename(file)

        # 去除文件后缀（如 .xmind、.xlsx 等）
        # 使用 os.path.splitext 分离文件名和扩展名
        base_name, extension = os.path.splitext(file_name)

        # 检查去除后缀后的文件名是否已经处理过
        if base_name in processed_names:
            # 如果已经处理过，跳过此文件
            continue

        # 如果没有处理过，添加到已处理集合中
        processed_names.add(base_name)

        # 生成唯一的 id
        file_id = str(uuid.uuid4())

        # 添加到响应报文的 list 中，使用去除后缀的文件名
        response["list"].append({
            "id": file_id,
            "name": base_name
        })

    return response


def post_testjihua_anli():
    logger.info("测试计划案例统计-开始处理")
    try:
        # 生成响应报文
        get_anli = generate_response(anli)
        # 打印响应报文
        response = json.dumps(get_anli, ensure_ascii=False, indent=4)
        logger.info("测试计划案例统计-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("测试计划案例统计-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def post_testjihua_renyuan():
    logger.info("测试计划人员统计-开始处理")
    try:
        with open(userfile, 'r', encoding='utf-8') as file:
            file_content = file.read().strip()  # 先读取为字符串

        order_data = json.loads(file_content)
        # 确保 order_data 是列表
        if isinstance(order_data, str):
            # 如果还是字符串，尝试再次解析
            order_data = json.loads(order_data)

        # 如果 order_data 是字典且包含数据字段
        if isinstance(order_data, dict):
            # 尝试从常见字段中提取数据
            if "data" in order_data:
                order_data = order_data["data"]
            elif "list" in order_data:
                order_data = order_data["list"]
            elif "mock_data" in order_data:
                order_data = order_data["mock_data"]

        # 确保 order_data 是列表
        if not isinstance(order_data, list):
            return jsonify({"success": False, "message": "数据格式不正确"})

        processed_list = []
        for item in order_data:
            if isinstance(item, dict):
                # 人员数据可能使用不同的字段名
                name_field = item.get("username") or item.get("name") or item.get("title") or "未知"
                new_item = {
                    "name": name_field,
                    "id": item.get("id", "")
                }
                processed_list.append(new_item)

        response = jsonify({
            "success": True,
            "list": processed_list
        })
        logger.info("测试计划人员统计-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("测试计划人员统计-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def get_planlist():
    logger.info("获取测试计划列表-开始处理")
    try:
        with open(plan_txt, 'r', encoding='utf-8') as file:
            order_data = json.load(file)

            # 如果order_data是一个字典且有list字段，则使用该list
            if isinstance(order_data, dict) and 'list' in order_data:
                order_data = order_data['list']

            # 确保order_data是列表
            if not isinstance(order_data, list):
                order_data = []

            plan_list_data = {"success": True, "data": {"list": order_data}}
            response = json.dumps(plan_list_data)
            logger.info("获取测试计划列表-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("获取测试计划列表-捕获异常！异常原因为：%s", e)
        return jsonify({"success": False, "message": str(e)})


def add_plan():
    logger.info("新增测试计划-开始处理")
    try:
        get_reques = request.get_json()
        if not isinstance(get_reques, dict):
            logger.error("请求数据格式错误，不是字典：%s", get_reques)
            return jsonify({"success": False, "message": "请求数据格式错误"})

        # 确保有ID
        if not get_reques.get('id'):
            get_reques['id'] = str(uuid.uuid4())

        # 读取现有计划
        try:
            with open(plan_txt, 'r', encoding='utf-8') as file:
                order_data = json.load(file)
                # 如果order_data是字典且有list字段，则使用该list
                if isinstance(order_data, dict) and 'list' in order_data:
                    order_data = order_data['list']
                # 确保order_data是列表
                if not isinstance(order_data, list):
                    order_data = []
        except (FileNotFoundError, json.JSONDecodeError):
            order_data = []

        # 添加新计划
        order_data.append(get_reques)

        # 写回文件，直接存储列表
        with open(plan_txt, 'w', encoding='utf-8') as file:
            json.dump(order_data, file, ensure_ascii=False, indent=4)

        response = {"success": True, "data": "ok"}
        logger.info("新增测试计划-处理完成！响应内容如下：%s", response)
        return jsonify(response)
    except Exception as e:
        logger.error("新增测试计划-捕获异常！异常原因为：%s", e)
        return jsonify({"success": False, "message": str(e)})


def update_plan():
    logger.info("更新测试计划-开始处理")
    try:
        get_reques = request.get_json()
        if not isinstance(get_reques, dict):
            logger.error("请求数据格式错误，不是字典：%s", get_reques)
            return jsonify({"success": False, "message": "请求数据格式错误"})

        if not get_reques.get('id'):
            return jsonify({"success": False, "message": "计划ID不能为空"})

        # 读取现有计划
        with open(plan_txt, 'r', encoding='utf-8') as file:
            order_data = json.load(file)
            # 如果order_data是字典且有list字段，则使用该list
            if isinstance(order_data, dict) and 'list' in order_data:
                order_data = order_data['list']
            # 确保order_data是列表
            if not isinstance(order_data, list):
                order_data = []

        # 查找并更新计划
        updated = False
        for i, plan in enumerate(order_data):
            if plan.get('id') == get_reques['id']:
                order_data[i] = get_reques
                updated = True
                break

        if not updated:
            return jsonify({"success": False, "message": "未找到对应的测试计划"})

        # 写回文件，直接存储列表
        with open(plan_txt, 'w', encoding='utf-8') as file:
            json.dump(order_data, file, ensure_ascii=False, indent=4)

        response = {"success": True, "data": "ok"}
        logger.info("更新测试计划-处理完成！响应内容如下：%s", response)
        return jsonify(response)
    except Exception as e:
        logger.error("更新测试计划-捕获异常！异常原因为：%s", e)
        return jsonify({"success": False, "message": str(e)})


def delete_plan():
    logger.info("删除测试计划-开始处理")
    try:
        get_reques = request.get_json()
        if not isinstance(get_reques, dict):
            logger.error("请求数据格式错误，不是字典：%s", get_reques)
            return jsonify({"success": False, "message": "请求数据格式错误"})

        plan_id = get_reques.get('id')
        if not plan_id:
            return jsonify({"success": False, "message": "计划ID不能为空"})

        # 读取现有计划
        with open(plan_txt, 'r', encoding='utf-8') as file:
            order_data = json.load(file)
            # 如果order_data是字典且有list字段，则使用该list
            if isinstance(order_data, dict) and 'list' in order_data:
                order_data = order_data['list']
            # 确保order_data是列表
            if not isinstance(order_data, list):
                order_data = []

        # 过滤掉要删除的计划
        original_count = len(order_data)
        order_data = [plan for plan in order_data if plan.get('id') != plan_id]

        if len(order_data) == original_count:
            return jsonify({"success": False, "message": "未找到对应的测试计划"})

        # 写回文件，直接存储列表
        with open(plan_txt, 'w', encoding='utf-8') as file:
            json.dump(order_data, file, ensure_ascii=False, indent=4)

        response = {"success": True, "data": "ok"}
        logger.info("删除测试计划-处理完成！响应内容如下：%s", response)
        return jsonify(response)
    except Exception as e:
        logger.error("删除测试计划-捕获异常！异常原因为：%s", e)
        return jsonify({"success": False, "message": str(e)})