import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'hard-to-guess-string')
    LOG_FILE = os.environ.get('LOG_FILE', '../robot/fangfa/app.log')
    TEST_RESULTS_DIR = os.environ.get('TEST_RESULTS_DIR', '/home/tdops/python/super_test_new/src/test_results')