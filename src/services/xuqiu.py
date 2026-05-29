# 导入Flask框架及相关模块
from flask import Flask, request, jsonify, render_template, send_from_directory
# 导入JSON处理模块
import json
# 导入操作系统接口模块
import os
# 导入安全文件名处理工具
from werkzeug.utils import secure_filename
# 导入日期时间模块
import datetime
# 导入UUID生成模块
import uuid
# 导入日志记录模块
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




# 定义需求文件路径
requirementsfile = '/home/tdops/python/super_test_new/src/file/requirements.txt'
# 定义版本文件路径
versions = '/home/tdops/python/super_test_new/src/file/versions.txt'
# 定义银行文件路径
banks = '/home/tdops/python/super_test_new/src/file/banks.txt'
# 定义附件目录路径
ATTACHMENTS_DIR = '/home/tdops/python/super_test_new/src/file/'

# 确保附件目录存在
for subdir in ['requirements', 'versions', 'banks']:
    # 构建子目录路径
    dir_path = os.path.join(ATTACHMENTS_DIR, subdir)
    # 创建子目录，如果已存在则不报错
    os.makedirs(dir_path, exist_ok=True)

# 允许的文件类型集合
ALLOWED_EXTENSIONS = {
    'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx', 'xls', 'xlsx',
    'ppt', 'pptx', 'zip', 'rar', '7z', 'md', 'json', 'xml', 'csv'
}


# 检查文件类型是否允许
def allowed_file(filename):
    # 检查文件名是否包含扩展名且扩展名在允许列表中
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# 生成唯一文件名
def generate_unique_filename(original_filename):
    # 获取文件名和扩展名
    name, ext = os.path.splitext(original_filename)
    # 生成8位UUID
    unique_id = str(uuid.uuid4())[:8]
    # 组合成唯一文件名：原始名称_UUID.扩展名
    return f"{name}_{unique_id}{ext}"


# 获取文件大小并格式化
def get_file_size(file_path):
    # 获取文件大小（字节）
    size = os.path.getsize(file_path)
    # 遍历单位进行格式化
    for unit in ['B', 'KB', 'MB', 'GB']:
        # 如果大小小于1024则使用当前单位
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        # 大小除以1024进入下一级单位
        size /= 1024.0
    # 如果超过GB则使用TB单位
    return f"{size:.1f} TB"


# 获取需求列表
def get_requirements():
    logger.info("获取需求列表-开始处理")
    try:
        # 打开需求文件并读取数据
        with open(requirementsfile, 'r', encoding='utf-8') as file:
            # 加载JSON数据
            order_data = json.load(file)
            # 构建响应数据结构
            requirements = {"success": True, "data": order_data}
        # 将响应数据转换为JSON字符串
        response = json.dumps(requirements)
        # 返回JSON响应
        logger.info("获取需求列表-处理完成！响应内容如下：%s",response)
        return response
    except Exception as e:
        logger.error("获取需求列表-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


# 获取版本列表
def get_versions():
    logger.info("获取版本列表-开始处理")
    try:
        # 打开版本文件并读取数据
        with open(versions, 'r', encoding='utf-8') as file:
            # 加载JSON数据
            order_data = json.load(file)
            # 构建响应数据结构
            versions_data = {"success": True, "data": order_data}
        # 将响应数据转换为JSON字符串
        response = json.dumps(versions_data)
        logger.info("获取版本列表-处理完成！响应内容如下：%s",response)
        return response
    except Exception as e:
        logger.error("获取版本列表-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


# 获取银行登记列表
def get_banks():
    logger.info("获取银行列表-开始处理")
    try:
        # 打开银行文件并读取数据
        with open(banks, 'r', encoding='utf-8') as file:
            # 加载JSON数据
            order_data = json.load(file)
            # 构建响应数据结构
            banks_data = {"success": True, "data": order_data}
        # 将响应数据转换为JSON字符串
        response = json.dumps(banks_data)
        logger.info("获取版本列表-处理完成！响应内容如下：%s",response)
        return response
    except Exception as e:
        logger.error("获取银行列表-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


# 获取需求详情
def get_requirements_xq(id):
    logger.info("获取需求详情-开始处理")
    try:
        # 打开并读取需求JSON文件
        with open(requirementsfile, 'r', encoding='utf-8') as file:
            # 加载JSON数据
            order_data = json.load(file)
        # 根据传入的id查找对应的需求
        requirement = next((item for item in order_data if item['id'] == id), None)
        # 如果找到需求
        if requirement:
            # 确保attachments字段存在且格式正确
            if 'attachments' not in requirement:
                # 如果不存在则初始化为空列表
                requirement['attachments'] = []
            elif requirement['attachments'] and isinstance(requirement['attachments'][0], str):
                # 如果是旧格式的字符串数组，转换为新格式的对象数组
                requirement['attachments'] = [
                    {
                        "id": i + 1,
                        "name": filename,
                        "size": "未知",
                        "filename": filename
                    }
                    for i, filename in enumerate(requirement['attachments'])
                ]
        # 构建响应数据
        response_data = {"success": True, "data": requirement}
        # 将响应数据转换为JSON格式
        response = json.dumps(response_data, ensure_ascii=False)
        # 返回响应数据
        logger.info("获取需求详情-处理完成！响应内容如下：%s",response)
        return response
    except Exception as e:
        logger.error("获取需求详情-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


# 获取版本详情
def get_versions_xq(id):
    logger.info("获取版本详情-开始处理")
    try:
        # 打开并读取版本JSON文件
        with open(versions, 'r', encoding='utf-8') as file:
            # 加载JSON数据
            order_data = json.load(file)
        # 根据传入的id查找对应的版本
        requirement = next((item for item in order_data if item['id'] == id), None)
        # 构建响应数据
        response_data = {"success": True, "data": requirement}
        # 将响应数据转换为JSON格式
        response = json.dumps(response_data, ensure_ascii=False)
        logger.info("获取版本详情-处理完成！响应内容如下：%s", response)
        # 返回响应数据
        return response
    except Exception as e:
        logger.error("获取版本详情-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


# 获取银行详情
def get_banks_xq(id):
    logger.info("获取银行详情-开始处理")
    try:
        # 打开并读取银行JSON文件
        with open(banks, 'r', encoding='utf-8') as file:
            # 加载JSON数据
            order_data = json.load(file)
        # 根据传入的id查找对应的银行
        requirement = next((item for item in order_data if item['id'] == id), None)
        # 构建响应数据
        response_data = {"success": True, "data": requirement}
        # 将响应数据转换为JSON格式
        response = json.dumps(response_data, ensure_ascii=False)
        logger.info("获取银行详情-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("获取版本详情-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


# 更新需求详情
def update_requirements_xq(id):
    logger.info("更新需求详情-开始处理")
    try:
        # 根据内容类型获取数据
        if request.content_type and request.content_type.startswith('application/json'):
            # 如果是JSON请求，获取JSON数据
            data = request.get_json() or {}
            # 标记为JSON请求
            is_json_request = True
        else:
            # 如果是表单请求，从表单获取数据
            data = {
                'title': request.form.get('title'),
                'content': request.form.get('content'),
                'priority': request.form.get('priority'),
                'status': request.form.get('status')
            }
            # 标记为非JSON请求
            is_json_request = False
            # 获取上传的附件列表
            attachments = request.files.getlist('attachments')

        # 读取需求数据
        with open(requirementsfile, 'r', encoding='utf-8') as file:
            # 加载JSON数据
            requirements_data = json.load(file)

        # 查找需求
        for item in requirements_data:
            # 如果找到匹配的ID
            if item['id'] == id:
                # 记录更新的字段
                updated_fields = []

                # 更新基本字段
                for field in ['title', 'content', 'priority', 'status']:
                    # 如果字段在数据中且不为空
                    if field in data and data[field] is not None:
                        # 如果是数字字段则转换为整数
                        if field in ['priority', 'status']:
                            item[field] = int(data[field])
                        else:
                            # 其他字段直接赋值
                            item[field] = data[field]
                        # 记录更新的字段
                        updated_fields.append(field)

                # 处理附件（仅限表单请求）
                if not is_json_request:
                    # 确保attachments字段存在
                    if 'attachments' not in item:
                        item['attachments'] = []
                    elif item['attachments'] and isinstance(item['attachments'][0], str):
                        # 转换旧格式到新格式
                        item['attachments'] = [
                            {
                                "id": i + 1,
                                "name": filename,
                                "size": "未知",
                                "filename": filename
                            }
                            for i, filename in enumerate(item['attachments'])
                        ]

                    # 处理新上传的附件
                    # 处理新上传的附件
                    new_attachments = []
                    # 遍历所有附件
                    for attachment in attachments:
                        # 如果文件名不为空且类型允许
                        if attachment.filename != '' and allowed_file(attachment.filename):
                            # 使用原始文件名
                            original_filename = attachment.filename
                            # 生成唯一文件名
                            unique_filename = generate_unique_filename(original_filename)
                            # 构建保存路径
                            save_path = os.path.join(ATTACHMENTS_DIR, 'requirements', unique_filename)
                            # 保存文件
                            attachment.save(save_path)

                            # 创建附件记录
                            new_attachment = {
                                "id": max([att.get('id', 0) for att in item['attachments']], default=0) + 1,
                                "name": original_filename,  # 使用原始文件名
                                "size": get_file_size(save_path),
                                "filename": unique_filename  # 存储用唯一名称
                            }
                            # 添加到附件列表
                            item['attachments'].append(new_attachment)
                            # 记录新附件
                            new_attachments.append(original_filename)

                # 保存回文件
                with open(requirementsfile, 'w', encoding='utf-8') as file:
                    # 写入更新后的数据
                    json.dump(requirements_data, file, ensure_ascii=False, indent=4)

                # 构建响应消息
                update_msg = f"需求更新成功"
                # 如果有更新的字段则添加到消息
                if updated_fields:
                    update_msg += f"，更新了字段: {', '.join(updated_fields)}"
                # 如果有新附件则添加到消息
                if not is_json_request and new_attachments:
                    update_msg += f"，添加了附件: {', '.join(new_attachments)}"

                # 返回成功响应
                response =  jsonify({"success": True, "msg": update_msg, "data": item})
                logger.info("更新需求详情-处理完成！响应内容如下：%s",response)
                return response
    except Exception as e:
        logger.error("更新需求详情-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


# 更新版本详情
def update_versions_xq(id):
    logger.info("更新版本详情-开始处理")
    try:
        # 打开并读取版本JSON文件
        with open(versions, 'r', encoding='utf-8') as file:
            # 加载JSON数据
            order_data = json.load(file)
        # 获取请求体中的新数据
        new_data = request.json
        # 根据传入的id查找对应的版本
        for item in order_data:
            # 如果找到匹配的ID
            if item['id'] == id:
                # 更新匹配到的版本详情
                item.update(new_data)
                # 将更新后的数据写回JSON文件
                with open(versions, 'w', encoding='utf-8') as file:
                    # 写入更新后的数据
                    json.dump(order_data, file, ensure_ascii=False, indent=4)
                # 返回成功响应
                response = jsonify({"success": True, "msg": "需求更新成功", "data": item})
                logger.info("更新版本详情-处理完成！响应内容如下：%s", response)
                return response
    except Exception as e:
        logger.error("更新版本详情-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


# 更新银行详情
def update_banks_xq(id):
    logger.info("更新银行详情-开始处理")
    try:
        # 打开并读取银行JSON文件
        with open(banks, 'r', encoding='utf-8') as file:
            # 加载JSON数据
            order_data = json.load(file)
        # 获取请求体中的新数据
        new_data = request.json
        # 根据传入的id查找对应的银行
        for item in order_data:
            # 如果找到匹配的ID
            if item['id'] == id:
                # 更新匹配到的银行详情
                item.update(new_data)
                # 将更新后的数据写回JSON文件（注意：这里写入了versions文件，可能是错误）
                with open(versions, 'w', encoding='utf-8') as file:
                    # 写入更新后的数据
                    json.dump(order_data, file, ensure_ascii=False, indent=4)
                # 返回成功响应
                response = jsonify({"success": True, "msg": "需求更新成功", "data": item})
                logger.info("更新银行详情-处理完成！响应内容如下：%s", response)
                return response
    except Exception as e:
        logger.error("更新银行详情-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


# 新建需求
def add_requirements():
    # 检查请求类型
    logger.info("新增需求-开始处理")
    try:
        if request.content_type and request.content_type.startswith('multipart/form-data'):
            # 表单数据：从表单获取字段
            title = request.form.get('title')
            content = request.form.get('content')
            priority = request.form.get('priority')
            status = request.form.get('status')
            # 获取上传的附件列表
            attachments = request.files.getlist('attachments')
        else:
            # JSON数据：从JSON获取字段
            data = request.get_json()
            title = data.get('title')
            content = data.get('content')
            priority = data.get('priority')
            status = data.get('status')
            # 初始化空附件列表
            attachments = []

        # 读取需求数据
        with open(requirementsfile, 'r', encoding='utf-8') as file:
            # 加载JSON数据
            requirements_data = json.load(file)

        # 检查标题是否重复
        for req in requirements_data:
            # 如果标题已存在
            if req.get("title") == title:
                # 返回错误响应
                return jsonify({"success": False, "message": f"需求 '{title}' 已存在"})

        # 生成新ID：取最大ID加1，如果列表为空则从1开始
        new_id = max(item['id'] for item in requirements_data) + 1 if requirements_data else 1

        # 新建需求对象
        new_requirement = {
            "id": new_id,
            "title": title,
            "content": content,
            "priority": int(priority) if priority is not None else 1,
            "status": int(status) if status is not None else 0,
            "attachments": [],
            "created": datetime.datetime.now().strftime("%Y-%m-%d")
        }

        # 保存附件
        for attachment in attachments:
            # 如果文件名不为空且类型允许
            if attachment.filename != '' and allowed_file(attachment.filename):
                # 使用原始文件名（用于显示和存储）
                original_filename = attachment.filename
                # 生成唯一文件名（防止冲突）
                unique_filename = generate_unique_filename(original_filename)
                # 构建保存路径
                save_path = os.path.join(ATTACHMENTS_DIR, 'requirements', unique_filename)
                # 保存文件
                attachment.save(save_path)

                # 创建附件记录 - 使用原始文件名
                new_attachment = {
                    "id": len(new_requirement['attachments']) + 1,
                    "name": original_filename,  # 显示用原始名称
                    "size": get_file_size(save_path),
                    "filename": unique_filename  # 存储用唯一名称（包含原始名称）
                }
                # 添加到附件列表
                new_requirement['attachments'].append(new_attachment)

        # 添加到数据列表
        requirements_data.append(new_requirement)

        # 写回文件
        with open(requirementsfile, 'w', encoding='utf-8') as file:
            # 写入更新后的数据
            json.dump(requirements_data, file, ensure_ascii=False, indent=4)

        # 返回成功响应
        response = jsonify({"success": True, "data": new_requirement})
        logger.info("新增需求-开始处理！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("新增需求-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


# 上传附件到需求
def upload_requirement_attachment(req_id):
    logger.info("上传需求附件-开始处理")
    try:
        # 检查是否有文件
        if 'file' not in request.files:
            # 返回错误响应
            return jsonify({"success": False, "message": "没有上传文件"}), 400

        # 获取所有文件
        files = request.files.getlist('file')
        # 如果没有文件或所有文件名为空
        if not files or all(file.filename == '' for file in files):
            # 返回错误响应
            return jsonify({"success": False, "message": "没有选择文件"}), 400

        # 读取需求数据
        with open(requirementsfile, 'r', encoding='utf-8') as f:
            # 加载JSON数据
            requirements_data = json.load(f)

        # 查找需求
        requirement = next((r for r in requirements_data if r["id"] == req_id), None)
        # 如果需求不存在
        if not requirement:
            # 返回错误响应
            return jsonify({"success": False, "message": "需求不存在"}), 404

        # 确保attachments字段存在
        if 'attachments' not in requirement:
            requirement['attachments'] = []

        # 记录上传的附件
        uploaded_attachments = []

        # 处理每个文件
        for file in files:
            # 如果文件名为空则跳过
            if file.filename == '':
                continue

            # 检查文件类型
            if not allowed_file(file.filename):
                continue

            # 使用原始文件名
            original_filename = file.filename
            # 生成唯一文件名
            unique_filename = generate_unique_filename(original_filename)
            file_path = os.path.join(ATTACHMENTS_DIR, 'requirements', unique_filename)

            # 确保目录存在
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            # 保存文件
            file.save(file_path)

            # 创建附件记录
            attachment_id = max([att.get('id', 0) for att in requirement['attachments']], default=0) + 1
            new_attachment = {
                "id": attachment_id,
                "name": original_filename,  # 使用原始文件名
                "size": get_file_size(file_path),
                "filename": unique_filename  # 存储用唯一名称
            }

            # 添加到附件列表
            requirement['attachments'].append(new_attachment)
            # 记录上传的附件
            uploaded_attachments.append(new_attachment)

        # 保存数据
        with open(requirementsfile, 'w', encoding='utf-8') as f:
            # 写入更新后的数据
            json.dump(requirements_data, f, ensure_ascii=False, indent=4)

        # 返回成功响应
        response = jsonify({
            "success": True,
            "message": f"成功上传 {len(uploaded_attachments)} 个文件",
            "data": uploaded_attachments
        })
        logger.info("上传需求附件-开始处理！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("上传需求附件-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


# 删除需求附件
def delete_requirement_attachment(req_id, att_id):
    logger.info("删除需求附件-开始处理")
    try:
        # 读取需求数据
        with open(requirementsfile, 'r', encoding='utf-8') as f:
            # 加载JSON数据
            requirements_data = json.load(f)

        # 查找需求
        requirement = next((r for r in requirements_data if r["id"] == req_id), None)
        # 如果需求不存在
        if not requirement:
            # 返回错误响应
            return jsonify({"success": False, "message": "需求不存在"}), 404

        # 查找附件
        attachment = next((a for a in requirement.get('attachments', []) if a.get('id') == att_id), None)
        # 如果附件不存在
        if not attachment:
            # 返回错误响应
            return jsonify({"success": False, "message": "附件不存在"}), 404

        # 删除物理文件
        file_path = os.path.join(ATTACHMENTS_DIR, 'requirements', attachment['filename'])
        # 如果文件存在则删除
        if os.path.exists(file_path):
            os.remove(file_path)

        # 从需求中移除附件记录
        requirement['attachments'] = [a for a in requirement['attachments'] if a.get('id') != att_id]

        # 保存数据
        with open(requirementsfile, 'w', encoding='utf-8') as f:
            # 写入更新后的数据
            json.dump(requirements_data, f, ensure_ascii=False, indent=4)

        # 返回成功响应
        response = jsonify({"success": True, "message": "附件删除成功"})
        logger.info("删除需求附件-开始处理！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("删除需求附件-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def download_attachment(filename):
    # 记录下载日志
    logger.info("下载需求文件-开始处理")
    try:
        # 根据文件名确定类型
        if filename.startswith('req_') or 'requirements' in filename:
            # 需求附件目录
            directory = os.path.join(ATTACHMENTS_DIR, 'requirements')
            data_file = requirementsfile
        elif filename.startswith('ver_') or 'versions' in filename:
            # 版本附件目录
            directory = os.path.join(ATTACHMENTS_DIR, 'versions')
            data_file = versions
        elif filename.startswith('bank_') or 'banks' in filename:
            # 银行附件目录
            directory = os.path.join(ATTACHMENTS_DIR, 'banks')
            data_file = banks
        else:
            # 如果没有前缀，默认在requirements目录中查找
            directory = os.path.join(ATTACHMENTS_DIR, 'requirements')
            data_file = requirementsfile

        # 检查目录是否存在
        if not os.path.exists(directory):
            # 返回错误响应
            return jsonify({"success": False, "msg": "附件目录不存在"}), 404

        # 构建完整文件路径
        file_path = os.path.join(directory, filename)

        # 查找原始文件名
        original_name = filename  # 默认使用存储的文件名

        # 尝试从对应的数据文件中查找原始文件名
        if os.path.exists(data_file):
            with open(data_file, 'r', encoding='utf-8') as f:
                file_content = f.read().strip()

                data = json.loads(file_content)

                # 处理不同的数据结构
                if isinstance(data, list):
                    for item in data:
                        if isinstance(item, dict) and 'attachments' in item:
                            for att in item.get('attachments', []):
                                if isinstance(att, dict) and att.get('filename') == filename:
                                    original_name = att.get('name', filename)
                                    break
                elif isinstance(data, dict):
                    # 尝试从常见的数据结构中提取列表
                    if 'data' in data and isinstance(data['data'], list):
                        # 类似 {"success": True, "data": [...]} 的结构
                        for item in data['data']:
                            if isinstance(item, dict) and 'attachments' in item:
                                for att in item.get('attachments', []):
                                    if isinstance(att, dict) and att.get('filename') == filename:
                                        original_name = att.get('name', filename)
                                        break
                    elif 'requirements' in data and isinstance(data['requirements'], list):
                        # 类似 {"requirements": [...]} 的结构
                        for item in data['requirements']:
                            if isinstance(item, dict) and 'attachments' in item:
                                for att in item.get('attachments', []):
                                    if isinstance(att, dict) and att.get('filename') == filename:
                                        original_name = att.get('name', filename)
                                        break
        # 返回文件下载响应
        response = send_from_directory(directory, filename, as_attachment=True, download_name=original_name)
        logger.info("下载需求文件-处理完成！响应内容如下：%s",response)
        return response
    except Exception as e:
        logger.error("下载需求文件-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


# 新建版本
def add_versions():
    logger.info("新建版本-开始处理")
    try:
        # 检查请求内容类型
        if request.content_type.startswith('multipart/form_data'):
            # 从表单数据中获取字段
            title = request.form.get('title')
            date = request.form.get('date')
            content = request.form.get('content')
            checklist = request.form.get('checklist')
            checklistadd = request.form.get('checklistadd')

            # 构建请求数据对象
            request_data = {
                'title': title,
                'date': date,
                'content': content,
                'checklist': checklist,
                'checklistadd': checklistadd
            }
        else:
            # 如果是JSON请求，按原方式处理
            request_data = request.get_json()

        # 打印新增版本信息
        title = request_data["title"]

        # 读取版本数据
        with open(versions, 'r', encoding='utf-8') as file:
            # 加载JSON数据
            versions_data = json.load(file)

        # 检查是否存在相同标题的需求
        for req in versions_data:
            # 如果标题已存在
            if req.get("title") == title:
                # 构建错误响应
                response_data = {
                    "success": False,
                    "message": f"版本 '{title}' 已存在"
                }
                # 返回错误响应
                return jsonify(response_data)

        # 如果请求数据中没有id字段，生成一个唯一的id
        if 'id' not in request_data:
            # 假设id是数字类型，生成一个新的id
            if versions_data:
                # 取最大ID加1
                new_id = max(item['id'] for item in versions_data) + 1
            else:
                # 如果列表为空则从1开始
                new_id = 1
            # 设置新ID
            request_data['id'] = new_id

        # 处理文件上传
        request_data['attachments'] = []
        # 检查是否有附件上传
        if 'attachments' in request.files:
            # 获取所有附件文件
            files = request.files.getlist('attachments')
            # 遍历所有附件
            for file in files:
                # 如果文件名不为空且类型允许
                if file.filename != '' and allowed_file(file.filename):
                    # 使用原始文件名
                    original_filename = file.filename
                    # 生成唯一文件名（添加版本前缀）
                    unique_filename = f"ver_{request_data['id']}_{generate_unique_filename(original_filename)}"
                    # 构建保存路径
                    save_path = os.path.join(ATTACHMENTS_DIR, 'versions', unique_filename)
                    # 保存文件
                    file.save(save_path)

                    # 创建附件记录
                    new_attachment = {
                        "id": len(request_data['attachments']) + 1,
                        "name": original_filename,  # 使用原始文件名
                        "size": get_file_size(save_path),
                        "filename": unique_filename  # 存储用唯一名称
                    }
                    # 添加到附件列表
                    request_data['attachments'].append(new_attachment)

        # 追加新需求到列表
        versions_data.append(request_data)

        # 写回JSON文件
        with open(versions, 'w', encoding='utf-8') as file:
            # 写入更新后的数据
            json.dump(versions_data, file, ensure_ascii=False, indent=4)

        # 构建响应
        response = jsonify({"success": True, "data": request_data})
        logger.info("新建版本-处理完成！响应内容如下：%s",response)
        # 返回成功响应
        return response
    except Exception as e:
        logger.error("新建版本-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


# 新建银行
def add_banks():
    logger.info("新建银行-开始处理")
    try:
        # 获取请求JSON数据
        request_data = request.get_json()
        # 打印新增银行信息
        name = request_data["name"]

        # 读取银行数据
        with open(banks, 'r', encoding='utf-8') as file:
            # 加载JSON数据
            banks_data = json.load(file)
        # 检查是否存在相同标题的需求
        for req in banks_data:
            # 如果名称已存在
            if req.get("name") == name:
                # 构建错误响应
                response_data = {
                    "success": False,
                    "message": f"版本 '{name}' 已存在"
                }
                # 返回错误响应
                return jsonify(response_data)

        # 如果请求数据中没有id字段，生成一个唯一的id
        if 'id' not in request_data:
            # 假设id是数字类型，生成一个新的id
            if banks_data:
                # 取最大ID加1
                new_id = max(item['id'] for item in banks_data) + 1
            else:
                # 如果列表为空则从1开始
                new_id = 1
            # 设置新ID
            request_data['id'] = new_id
        # 追加新需求到列表
        banks_data.append(request_data)
        # 写回JSON文件
        with open(banks, 'w', encoding='utf-8') as file:
            # 写入更新后的数据
            json.dump(banks_data, file, ensure_ascii=False, indent=4)
        # 构建响应
        response = jsonify({"success": True, "data": request_data})
        # 返回成功响应
        logger.info("新建银行-处理完成！响应内容如下：%s",response)
        return response
    except Exception as e:
        logger.error("新建银行-捕获异常！异常原因为：%s", e)
        return "程序出错了！"

