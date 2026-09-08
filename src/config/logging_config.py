# logging_config.py
import logging
import logging.config
import os
import sys
from datetime import datetime
from pathlib import Path


class RequestNoiseFilter(logging.Filter):
    """过滤掉高频低价值请求日志，避免刷屏。"""

    DEFAULT_PATTERNS = (
        '"GET /static/',
        '"GET /favicon.ico',
        '"GET /robots.txt',
        '"OPTIONS /',
        '"GET /health',
        '"GET /ping',
    )

    def __init__(self, patterns=None):
        super(RequestNoiseFilter, self).__init__()
        self.patterns = tuple(patterns or self.DEFAULT_PATTERNS)

    def filter(self, record):
        try:
            if record.name != 'werkzeug':
                return True
            message = record.getMessage()
            for pattern in self.patterns:
                if pattern in message:
                    return False
            return True
        except Exception:
            return True


def _normalize_level(level, default=logging.INFO):
    if isinstance(level, int):
        return level
    text = str(level or '').strip().upper()
    if not text:
        return default
    return getattr(logging, text, default)


def _env_bool(name, default=False):
    raw = os.getenv(name)
    if raw is None:
        return bool(default)
    return str(raw).strip().lower() in ('1', 'true', 'yes', 'on')


def setup_logging(
        log_level=logging.INFO,
        log_dir='logs',
        console_output=False,
        file_output=True,
        console_level=None,
        file_level=None,
        werkzeug_level=None,
        suppress_werkzeug_noise=True,
        force_reconfigure=False,
):
    """配置项目日志系统。"""

    root_logger = logging.getLogger()
    already_initialized = bool(getattr(root_logger, '_super_test_logging_initialized', False))
    if already_initialized and not force_reconfigure:
        return root_logger

    resolved_log_level = _normalize_level(os.getenv('LOG_LEVEL', log_level), logging.INFO)
    resolved_console_level = _normalize_level(os.getenv('LOG_CONSOLE_LEVEL', console_level or resolved_log_level), resolved_log_level)
    resolved_file_level = _normalize_level(os.getenv('LOG_FILE_LEVEL', file_level or resolved_log_level), resolved_log_level)
    resolved_werkzeug_level = _normalize_level(os.getenv('WERKZEUG_LOG_LEVEL', werkzeug_level or logging.WARNING), logging.WARNING)

    resolved_console_output = _env_bool('LOG_CONSOLE', console_output)
    resolved_file_output = _env_bool('LOG_FILE', file_output)
    resolved_suppress_noise = _env_bool('SUPPRESS_WERKZEUG_NOISE', suppress_werkzeug_noise)

    # 创建日志目录
    log_path = Path(log_dir)
    log_path.mkdir(exist_ok=True)

    # 生成日志文件名（按日期）
    date_str = datetime.now().strftime('%Y%m%d')
    log_file = log_path / ('app_{}.log'.format(date_str))

    config = {
        'version': 1,
        'disable_existing_loggers': False,
        'filters': {
            'request_noise': {
                '()': 'config.logging_config.RequestNoiseFilter'
            }
        },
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
                'level': resolved_console_level,
                'formatter': 'standard',
                'stream': sys.stdout,
            },
            'file': {
                'class': 'logging.handlers.RotatingFileHandler',
                'level': resolved_file_level,
                'formatter': 'standard',
                'filename': str(log_file),
                'maxBytes': 10485760,
                'backupCount': 5,
                'encoding': 'utf-8',
            }
        },
        'loggers': {
            '': {
                'handlers': [],
                'level': resolved_log_level,
                'propagate': True,
            },
            'werkzeug': {
                'handlers': [],
                'level': resolved_werkzeug_level,
                'propagate': True,
            },
            'urllib3': {
                'handlers': [],
                'level': logging.WARNING,
                'propagate': True,
            },
            'requests': {
                'handlers': [],
                'level': logging.WARNING,
                'propagate': True,
            }
        }
    }

    if resolved_suppress_noise:
        config['handlers']['console']['filters'] = ['request_noise']
        config['handlers']['file']['filters'] = ['request_noise']

    handlers = []
    if resolved_console_output:
        handlers.append('console')
    if resolved_file_output:
        handlers.append('file')

    config['loggers']['']['handlers'] = handlers

    logging.config.dictConfig(config)
    logging.captureWarnings(True)

    root_logger = logging.getLogger()
    root_logger._super_test_logging_initialized = True
    root_logger.info(
        '日志初始化完成: level=%s, console=%s, file=%s, werkzeug=%s, suppress_noise=%s',
        logging.getLevelName(resolved_log_level),
        resolved_console_output,
        resolved_file_output,
        logging.getLevelName(resolved_werkzeug_level),
        resolved_suppress_noise,
    )

    return root_logger


def get_logger(name=None):
    """获取配置好的日志记录器。"""
    return logging.getLogger(name)
