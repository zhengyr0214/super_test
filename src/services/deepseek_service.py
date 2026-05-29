import requests
import json
import logging
from flask import Flask, request, jsonify, send_file,render_template
import re
import os
import uuid
from werkzeug.utils import secure_filename
import datetime
import base64
import requests
import json
import pandas as pd
import re
from openpyxl import Workbook
from openpyxl.styles import Font

from config.logging_config import setup_logging

# 在程序最开始配置日志
setup_logging(
    log_level=logging.DEBUG,
    log_dir="logs",
    console_output=True,
    file_output=True
)

logger = logging.getLogger(__name__)


app = Flask(__name__)

# 配置上传文件夹
UPLOAD_FOLDER = 'file/ai_anliex'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


# DeepSeek API 的基本URL和API密钥
base_url = "https://api.deepseek.com/v1/chat/completions"  # 使用正确的聊天补全端点
api_key = "sk-30b411bab266427598e2cbf82e251b8e"  # 请务必替换为你的真实API密钥




# ---------- 本地资源路径 ----------
QR_IMAGE_PATH    = "static/default_qr.png"        # 本地二维码
DEFAULT_QR_URL   = "https://your-default-url.com"            # 默认二维码内容（兜底）
USER_AVATAR_PATH = "static/user_avatar.png"                  # 用户头像
BOT_AVATAR_PATH  = "static/bot_avatar.png"                   # 机器人头像



def get_qr_image():
    logger.debug("获取二维码图片-开始处理")
    try:
        with open(QR_IMAGE_PATH, "rb") as f:  # 以二进制读取模式打开文件
            b64 = base64.b64encode(f.read()).decode()  # 将文件内容转换为base64编码
            logger.debug("获取二维码图片-处理完成！")
            return f"data:image/png;base64,{b64}"  # 返回Data URI格式
    except Exception as e:
        logger.error("获取二维码图片-捕获异常！异常原因为：%s",e)
        return "程序出错了！"


def get_avatar_image(avatar_path):
    logger.debug("获取头像图片-开始处理")
    try:
        with open(avatar_path, "rb") as f:  # 以二进制读取模式打开文件
            b64 = base64.b64encode(f.read()).decode()  # 转换为base64编码
            logger.debug("获取头像图片-处理完成！")
            return f"data:image/png;base64,{b64}"  # 返回Data URI格式
    except Exception as e:
        logger.error("获取头像图片-捕获异常！异常原因为：%s",e)
        return "程序出错了！"


def aids_index():
    logger.info("获取AI案例页面及图片-开始处理")
    try:
        qr_image = get_qr_image() #调用二维码方法
        user_avatar = get_avatar_image(USER_AVATAR_PATH) #调用用户头像方法
        bot_avatar = get_avatar_image(BOT_AVATAR_PATH) #调用机器人头像方法
        response = render_template(
            "deepseek.html",
            qr_image=qr_image,  # 传递二维码图片
            user_avatar=user_avatar,  # 传递用户头像
            bot_avatar=bot_avatar  # 传递机器人头像
        )
        return response
    except Exception as e:
        logger.error("获取AI案例页面及图片-捕获异常！异常原因为：%s",e)
        return "程序出错了！"


class Promptcontent:
    def __init__(self, custom_prompt=None):
        self.promt = """
        你是一名专业的软件测试工程师。请根据以下API信息，生成一组全面且结构清晰的测试用例。

        ## 功能信息
        - 功能描述: 江苏地区认证授权功能，包含输入项有纳税人识别号、身份证号码、手机号码、验证码。

        ## 测试要求
        - 覆盖正常成功场景。
        - 覆盖边界值测试（如果有涉及到长度限制等条件时，比如11位手机号、18位纳税人识别号之类的需要设计边界值）。
        - 覆盖异常场景：缺失必填参数、参数类型错误、数值越界、枚举值非法、时间戳格式错误等。
        - 覆盖业务逻辑：如授权成功、授权失败提示等。
        - 覆盖测试流程：冒烟测试、功能测试、回归测试（如果有说明需要回归的内容时才需要有回归测试）

        ## 输出格式
        请生成一个表格，包含以下字段：
        - 每一行有四个字段，分别是：序号、案例标题、执行步骤、预期结果
        - 序号：自生成，从1开始，对每条案例进行排序，直到最后一条
        - 测试流程：分为冒烟测试、功能测试、回归测试等。
        - 案例标题: 根据功能生成的案例描述
        - 执行步骤: 要执行该案例中间需要什么步骤，例如1.打开页面 2.点击【确认】按钮
        - 预期结果： 执行案例后期望得到的结果，代表该案例通过的标志
        """
        if custom_prompt is not None:
            # 使用正则表达式替换功能描述内容
            self.promt = re.sub(
                r'- 功能描述: .*',
                f'- 功能描述: {custom_prompt}',
                self.promt
            )




def run_deepseek():
    # 定义请求头
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    logger.info("AI案例生成-开始处理")
    # 从请求获取数据（假设这是在Flask等Web框架中）
    request_data = request.get_json()
    message = request_data["message"]
    sendds = Promptcontent(custom_prompt=message)
    try:
        # 发送POST请求到DeepSeek API
        # 修正：应该发送 data 字典，而不是 sendds 对象
        request_data = {
            "model": "deepseek-chat",
            "messages": [
                {"role": "system", "content": "你是一个专业的软件测试助手，擅长生成结构良好、覆盖全面的测试用例。"},
                {"role": "user", "content": sendds.promt}
            ],
            "temperature": 0.7,
            "max_tokens": 2000,
            "stream": False
        }
        logger.info("AI案例生成-请求参数：%s",request_data)
        response = requests.post(base_url, headers=headers, data=json.dumps(request_data))

        # 检查响应状态码
        if response.status_code == 200:
            # 解析响应JSON
            response_json = response.json()
            # 提取模型生成的回复内容
            generated_content = response_json['choices'][0]['message']['content']

            # 生成基于时间的文件名
            current_time = datetime.datetime.now().strftime("%Y%m%d%H%M%S")
            filename = f"AI生成测试案例_{current_time}.xlsx"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)

            # 返回生成的内容和文件信息
            success = parse_table_to_excel(generated_content, filepath=filepath)
            logger.debug("AI案例生成-响应内容：%s", generated_content)

            if success:
                response = jsonify({
                    "response": "已基于您的描述生成专属测试案例，请下载后查阅~",
                    "file_info": {
                        "filename": filename,
                        "download_url": f"/api/download/{filename}"
                    }
                })
                return response
            else:
                return "程序出错了！"
        else:
            # 打印错误信息
            logger.warning("AI案例生成-分支异常！异常原因为：%s", response.text)
            return "程序出错了！"
    except Exception as e:
        logger.error("AI案例生成-捕获异常！异常原因为：%s", e)
        return "程序出错了！"





def parse_table_to_excel(response_text, filepath="AI生成测试案例.xlsx"):
    logger.debug("AI案例excel生成-开始处理")
    try:
        # 1. 提取所有表格行（以 | 开头和结尾的行）
        lines = response_text.splitlines()
        table_rows = []
        for line in lines:
            line = line.strip()
            if line.startswith('|') and line.endswith('|'):
                # 分割单元格，保留空值（因为空单元格可能代表缺失）
                cells = [cell.strip() for cell in line.split('|')[1:-1]]
                table_rows.append(cells)

        if len(table_rows) < 2:
            logger.error("表格行数不足，至少需要表头+数据")
            return "程序出错了！"

        # 2. 识别分隔行（第二行，通常包含 --- 或 :---:）
        #    标准 Markdown 表格：第一行表头，第二行分隔符，之后是数据
        #    如果第二行全是 --- 或 :---: 模式，则认为是分隔行，应移除
        def is_separator_row(row):
            # 检查每个单元格是否主要由短横线、冒号组成
            for cell in row:
                if not re.fullmatch(r':?-+:?', cell):
                    return False
            return True

        if len(table_rows) >= 2 and is_separator_row(table_rows[1]):
            headers = table_rows[0]          # 第一行作为表头
            data_rows = table_rows[2:]       # 第三行开始是数据
        else:
            # 如果没有分隔行，则假定第一行是表头，后续都是数据
            headers = table_rows[0]
            data_rows = table_rows[1:]

        if not headers or not data_rows:
            logger.error("表头或数据行为空")
            return "程序出错了！"

        # 3. 处理列数不一致问题：统一使用表头的列数
        expected_cols = len(headers)
        # 对每一行数据，如果列数不足则补空字符串，超出则截断
        normalized_data = []
        for row in data_rows:
            if len(row) < expected_cols:
                row += [''] * (expected_cols - len(row))
            elif len(row) > expected_cols:
                row = row[:expected_cols]
            normalized_data.append(row)

        # 4. 创建 Excel 并写入数据
        wb = Workbook()
        ws = wb.active
        ws.title = "AI生成测试案例"

        # 写入表头（加粗）
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_idx, value=header)
            cell.font = Font(bold=True)

        # 写入数据行
        for row_idx, row_data in enumerate(normalized_data, 2):
            for col_idx, cell_value in enumerate(row_data, 1):
                # 替换 <br> 为换行符
                if isinstance(cell_value, str):
                    cell_value = cell_value.replace('<br>', '\n')
                ws.cell(row=row_idx, column=col_idx, value=cell_value)

        # 自动调整列宽
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if cell.value and len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width

        wb.save(filepath)
        logger.debug("AI案例excel生成-处理完成！")
        return True

    except Exception as e:
        logger.error("AI案例excel生成-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def download_file(filename):
    logger.info("AI案例excel下载-开始处理")
    try:
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        response = send_file(filepath, as_attachment=True, download_name=filename)
        logger.info("AI案例excel生成-处理完成！响应内容如下：%s",response)
        return response
    except Exception as e:
        logger.error("AI案例excel下载-捕获异常！异常原因为：%s", e)
        return "程序出错了！"

