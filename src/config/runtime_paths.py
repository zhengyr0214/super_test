import os
from pathlib import Path


# 说明：
# - 优先使用环境变量（上线时可直接改环境变量，不改代码）
# - 未配置时回退到项目内默认目录

PROJECT_ROOT = Path(os.environ.get('SUPER_TEST_ROOT') or Path(__file__).resolve().parents[2])
SRC_ROOT = PROJECT_ROOT / 'src'

FILE_DIR = Path(os.environ.get('SUPER_TEST_FILE_DIR') or (SRC_ROOT / 'file'))
NAOTU_DIR = Path(os.environ.get('SUPER_TEST_NAOTU_DIR') or (SRC_ROOT / 'naotu-file'))
TEST_TOOL_DATA_DIR = Path(os.environ.get('SUPER_TEST_TEST_TOOL_DATA_DIR') or (SRC_ROOT / 'test_tool_data'))
SENDKAFKA_DIR = Path(os.environ.get('SUPER_TEST_SENDKAFKA_DIR') or (SRC_ROOT / 'sendkafka'))
TEST_RESULTS_DIR = Path(os.environ.get('TEST_RESULTS_DIR') or (SRC_ROOT / 'test_results'))
MOCK_TEXT_DIR = Path(os.environ.get('SUPER_TEST_MOCK_TEXT_DIR') or (SRC_ROOT / 'mock_text'))

UPLOADS_DIR = FILE_DIR / 'uploads'
TEST_REPORTS_DIR = FILE_DIR / 'test_reports'

BUGS_FILE = FILE_DIR / 'bugs.json'
VERSIONS_FILE = FILE_DIR / 'versions.txt'
REQUIREMENTS_FILE = FILE_DIR / 'requirements.txt'
BANKS_FILE = FILE_DIR / 'banks.txt'
WORD_FILE = FILE_DIR / 'word.txt'
PLAN_FILE = FILE_DIR / 'plan.txt'
RENYUAN_FILE = FILE_DIR / 'renyuan.txt'

PHONE_DIR = FILE_DIR / 'phone'
PHONE_LIST_FILE = PHONE_DIR / 'list.txt'
PHONE_FOLDERS_FILE = PHONE_DIR / 'folders.json'

SENDKAFKA_UPLOAD_DIR = SENDKAFKA_DIR / 'file-S3'
KAFKA_SEND_RESULT_FILE = TEST_RESULTS_DIR / 'kafkasend.json'
AB_COMPARE_DEFAULT_SAMPLE_ROOT = Path(
    os.environ.get('SUPER_TEST_AB_COMPARE_SAMPLE_ROOT') or (Path.home() / 'Desktop' / '文件比对')
)

NSRMC_MAP_FILE = MOCK_TEXT_DIR / 'nsrmc_map.json'


def ensure_runtime_dirs():
    for directory in [
        FILE_DIR,
        NAOTU_DIR,
        TEST_TOOL_DATA_DIR,
        TEST_RESULTS_DIR,
        MOCK_TEXT_DIR,
        UPLOADS_DIR,
        TEST_REPORTS_DIR,
        PHONE_DIR,
        SENDKAFKA_UPLOAD_DIR,
    ]:
        directory.mkdir(parents=True, exist_ok=True)


ensure_runtime_dirs()

