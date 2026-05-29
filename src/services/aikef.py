# ===========================================================
#  app.txt.py  ——  流式版 Coze 后端示例（逐行中文注释）
# ===========================================================
from flask import Flask, render_template, request, Response  # Flask 核心组件
import requests  # 发起 HTTP 请求
import json  # 解析 JSON
import base64  # Base64 编解码
from io import StringIO  # 字符串IO操作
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

API_URL = "https://api.coze.cn/v3/chat"  # Coze 聊天接口
API_TOKEN = "pat_Hjf37YLMnsicTkTyH3e2ReJbq8znrZyOnpzf4nEoH8M84wLNlHHr2QPNfbyoOWr0"  # API认证令牌
BOT_ID = "7482707078822592550"  # 机器人唯一标识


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


def aikef_index():
    logger.info("获取AI客服页面及图片-开始处理")
    try:
        qr_image = get_qr_image() #调用二维码方法
        user_avatar = get_avatar_image(USER_AVATAR_PATH) #调用用户头像方法
        bot_avatar = get_avatar_image(BOT_AVATAR_PATH) #调用机器人头像方法
        response = render_template(
            template_name_or_list="ai.html",
            qr_image=qr_image,  # 传递二维码图片
            user_avatar=user_avatar,  # 传递用户头像
            bot_avatar=bot_avatar  # 传递机器人头像
        )
        logger.info("获取AI客服页面及图片-处理完成！响应报文如下：%s",response)
        return response
    except Exception as e:
        logger.error("获取AI客服页面及图片-捕获异常！异常原因为：%s",e)
        return "程序出错了！"



def run_aichat():
    logger.info("AI对话-开始处理")
    question = request.json.get("message", "")  # 获取前端发送的消息内容

    # 构造发送给 Coze 的 payload
    payload = {
        "bot_id": BOT_ID,  # 机器人唯一标识
        "user_id": "user_123",  # 用户唯一标识（硬编码，建议改为动态）
        "stream": True,  # 启用流式返回
        "auto_save_history": True,  # 自动保存对话历史
        "additional_messages": [
            {"role": "user",  # 用户角色
             "content": question,  # 用户问题
             "content_type": "text"}  # 内容类型为文本
        ]
    }

    # 内嵌生成器：逐行读取 Coze 流，逐字符推送给前端
    def generate():
        HEADERS = {  # 请求头
            "Authorization": f"Bearer {API_TOKEN}",
            "Content-Type": "application/json"
        }
        buf = StringIO()  # 1. 收集所有文本的缓冲区

        # 发起 POST 请求，开启流式读取
        resp = requests.post(API_URL, json=payload, headers=HEADERS, stream=True)

        # 按换行符逐行读取返回内容
        for raw_line in resp.iter_lines(delimiter=b'\n'):
            # 空行直接跳过
            if not raw_line:
                continue

            # 把字节解码成 UTF-8 字符串并去掉首尾空白
            line = raw_line.decode('utf-8').strip()

            # 只处理以 "data:" 开头的 SSE 行
            if not line.startswith("data:"):
                continue

            # 去掉前缀 "data:" 并再次去除空白
            line = line[5:].strip()

            # 流结束标志
            if line == "[DONE]":
                yield "data: [DONE]\n\n"  # 发送流结束信号
                break  # 2. 流结束，跳出循环

            try:
                # 解析 JSON 内容
                outer = json.loads(line)

                # 初始化待推送文本
                text = ""

                # 如果是增量答案事件
                if outer.get("type") == "answer" and 'created_at' in outer:
                    text = outer.get("content") or ""  # 获取回答内容

                # 如果是知识召回事件
                elif outer.get("msg_type") == "knowledge_recall":
                    inner = json.loads(outer.get("data", "{}"))  # 解析内部数据
                    for chunk in inner.get("chunks", []):  # 遍历知识块
                        text += chunk.get("slice", "")  # 拼接知识片段

                # 如果是时间胶囊召回事件
                elif outer.get("msg_type") == "time_capsule_recall":
                    inner = json.loads(outer.get("data", "{}"))  # 解析内部数据
                    text = inner.get("wraped_text", "")  # 获取封装文本

                # 累积到同一个 buf
                buf.write(text)  # 将文本写入缓冲区

                # 将最终文本按 Unicode 字符一次性推送
                yield f"data: {json.dumps({'content': text}, ensure_ascii=False)}\n\n"

            except Exception as e:  # 建议捕获具体异常类型
                # 解析异常时静默跳过（建议记录日志）
                logger.error("AI对话-捕获异常！异常原因为：%s",e)
                continue
                return "程序出错了！"

    # 返回 Flask 流式响应对象
    response = Response(generate(), mimetype="text/event-stream")
    logger.info("AI对话-处理完成！响应报文如下：%s",response)
    return response