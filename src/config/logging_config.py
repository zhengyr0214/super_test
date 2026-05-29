# logging_config.py
import logging
import logging.config
import os
import sys
from datetime import datetime
from pathlib import Path


def setup_logging(
        log_level=logging.INFO,
        log_dir="logs",
        console_output=False,
        file_output=True
):
    """
    配置项目日志系统

    Args:
        log_level: 日志级别
        log_dir: 日志目录
        console_output: 是否输出到控制台
        file_output: 是否输出到文件
    """
    # 创建日志目录
    log_path = Path(log_dir)
    log_path.mkdir(exist_ok=True)

    # 生成日志文件名（按日期）
    date_str = datetime.now().strftime("%Y%m%d")
    log_file = log_path / f"app_{date_str}.log"

    # 日志配置字典
    config = {
        'version': 1,
        'disable_existing_loggers': False,
        'formatters': {
            'standard': {
                'format': '%(asctime)s - %(name)s - %(levelname)s - [Thread:%(thread)d|%(threadName)s] - [%(pathname)s:%(lineno)d] - %(message)s'
            },
            'simple': {
                'format': '%(levelname)s - %(message)s'
            }
        },
        'handlers': {
            'console': {
                'class': 'logging.StreamHandler',
                'level': log_level,
                'formatter': 'standard',
                'stream': sys.stdout
            },
            'file': {
                'class': 'logging.handlers.RotatingFileHandler',
                'level': logging.DEBUG,  # 文件记录更详细的日志
                'formatter': 'standard',
                'filename': str(log_file),
                'maxBytes': 10485760,  # 10MB
                'backupCount': 5,
                'encoding': 'utf-8'
            }
        },
        'loggers': {
            '': {  # 根日志记录器
                'handlers': [],
                'level': logging.DEBUG,
                'propagate': True
            }
        }
    }

    # 根据参数添加处理器
    handlers = []
    if console_output:
        handlers.append('console')
    if file_output:
        handlers.append('file')

    config['loggers']['']['handlers'] = handlers

    # 应用配置
    logging.config.dictConfig(config)

    # 返回根日志记录器
    return logging.getLogger()


def get_logger(name=None):
    """
    获取配置好的日志记录器
    在 setup_logging 被调用后使用
    """
    return logging.getLogger(name)

# 可选：创建默认配置的日志记录器
# default_logger = get_logger(__name__)