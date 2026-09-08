import os
from config.runtime_paths import TEST_RESULTS_DIR


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'hard-to-guess-string')
    LOG_FILE = os.environ.get('LOG_FILE', '../robot/fangfa/app.log')
    TEST_RESULTS_DIR = os.environ.get('TEST_RESULTS_DIR', str(TEST_RESULTS_DIR))

    # 远程/生产服务器地址（前端硬编码地址统一替换值）
    REMOTE_HOST = os.environ.get('REMOTE_HOST', '127.0.0.1')
    REMOTE_PORT = os.environ.get('REMOTE_PORT', '5001')
    API_BASE_PATH = os.environ.get('SUPER_TEST_API_BASE_PATH', '/api')

    # Agent 生成脚本默认请求地址
    AGENT_BASE_URL = os.environ.get('SUPER_TEST_AGENT_BASE_URL', f'http://{REMOTE_HOST}:{REMOTE_PORT}')

    # Kafka / S3 地址统一配置
    KAFKA_BROKER = os.environ.get('SUPER_TEST_KAFKA_BROKER', '10.58.16.74:9192')
    KAFKA_TOPIC = os.environ.get('SUPER_TEST_KAFKA_TOPIC', 'zbx.tdm.data.clean')

    S3_URL = os.environ.get('SUPER_TEST_S3_URL', 'http://10.58.10.57:31275')
    S3_ACCESS_KEY_ID = os.environ.get('SUPER_TEST_S3_ACCESS_KEY_ID', 'R01o84cQ0kJZ3v4wSgLh')
    S3_SECRET_ACCESS_KEY = os.environ.get('SUPER_TEST_S3_SECRET_ACCESS_KEY', 'tAEQVvvuiJE9IsvWv8fjbz5A5G44dFslFh3U4Cxp')
    S3_BUCKET_NAME = os.environ.get('SUPER_TEST_S3_BUCKET_NAME', 'asiatrip')

    @property
    def REMOTE_API_BASE(self):
        return f'http://{self.REMOTE_HOST}:{self.REMOTE_PORT}{self.API_BASE_PATH}'
