import logging
import os
from config.config import Config

# 确保日志目录存在
log_dir = os.path.dirname(Config.LOG_FILE)
if log_dir:  # 确保路径不是空字符串
    os.makedirs(log_dir, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(Config.LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)