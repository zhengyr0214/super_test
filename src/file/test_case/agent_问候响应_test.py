# -*- coding: utf-8 -*-
import requests
import unittest
import logging
from datetime import datetime

# 创建日志记录器
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# 创建日志处理器（输出到控制台）
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.DEBUG)

# 创建日志处理器（输出到文件）
file_handler = logging.FileHandler('greeting_test.log')
file_handler.setLevel(logging.DEBUG)

# 设置日志格式
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console_handler.setFormatter(formatter)
file_handler.setFormatter(formatter)

# 将日志处理器添加到记录器
logger.addHandler(console_handler)
logger.addHandler(file_handler)

# 接口地址（根据实际环境配置）
BASE_URL = "http://test.example.com/api/greeting"


class GreetingTest(unittest.TestCase):
    """问候响应接口回归测试"""

    def setUp(self):
        """测试前置准备"""
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        })
        logger.info("初始化测试会话")

    def tearDown(self):
        """测试后清理"""
        self.session.close()
        logger.info("关闭测试会话")

    def send_greeting_request(self, greeting_text):
        """发送问候请求的公共方法"""
        payload = {"message": greeting_text}
        start_time = datetime.now()
        try:
            response = self.session.post(BASE_URL, json=payload, timeout=10)
            elapsed_time = (datetime.now() - start_time).total_seconds()
            logger.info(f"请求问候语: {greeting_text}, 响应时间: {elapsed_time:.3f}秒")
            logger.info(f"响应状态码: {response.status_code}")
            logger.info(f"响应内容: {response.text}")
            return response, elapsed_time
        except requests.exceptions.RequestException as e:
            logger.error(f"请求异常: {str(e)}")
            raise

    def test_common_greeting_ni_hao(self):
        """验证常见问候语'你好'的响应"""
        logger.info("开始测试: 问候语'你好'")
        response, elapsed_time = self.send_greeting_request("你好")
        self.assertEqual(response.status_code, 200, "接口返回状态码应为200")
        response_data = response.json()
        self.assertIn("你好", response_data.get("reply", ""), "响应应包含'你好'")
        self.assertLess(elapsed_time, 5, "响应时间应小于5秒")
        logger.info("测试通过: 问候语'你好'")

    def test_greeting_nin_hao(self):
        """验证问候语'您好'的响应"""
        logger.info("开始测试: 问候语'您好'")
        response, _ = self.send_greeting_request("您好")
        self.assertEqual(response.status_code, 200, "接口返回状态码应为200")
        response_data = response.json()
        self.assertIn("您好", response_data.get("reply", ""), "响应应包含'您好'")
        logger.info("测试通过: 问候语'您好'")

    def test_greeting_zao_shang_hao(self):
        """验证问候语'早上好'的响应"""
        logger.info("开始测试: 问候语'早上好'")
        response, _ = self.send_greeting_request("早上好")
        self.assertEqual(response.status_code, 200, "接口返回状态码应为200")
        response_data = response.json()
        self.assertIn("早上好", response_data.get("reply", ""), "响应应包含'早上好'")
        logger.info("测试通过: 问候语'早上好'")

    def test_greeting_xia_wu_hao(self):
        """验证问候语'下午好'的响应"""
        logger.info("开始测试: 问候语'下午好'")
        response, _ = self.send_greeting_request("下午好")
        self.assertEqual(response.status_code, 200, "接口返回状态码应为200")
        response_data = response.json()
        self.assertIn("下午好", response_data.get("reply", ""), "响应应包含'下午好'")
        logger.info("测试通过: 问候语'下午好'")

    def test_greeting_wan_shang_hao(self):
        """验证问候语'晚上好'的响应"""
        logger.info("开始测试: 问候语'晚上好'")
        response, _ = self.send_greeting_request("晚上好")
        self.assertEqual(response.status_code, 200, "接口返回状态码应为200")
        response_data = response.json()
        self.assertIn("晚上好", response_data.get("reply", ""), "响应应包含'晚上好'")
        logger.info("测试通过: 问候语'晚上好'")

    def test_greeting_hai(self):
        """验证问候语'嗨'的响应"""
        logger.info("开始测试: 问候语'嗨'")
        response, _ = self.send_greeting_request("嗨")
        self.assertEqual(response.status_code, 200, "接口返回状态码应为200")
        response_data = response.json()
        self.assertIn("嗨", response_data.get("reply", ""), "响应应包含'嗨'")
        logger.info("测试通过: 问候语'嗨'")

    def test_greeting_ha_lou(self):
        """验证问候语'哈喽'的响应"""
        logger.info("开始测试: 问候语'哈喽'")
        response, _ = self.send_greeting_request("哈喽")
        self.assertEqual(response.status_code, 200, "接口返回状态码应为200")
        response_data = response.json()
        self.assertIn("哈喽", response_data.get("reply", ""), "响应应包含'哈喽'")
        logger.info("测试通过: 问候语'哈喽'")

    def test_greeting_hello(self):
        """验证问候语'hello'的响应"""
        logger.info("开始测试: 问候语'hello'")
        response, _ = self.send_greeting_request("hello")
        self.assertEqual(response.status_code, 200, "接口返回状态码应为200")
        response_data = response.json()
        self.assertIn("Hello", response_data.get("reply", ""), "响应应包含'Hello'")
        logger.info("测试通过: 问候语'hello'")

    def test_greeting_hi(self):
        """验证问候语'hi'的响应"""
        logger.info("开始测试: 问候语'hi'")
        response, _ = self.send_greeting_request("hi")
        self.assertEqual(response.status_code, 200, "接口返回状态码应为200")
        response_data = response.json()
        self.assertIn("Hi", response_data.get("reply", ""), "响应应包含'Hi'")
        logger.info("测试通过: 问候语'hi'")

    def test_greeting_with_punctuation(self):
        """验证带标点的问候语'你好！'的响应"""
        logger.info("开始测试: 带标点的问候语'你好！'")
        response, _ = self.send_greeting_request("你好！")
        self.assertEqual(response.status_code, 200, "接口返回状态码应为200")
        response_data = response.json()
        self.assertIn("你好", response_data.get("reply", ""), "响应应包含'你好'")
        logger.info("测试通过: 带标点的问候语'你好！'")


def run_greeting_test():
    """运行问候响应接口回归测试"""
    logger.info("=" * 60)
    logger.info("开始执行问候响应接口回归测试")
    logger.info("=" * 60)

    suite = unittest.TestLoader().loadTestsFromTestCase(GreetingTest)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    if result.wasSuccessful():
        logger.info("所有测试用例执行成功")
        print("测试通过")
        return True
    else:
        logger.error(f"测试失败，失败用例数: {len(result.failures)}，错误数: {len(result.errors)}")
        print("测试失败")
        return False


if __name__ == "__main__":
    run_greeting_test()
