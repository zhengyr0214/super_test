from flask import Flask, request, jsonify, session, current_app
from datetime import datetime, timedelta
import logging
from functools import wraps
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



# 配置信息
CONFIG = {
    'DEFAULT_USERNAME': 'admin',
    'DEFAULT_PASSWORD': 'admin123',
    'SESSION_TIMEOUT': 2 * 60 * 60,  # 2小时（秒）
    'LOG_FILE': 'auth.log'
}




def log_auth_attempt(username, success, ip_address, error_type=None):
    """记录认证尝试"""
    status = '成功' if success else '失败'
    error_info = f" - 错误类型: {error_type}" if error_type else ""
    log_message = f"用户认证{status} - 用户名: {username} - IP: {ip_address}{error_info}"
    logging.info(log_message)


def require_login(f):
    """登录验证装饰器"""

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return jsonify({'success': False, 'message': '未登录'}), 401

        # 检查会话是否过期
        if 'login_time' in session:
            login_time = datetime.fromisoformat(session['login_time'])
            if datetime.now() - login_time > timedelta(seconds=CONFIG['SESSION_TIMEOUT']):
                session.clear()
                return jsonify({'success': False, 'message': '登录已过期'}), 401

        return f(*args, **kwargs)

    return decorated_function


def get_client_ip():
    """获取客户端IP地址"""
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0]
    elif request.headers.get('X-Real-IP'):
        return request.headers.get('X-Real-IP')
    else:
        return request.remote_addr


def houtai_login():
    logger.info("后台登录-开始处理")
    try:
        data = request.get_json()
        logger.debug("后台登录-获取入参：%s", data)
        username = data.get('username', '').strip()
        password = data.get('password', '').strip()
        client_ip = get_client_ip()

        # 验证用户名和密码
        if not username or not password:
            log_auth_attempt(username, False, client_ip, '用户名或密码为空')
            return jsonify({'success': False, 'message': '用户名和密码不能为空'}), 400

        # 检查默认凭证（在实际应用中应该查询数据库）
        if username == CONFIG['DEFAULT_USERNAME'] and password == CONFIG['DEFAULT_PASSWORD']:
            # 登录成功
            session['username'] = username
            session['login_time'] = datetime.now().isoformat()
            session['login_ip'] = client_ip
            session.permanent = True
            current_app.permanent_session_lifetime = timedelta(seconds=CONFIG['SESSION_TIMEOUT'])

            log_auth_attempt(username, True, client_ip)
            response = jsonify({
                'success': True,
                'message': '登录成功',
                'username': username
            })
            logger.info("后台登录-处理完成！响应内容如下：%s",response)
            return response
        else:
            # 登录失败
            error_type = '密码错误' if username == CONFIG['DEFAULT_USERNAME'] else '用户名错误'
            log_auth_attempt(username, False, client_ip, error_type)
            response = jsonify({
                'success': False,
                'message': error_type
            }), 401
            logger.warning("后台登录-处理异常！响应内容如下：%s", response)
            return response


    except Exception as e:
        logger.error("后台登录-捕获异常！异常原因为：%s", e)
        return "程序出错了！"



def houtai_logout():
    logger.info("后台登出-开始处理")
    try:
        username = session.get('username')
        client_ip = get_client_ip()
        session.clear()
        response = jsonify({'success': True, 'message': '登出成功'})
        logger.info("后台登出-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("后台登录-捕获异常！异常原因为：%s", e)
        return "程序出错了！"



def houtai_check_session():
    logger.info("后台检查会话状态-开始处理")
    try:
        response = jsonify({
            'success': True,
            'username': session.get('username'),
            'login_time': session.get('login_time'),
            'login_ip': session.get('login_ip')
        })
        logger.info("后台检查会话状态-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("后台登录-捕获异常！异常原因为：%s", e)
        return "程序出错了！"



def houtai_update_config():
    logger.info("后台更新配置-开始处理")
    try:
        data = request.get_json()
        # 这里可以添加权限验证
        if 'username' in data:
            CONFIG['DEFAULT_USERNAME'] = data['username']
        if 'password' in data:
            CONFIG['DEFAULT_PASSWORD'] = data['password']
        if 'session_timeout' in data:
            CONFIG['SESSION_TIMEOUT'] = data['session_timeout']
        response = jsonify({'success': True, 'message': '配置更新成功'})
        logger.info("后台更新配置-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("后台登录-捕获异常！异常原因为：%s", e)
        return "程序出错了！"



def houtai_get_auth_logs():
    logger.info("后台登录日志-开始处理")
    try:
        with open(CONFIG['LOG_FILE'], 'r', encoding='utf-8') as f:
            logs = f.readlines()[-100:]  # 获取最后100条日志
        response = jsonify({'success': True, 'logs': logs})
        logger.info("后台登录日志-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("后台登录日志-捕获异常！异常原因为：%s", e)
        return "程序出错了！"

