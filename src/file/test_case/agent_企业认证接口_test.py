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
file_handler = logging.FileHandler('enterprise_auth_test.log')
file_handler.setLevel(logging.DEBUG)

# 设置日志格式
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console_handler.setFormatter(formatter)
file_handler.setFormatter(formatter)

# 将日志处理器添加到记录器
logger.addHandler(console_handler)
logger.addHandler(file_handler)

# 接口地址（根据实际环境配置）
BASE_URL = "http://test.example.com/api/enterprise/auth"


class EnterpriseAuthTest(unittest.TestCase):
    """企业认证接口回归测试"""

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

    def send_request(self, endpoint, payload=None, method="POST"):
        """发送请求的公共方法"""
        url = f"{BASE_URL}/{endpoint}"
        start_time = datetime.now()
        try:
            if method == "POST":
                response = self.session.post(url, json=payload, timeout=10)
            elif method == "GET":
                response = self.session.get(url, params=payload, timeout=10)
            else:
                raise ValueError(f"不支持的请求方法: {method}")
            elapsed_time = (datetime.now() - start_time).total_seconds()
            logger.info(f"请求接口: {endpoint}, 请求参数: {payload}, 响应时间: {elapsed_time:.3f}秒")
            logger.info(f"响应状态码: {response.status_code}")
            logger.info(f"响应内容: {response.text}")
            return response, elapsed_time
        except requests.exceptions.RequestException as e:
            logger.error(f"请求异常: {str(e)}")
            raise

    def test_scan_auth_submit_success(self):
        """冒烟测试-扫码认证提交正常流程"""
        logger.info("开始测试: 扫码认证提交正常流程")
        payload = {
            "enterprise_name": "测试科技有限公司",
            "credit_code": "91330100MA27XWJX0A",
            "legal_person_name": "张三",
            "legal_person_id": "330102199001011234",
            "phone": "13812345678"
        }
        response, _ = self.send_request("scan/submit", payload)
        self.assertEqual(response.status_code, 200, "扫码认证提交接口返回状态码应为200")
        self.assertIn("success", response.json().get("status", ""), "响应状态应为success")
        logger.info("冒烟测试通过")

    def test_scan_auth_submit_functional(self):
        """功能测试-扫码认证提交正常成功场景"""
        logger.info("开始测试: 扫码认证提交正常成功场景")
        payload = {
            "enterprise_name": "测试科技有限公司",
            "credit_code": "91330100MA27XWJX0A",
            "legal_person_name": "张三",
            "legal_person_id": "330102199001011234",
            "phone": "13812345678"
        }
        response, _ = self.send_request("scan/submit", payload)
        self.assertEqual(response.status_code, 200, "扫码认证提交接口返回状态码应为200")
        data = response.json()
        self.assertEqual(data.get("code"), 0, "业务码应为0")
        self.assertIsNotNone(data.get("data"), "响应数据不应为空")
        logger.info("功能测试通过")

    def test_scan_auth_submit_regression(self):
        """回归测试-扫码认证提交回归验证"""
        logger.info("开始测试: 扫码认证提交回归验证")
        # 回归测试覆盖场景4、7、10
        test_cases = [
            {"enterprise_name": "回归测试企业A", "credit_code": "91330100MA27XWJX0B", "legal_person_name": "李四", "legal_person_id": "330102199002022345", "phone": "13912345678"},
            {"enterprise_name": "回归测试企业B", "credit_code": "91330100MA27XWJX0C", "legal_person_name": "王五", "legal_person_id": "330102199003033456", "phone": "13712345678"},
            {"enterprise_name": "回归测试企业C", "credit_code": "91330100MA27XWJX0D", "legal_person_name": "赵六", "legal_person_id": "330102199004044567", "phone": "13612345678"}
        ]
        for i, payload in enumerate(test_cases, 1):
            logger.info(f"回归测试第{i}组数据")
            response, _ = self.send_request("scan/submit", payload)
            self.assertEqual(response.status_code, 200, f"第{i}组扫码认证提交接口返回状态码应为200")
            self.assertIn("success", response.json().get("status", ""), f"第{i}组响应状态应为success")
        logger.info("回归测试通过")

    def test_scan_auth_submit_scene4(self):
        """扫码认证提交-场景4"""
        logger.info("开始测试: 扫码认证提交场景4")
        payload = {
            "enterprise_name": "场景4测试企业",
            "credit_code": "91330100MA27XWJX0E",
            "legal_person_name": "孙七",
            "legal_person_id": "330102199005055678",
            "phone": "13512345678"
        }
        response, _ = self.send_request("scan/submit", payload)
        self.assertEqual(response.status_code, 200, "扫码认证提交接口返回状态码应为200")
        data = response.json()
        self.assertEqual(data.get("code"), 0, "业务码应为0")
        self.assertIsNotNone(data.get("data"), "响应数据不应为空")
        logger.info("场景4测试通过")

    def test_sms_code_send_verify_scene5(self):
        """短信验证码发送与校验-场景5"""
        logger.info("开始测试: 短信验证码发送与校验场景5")
        # 发送短信验证码
        send_payload = {"phone": "13812345678", "scene": "enterprise_auth"}
        response, _ = self.send_request("sms/send", send_payload)
        self.assertEqual(response.status_code, 200, "短信验证码发送接口返回状态码应为200")
        data = response.json()
        self.assertEqual(data.get("code"), 0, "短信验证码发送业务码应为0")
        sms_code = data.get("data", {}).get("code", "123456")
        # 校验短信验证码
        verify_payload = {"phone": "13812345678", "code": sms_code, "scene": "enterprise_auth"}
        response, _ = self.send_request("sms/verify", verify_payload)
        self.assertEqual(response.status_code, 200, "短信验证码校验接口返回状态码应为200")
        self.assertEqual(response.json().get("code"), 0, "短信验证码校验业务码应为0")
        logger.info("场景5测试通过")

    def test_auth_result_query_scene6(self):
        """认证结果查询-场景6"""
        logger.info("开始测试: 认证结果查询场景6")
        # 先提交认证
        submit_payload = {
            "enterprise_name": "查询测试企业",
            "credit_code": "91330100MA27XWJX0F",
            "legal_person_name": "周八",
            "legal_person_id": "330102199006066789",
            "phone": "13412345678"
        }
        response, _ = self.send_request("scan/submit", submit_payload)
        self.assertEqual(response.status_code, 200, "扫码认证提交接口返回状态码应为200")
        auth_id = response.json().get("data", {}).get("auth_id")
        self.assertIsNotNone(auth_id, "认证ID不应为空")
        # 查询认证结果
        query_payload = {"auth_id": auth_id}
        response, _ = self.send_request("result/query", query_payload, method="GET")
        self.assertEqual(response.status_code, 200, "认证结果查询接口返回状态码应为200")
        data = response.json()
        self.assertEqual(data.get("code"), 0, "认证结果查询业务码应为0")
        self.assertIn("status", data.get("data", {}), "响应数据应包含认证状态")
        logger.info("场景6测试通过")

    def test_scan_auth_submit_scene7(self):
        """扫码认证提交-场景7"""
        logger.info("开始测试: 扫码认证提交场景7")
        payload = {
            "enterprise_name": "场景7测试企业",
            "credit_code": "91330100MA27XWJX0G",
            "legal_person_name": "吴九",
            "legal_person_id": "330102199007077890",
            "phone": "13312345678"
        }
        response, _ = self.send_request("scan/submit", payload)
        self.assertEqual(response.status_code, 200, "扫码认证提交接口返回状态码应为200")
        data = response.json()
        self.assertEqual(data.get("code"), 0, "业务码应为0")
        self.assertIsNot
