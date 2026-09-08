# 导入必要的模块
from flask import request, jsonify, send_from_directory, render_template
import os
from datetime import datetime
import json
import urllib.parse

from utils.xmindtoexcel import xmind_to_excel
import logging
# 创建日志记录器
from config.logging_config import setup_logging

# 在程序最开始配置日志
setup_logging(
    log_level=logging.DEBUG,
    log_dir="logs",
    console_output=True,
    file_output=True
)

logger = logging.getLogger(__name__)

# 统一仓库目录：优先环境变量，其次使用 src/naotu-file（兼容 Windows/Linux）
_SERVICE_DIR = os.path.dirname(os.path.abspath(__file__))
_SRC_DIR = os.path.dirname(_SERVICE_DIR)
_DEFAULT_UPLOAD_FOLDER = os.path.join(_SRC_DIR, 'naotu-file')
UPLOAD_FOLDER = os.environ.get('SUPER_TEST_NAOTU_DIR', _DEFAULT_UPLOAD_FOLDER)
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx', 'xls', 'xlsx', 'csv', 'json', 'xmind'}

# 确保上传文件夹存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# 允许的文件扩展名检查
def allowed_file(filename):
    """检查文件扩展名是否在允许的列表中"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# 首页路由
def gethtml():
    """渲染前端页面"""
    return render_template('zhinao.html')


# 获取文件夹列表API
def get_folders():
    """获取所有目录列表（读取naotu-file目录下的所有文件夹）"""
    logger.info("获取目录列表-开始处理")
    try:
        # 读取UPLOAD_FOLDER目录下的所有文件夹
        folders = []
        for item in os.listdir(UPLOAD_FOLDER):
            item_path = os.path.join(UPLOAD_FOLDER, item)
            if os.path.isdir(item_path):
                folders.append(item)

        # 按字母顺序排序
        folders.sort()

        response = jsonify({
            'success': True,
            'folders': folders
        })
        logger.info("获取目录列表-处理完成！找到 %d 个目录", len(folders))
        return response
    except Exception as e:
        logger.error("获取目录列表-捕获异常！异常原因为：%s", e)
        return jsonify({'success': False, 'message': f'服务器错误: {str(e)}'}), 500


# 创建文件夹API
def create_folder():
    """创建新目录"""
    logger.info("创建目录-开始处理")
    try:
        data = request.get_json()
        folder_name = data.get('name')

        if not folder_name:
            return jsonify({'success': False, 'message': '目录名称不能为空'}), 400

        # 检查目录名称是否合法
        if '/' in folder_name or '\\' in folder_name:
            return jsonify({'success': False, 'message': '目录名称不能包含斜杠'}), 400

        # 检查目录是否已存在
        folder_path = os.path.join(UPLOAD_FOLDER, folder_name)
        if os.path.exists(folder_path):
            return jsonify({'success': False, 'message': '目录已存在'}), 400

        # 创建目录
        os.makedirs(folder_path, exist_ok=True)

        logger.info(f"创建目录-成功: {folder_path}")
        return jsonify({
            'success': True,
            'message': '目录创建成功',
            'folder_name': folder_name
        })
    except Exception as e:
        logger.error("创建目录-捕获异常！异常原因为：%s", e)
        return jsonify({'success': False, 'message': f'服务器错误: {str(e)}'}), 500


# 替换后缀名
def rename_xmind_to_xlsx(file_path):
    """
    如果文件名包含.xmind，将其替换为.xlsx
    """
    # 直接替换文件名中的.xmind为.xlsx
    return file_path.replace('.xmind', '.xlsx')


# 检查文件是否已存在于整个系统中
def check_file_exists_in_system(filename):
    """
    在整个naotu-file目录下检查文件是否已存在
    返回: (exists, category, date_dir)
    """
    for root, dirs, files in os.walk(UPLOAD_FOLDER):
        # 跳过temp目录
        if 'temp' in root.split(os.sep):
            continue

        for file in files:
            if file == filename:
                # 提取路径信息
                relative_path = os.path.relpath(root, UPLOAD_FOLDER)
                parts = relative_path.split(os.sep)
                if len(parts) >= 2:
                    category = parts[0]
                    date_dir = parts[1] if len(parts) > 1 else ''
                    return True, category, date_dir
                else:
                    # 如果在根目录找到文件（理论上不应该发生）
                    return True, '', ''
    return False, '', ''


# 文件上传API - 添加全系统文件重复校验
def upload_anlifile():
    logger.info("案例文件上传-开始处理")
    try:
        # 检查是否有文件在请求中
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': '没有文件部分'}), 400

        file = request.files['file']
        # 如果用户没有选择文件，浏览器可能会发送一个没有文件名的空部分
        if file.filename == '':
            return jsonify({'success': False, 'message': '没有选择文件'}), 400

        # 检查文件是否被允许
        if not allowed_file(file.filename):
            return jsonify({'success': False, 'message': '不允许的文件类型'}), 400

        # 获取分类信息
        category = request.form.get('category')

        # 确保分类存在
        if not category:
            return jsonify({'success': False, 'message': '分类信息不完整'}), 400

        # 获取当前日期，格式为 YYYY-MM-DD
        current_date = datetime.now().strftime("%Y-%m-%d")

        # 1. 检查原始文件是否已存在于整个系统中
        exists, existing_category, existing_date = check_file_exists_in_system(file.filename)
        if exists:
            logger.warning(f"文件已存在于系统中: {file.filename}，位置: {existing_category}/{existing_date}")
            return jsonify({
                'success': False,
                'message': f'文件名称 "{file.filename}" 已存在于目录 "{existing_category}" 中'
            }), 400

        # 2. 如果是xmind文件，检查转换后的excel文件是否已存在于整个系统中
        if file.filename.lower().endswith('.xmind'):
            exclename = rename_xmind_to_xlsx(file.filename)
            exists_excel, existing_category_excel, existing_date_excel = check_file_exists_in_system(exclename)
            if exists_excel:
                logger.warning(
                    f"转换后的Excel文件已存在于系统中: {exclename}，位置: {existing_category_excel}/{existing_date_excel}")
                return jsonify({
                    'success': False,
                    'message': f'转换后的Excel文件 "{exclename}" 已存在于目录 "{existing_category_excel}" 中'
                }), 400

        # 创建文件存储路径（先到分类目录，再创建日期目录）
        category_path = os.path.join(UPLOAD_FOLDER, category)

        # 确保分类目录存在
        os.makedirs(category_path, exist_ok=True)

        # 创建日期子目录
        date_dir_path = os.path.join(category_path, current_date)
        os.makedirs(date_dir_path, exist_ok=True)

        # 生成文件名
        filename = file.filename
        file_path = os.path.join(date_dir_path, filename)

        # 3. 保存文件
        file.save(file_path)
        logger.info(f"文件保存成功: {file_path}")

        # 4. 如果是xmind文件，转换为excel
        if file.filename.lower().endswith('.xmind'):
            exclename = rename_xmind_to_xlsx(file.filename)
            excle_path = os.path.join(date_dir_path, exclename)
            logger.info(f"开始转换XMind文件: {file_path} -> {excle_path}")
            xmind_to_excel(file_path, excle_path)
            # 返回转换后的Excel文件路径
            file_path_for_response = os.path.join(category, current_date, exclename)
        else:
            # 返回原始文件路径
            file_path_for_response = os.path.join(category, current_date, filename)

        response = jsonify({
            'success': True,
            'message': '文件上传成功',
            'file_path': file_path_for_response
        })
        logger.info("案例文件上传-处理完成！响应内容为：%s", response.get_data(as_text=True))
        # 返回成功响应
        return response
    except Exception as e:
        logger.error("案例文件上传-捕获异常！异常原因为：%s", e)
        return jsonify({'success': False, 'message': f'服务器错误: {str(e)}'}), 500


# 获取文件列表API
def get_anlilist():
    logger.info("获取案例列表-开始处理")
    files = []
    try:
        # 读取UPLOAD_FOLDER下的所有文件夹（一级目录）
        for category in os.listdir(UPLOAD_FOLDER):
            category_path = os.path.join(UPLOAD_FOLDER, category)
            if os.path.isdir(category_path) and category != 'temp':  # 排除temp目录
                # 遍历分类目录下的日期目录
                for date_dir in os.listdir(category_path):
                    date_dir_path = os.path.join(category_path, date_dir)
                    if os.path.isdir(date_dir_path):
                        # 遍历日期目录中的文件
                        for filename in os.listdir(date_dir_path):
                            file_path = os.path.join(date_dir_path, filename)
                            if os.path.isfile(file_path):
                                # 获取文件的创建时间
                                file_ctime = os.path.getctime(file_path)
                                file_datetime = datetime.fromtimestamp(file_ctime).strftime('%Y-%m-%d %H:%M:%S')

                                # 获取文件大小
                                file_size = os.path.getsize(file_path)

                                # 使用正斜杠作为路径分隔符
                                file_path_for_url = f"{category}/{date_dir}/{filename}"

                                files.append({
                                    'name': filename,
                                    'path': file_path_for_url,
                                    'category': category,
                                    'date': date_dir,  # 添加日期目录信息
                                    'datetime': file_datetime,
                                    'size': file_size
                                })

        # 按上传时间倒序排列，最新的文件在前面
        files.sort(key=lambda x: x['datetime'], reverse=True)

        # 返回文件列表
        response = jsonify(files)
        logger.info("获取案例列表-处理完成！共找到 %d 个文件", len(files))
        return response
    except Exception as e:
        logger.error("获取案例列表-捕获异常！异常原因为：%s", e)
        return jsonify({'success': False, 'message': f'服务器错误: {str(e)}'}), 500


# 文件下载API
def download_anlifile():
    logger.info("案例文件下载-开始处理")
    try:
        path = request.args.get('path')
        if not path:
            return jsonify({'success': False, 'message': '缺少文件路径'}), 400

        logger.debug("原始路径参数：%s", path)

        # 对URL编码的路径进行解码
        decoded_path = urllib.parse.unquote(path)
        logger.debug("解码后的文件路径：%s", decoded_path)

        # 统一处理路径分隔符 - 同时处理正斜杠和反斜杠
        normalized_path = decoded_path.replace('\\', '/').replace('//', '/')
        logger.debug("标准化后的文件路径：%s", normalized_path)

        # 分解路径（现在格式为 category/date_dir/filename）
        parts = normalized_path.split('/')
        if len(parts) != 3:
            logger.error("路径格式错误，期望3部分，实际得到：%s", parts)
            return jsonify({'success': False, 'message': '无效的文件路径格式'}), 400

        category, date_dir, filename = parts[0], parts[1], parts[2]
        logger.debug("解析结果 - 分类：%s, 日期目录：%s, 文件名：%s", category, date_dir, filename)

        # 构建目录路径
        directory = os.path.join(UPLOAD_FOLDER, category, date_dir)
        file_full_path = os.path.join(directory, filename)

        logger.debug("完整文件路径：%s", file_full_path)

        # 检查文件是否存在
        if not os.path.exists(file_full_path):
            logger.error("文件不存在：%s", file_full_path)
            return jsonify({'success': False, 'message': '文件不存在'}), 404

        # 检查文件大小
        file_size = os.path.getsize(file_full_path)
        logger.info("文件大小：%s 字节", file_size)

        if file_size == 0:
            logger.error("文件为空：%s", file_full_path)
            return jsonify({'success': False, 'message': '文件为空'}), 400

        # 返回文件
        response = send_from_directory(directory, filename, as_attachment=True)
        logger.info("处理完成！响应报文如下：%s", response)
        return response

    except Exception as e:
        logger.error("案例文件下载-捕获异常！异常原因为：%s", e)
        return jsonify({'success': False, 'message': f'服务器错误: {str(e)}'}), 500


# XMind文件上传API - 同样需要添加全系统重复校验
def upload_xmind_file():
    logger.info("XMind文件上传-开始处理")
    try:
        # 检查是否有文件在请求中
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': '没有文件部分'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'message': '没有选择文件'}), 400

        # 只允许XMind文件
        if not file.filename.lower().endswith('.xmind'):
            return jsonify({'success': False, 'message': '只允许上传XMind文件'}), 400

        # 1. 检查原始文件是否已存在于整个系统中
        exists, existing_category, existing_date = check_file_exists_in_system(file.filename)
        if exists:
            logger.warning(f"XMind文件已存在于系统中: {file.filename}，位置: {existing_category}/{existing_date}")
            return jsonify({
                'success': False,
                'message': f'文件名称 "{file.filename}" 已存在于目录 "{existing_category}" 中'
            }), 400

        # 2. 检查转换后的Excel文件是否已存在于整个系统中
        exclename = rename_xmind_to_xlsx(file.filename)
        exists_excel, existing_category_excel, existing_date_excel = check_file_exists_in_system(exclename)
        if exists_excel:
            logger.warning(
                f"转换后的Excel文件已存在于系统中: {exclename}，位置: {existing_category_excel}/{existing_date_excel}")
            return jsonify({
                'success': False,
                'message': f'转换后的Excel文件 "{exclename}" 已存在于目录 "{existing_category_excel}" 中'
            }), 400

        # 获取当前日期，格式为 YYYY-MM-DD
        current_date = datetime.now().strftime("%Y-%m-%d")

        # 创建临时目录（按日期组织）
        temp_dir = os.path.join(UPLOAD_FOLDER, 'temp', current_date)
        os.makedirs(temp_dir, exist_ok=True)

        temp_path = os.path.join(temp_dir, file.filename)

        # 保存文件到临时目录
        file.save(temp_path)

        logger.info(f"XMind文件保存成功: {temp_path}")

        # 这里可以添加XMind文件的处理逻辑
        # 例如：解析XMind内容，提取信息等

        return jsonify({
            'success': True,
            'message': 'XMind文件上传成功',
            'file_path': temp_path
        })

    except Exception as e:
        logger.error("XMind文件上传-捕获异常！异常原因为：%s", e)
        return jsonify({'success': False, 'message': f'服务器错误: {str(e)}'}), 500
