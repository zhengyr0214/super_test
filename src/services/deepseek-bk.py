import requests
import json
import logging
from flask import Flask,request,jsonify
import re



# 创建日志记录器
logger = logging.getLogger(__name__)
# 设置日志级别
logger.setLevel(logging.DEBUG)
# 创建日志处理器（输出到控制台）
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.DEBUG)
# 创建日志处理器（输出到文件）
file_handler = logging.FileHandler('app.log')
file_handler.setLevel(logging.DEBUG)

# 设置日志格式
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s -[Thread:%(thread)d|%(threadName)s] - [%(pathname)s:%(lineno)d] - %(message)s')
console_handler.setFormatter(formatter)
file_handler.setFormatter(formatter)

# 将日志处理器添加到记录器
#logger.addHandler(console_handler)
logger.addHandler(file_handler)
logger.propagate = False


# DeepSeek API 的基本URL和API密钥
base_url = "https://api.deepseek.com/v1/chat/completions"  # 使用正确的聊天补全端点
api_key = "sk-30b411bab266427598e2cbf82e251b8e"  # 请务必替换为你的真实API密钥

# 定义请求头
headers = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

# 构建一个清晰的提示词（Prompt），描述你的测试需求
# 你需要将你的API参数信息转化为自然语言描述或结构化的文本，放在prompt中
# 2. 构建你的需求功能点提示词 (Prompt Engineering)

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

        ## 输出格式
        请生成一个表格，包含以下字段：
        - 每一行有四个字段，分别是：序号、案例标题、执行步骤、预期结果
        - 序号：自生成，从1开始，对每条案例进行排序，直到最后一条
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


msg = Promptcontent()

# 定义请求体（按照DeepSeek Chat Completions API的要求）
data = {
    "model": "deepseek-chat",  # 指定模型
    "messages": [
        {"role": "system", "content": "你是一个专业的软件测试助手，擅长生成结构良好、覆盖全面的测试用例。"},
        {"role": "user", "content": msg.promt}
    ],
    "temperature": 0.7,  # 控制生成结果的随机性，0.7左右适合创造性任务
    "max_tokens": 2000,  # 控制生成回复的最大长度，根据需要调整
    "stream": False  # 设置为True则使用流式输出，此处为非流式
}

# 注意：这里需要导入必要的模块
import requests
import json

def run_deepseek():
# 从请求获取数据（假设这是在Flask等Web框架中）
    request_data = request.get_json()
    print(request_data)
    message = request_data["message"]
    print(message)
    logger.debug("AI案例生成-开始处理")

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

        response = requests.post(base_url, headers=headers, data=json.dumps(request_data))
        print(response.json())

        # 检查响应状态码
        if response.status_code == 200:
            # 解析响应JSON
            response_json = response.json()
            # 提取模型生成的回复内容
            generated_content = response_json['choices'][0]['message']['content']
            print("Generated Test Cases:")
            print(generated_content)  # 这里将输出模型生成的测试用例文本

            # 返回生成的内容
            parse_table_to_excel(generated_content, filename="测试用例.xlsx")
            return jsonify({"response":"已基于您的会话内容生成了测试案例，请下载后查阅~"})
        else:
            # 打印错误信息
            print(f"Error: HTTP Status Code {response.status_code}")
            print(response.text)
            return f"Error: {response.status_code}"

    except requests.exceptions.RequestException as e:
        print(f"An error occurred during the request: {e}")
        return f"Request error: {e}"
    except KeyError as e:
        print(f"Unexpected response structure: {e}")
        return f"Response structure error: {e}"
    except Exception as e:
        print(f"Unexpected error: {e}")
        return f"Unexpected error: {e}"


import pandas as pd
import re
from openpyxl import Workbook
from openpyxl.styles import Font


def parse_table_to_excel(response_text, filename="测试用例.xlsx"):
    """
    将响应中的表格内容解析并写入 Excel 文件
    """
    try:
        # 使用正则表达式提取表格内容
        table_pattern = r'\|.*\|'
        table_lines = re.findall(table_pattern, response_text)

        if not table_lines:
            print("未找到表格内容")
            return False

        # 处理表格数据
        table_data = []
        for line in table_lines:
            # 分割单元格并清理数据
            cells = [cell.strip() for cell in line.split('|') if cell.strip()]
            if cells:  # 忽略空行
                table_data.append(cells)

        # 过滤掉分隔行（包含多个"------"的行）
        filtered_data = []
        for row in table_data:
            # 检查是否是分隔行（包含多个连续的"-"）
            is_separator = all('-' * 4 in cell for cell in row)  # 假设至少4个连续的"-"
            if not is_separator:
                filtered_data.append(row)

        # 检查是否有足够的数据
        if len(filtered_data) < 2:
            print("表格数据不完整")
            return False

        # 第一行是表头，其余是数据行
        headers = filtered_data[0]
        data_rows = filtered_data[1:]

        # 处理数据：去除<br>标签，替换为换行符
        processed_data = []
        for row in data_rows:
            processed_row = []
            for cell in row:
                # 替换<br>为换行符
                cleaned_cell = cell.replace('<br>', '\n')
                processed_row.append(cleaned_cell)
            processed_data.append(processed_row)

        # 创建 DataFrame
        df = pd.DataFrame(processed_data, columns=headers)

        # 使用 openpyxl 创建 Excel 文件，以便设置样式
        wb = Workbook()
        ws = wb.active
        ws.title = "测试用例"

        # 写入表头并设置加粗
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_idx, value=header)
            cell.font = Font(bold=True)

        # 写入数据行
        for row_idx, row_data in enumerate(processed_data, 2):
            for col_idx, cell_value in enumerate(row_data, 1):
                ws.cell(row=row_idx, column=col_idx, value=cell_value)

        # 自动调整列宽
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)  # 最大宽度限制为50
            ws.column_dimensions[column_letter].width = adjusted_width

        # 保存文件
        wb.save(filename)
        print(f"表格已成功写入文件: {filename}")
        return True

    except Exception as e:
        print(f"处理表格时出错: {e}")
        return False

# 使用示例
response_text = """基于您提供的"你好吗"功能描述，我将生成一组全面的测试用例。由于功能描述较为简单，我将假设这是一个问候或状态查询功能，并据此设计测试用例。"""

parse_table_to_excel(response_text, "super_test_new/src/file/ai_anliex/测试用例.xlsx")