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
file_handler = logging.FileHandler('jcb_zhejiang_test.log')
file_handler.setLevel(logging.DEBUG)

# 设置日志格式
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console_handler.setFormatter(formatter)
file_handler.setFormatter(formatter)

# 将日志处理器添加到记录器
logger.addHandler(console_handler)
logger.addHandler(file_handler)

# 接口地址（根据实际环境配置）
BASE_URL = "http://test.example.com/api/zhejiang"


class ZhejiangBankTest(unittest.TestCase):
    """金城银行浙江地区接口回归测试"""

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

    def test_open_account_success(self):
        """冒烟测试-浙江地区用户开户主流程"""
        logger.info("开始测试: 浙江地区用户开户主流程")
        payload = {
            "name": "张三",
            "id_card": "330102199001011234",
            "phone": "13812345678",
            "id_card_front": "base64_front",
            "id_card_back": "base64_back",
            "face_recognition": "pass",
            "bank_card": "6222021234567890123",
            "bank_auth": "pass",
            "transaction_password": "123456",
            "region": "zhejiang"
        }
        response, _ = self.send_request("open_account", payload)
        self.assertEqual(response.status_code, 200)
        self.assertIn("success", response.json().get("status", ""))

    def test_transfer_success(self):
        """冒烟测试-浙江地区转账交易"""
        logger.info("开始测试: 浙江地区转账交易")
        payload = {
            "account": "13812345678",
            "to_account": "13912345678",
            "amount": 1000.00,
            "transaction_password": "123456",
            "sms_code": "123456"
        }
        response, _ = self.send_request("transfer", payload)
        self.assertEqual(response.status_code, 200)
        self.assertIn("success", response.json().get("status", ""))

    def test_loan_apply_success(self):
        """冒烟测试-浙江地区贷款申请"""
        logger.info("开始测试: 浙江地区贷款申请")
        payload = {
            "account": "13812345678",
            "product_type": "credit_loan",
            "amount": 50000,
            "term": 12
        }
        response, _ = self.send_request("loan_apply", payload)
        self.assertEqual(response.status_code, 200)
        self.assertIn("success", response.json().get("status", ""))

    def test_financial_product_purchase_success(self):
        """冒烟测试-浙江地区理财产品购买"""
        logger.info("开始测试: 浙江地区理财产品购买")
        payload = {
            "account": "13812345678",
            "product_id": "FIN001",
            "risk_level": "R2",
            "risk_assessment": "pass",
            "amount": 10000
        }
        response, _ = self.send_request("purchase_financial", payload)
        self.assertEqual(response.status_code, 200)
        self.assertIn("success", response.json().get("status", ""))

    def test_phone_boundary_10_digits(self):
        """功能测试-手机号10位边界值"""
        logger.info("开始测试: 手机号10位边界值")
        payload = {
            "phone": "1381234567",
            "action": "get_code"
        }
        response, _ = self.send_request("verify_phone", payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("invalid_phone", response.json().get("error_code", ""))

    def test_phone_boundary_12_digits(self):
        """功能测试-手机号12位边界值"""
        logger.info("开始测试: 手机号12位边界值")
        payload = {
            "phone": "138123456789",
            "action": "get_code"
        }
        response, _ = self.send_request("verify_phone", payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("invalid_phone", response.json().get("error_code", ""))

    def test_phone_boundary_11_digits(self):
        """功能测试-手机号11位有效值"""
        logger.info("开始测试: 手机号11位有效值")
        payload = {
            "phone": "13812345678",
            "action": "get_code"
        }
        response, _ = self.send_request("verify_phone", payload)
        self.assertEqual(response.status_code, 200)
        self.assertIn("success", response.json().get("status", ""))

    def test_id_card_17_digits(self):
        """功能测试-身份证号17位边界值"""
        logger.info("开始测试: 身份证号17位边界值")
        payload = {
            "id_card": "33010219900101123",
            "action": "validate"
        }
        response, _ = self.send_request("verify_id_card", payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("invalid_id_card", response.json().get("error_code", ""))

    def test_id_card_19_digits(self):
        """功能测试-身份证号19位边界值"""
        logger.info("开始测试: 身份证号19位边界值")
        payload = {
            "id_card": "3301021990010112345",
            "action": "validate"
        }
        response, _ = self.send_request("verify_id_card", payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("invalid_id_card", response.json().get("error_code", ""))

    def test_id_card_18_digits(self):
        """功能测试-身份证号18位有效值"""
        logger.info("开始测试: 身份证号18位有效值")
        payload = {
            "id_card": "330102199001011234",
            "action": "validate"
        }
        response, _ = self.send_request("verify_id_card", payload)
        self.assertEqual(response.status_code, 200)
        self.assertIn("success", response.json().get("status", ""))

    def test_non_zhejiang_phone_region_check(self):
        """功能测试-非浙江地区手机号开户地域校验"""
        logger.info("开始测试: 非浙江地区手机号开户地域校验")
        payload = {
            "name": "李四",
            "id_card": "110101199001011234",
            "phone": "13812345678",
            "region": "zhejiang"
        }
        response, _ = self.send_request("open_account_region_check", payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("region_not_supported", response.json().get("error_code", ""))

    def test_id_card_name_mismatch(self):
        """功能测试-身份证号与姓名不匹配校验"""
        logger.info("开始测试: 身份证号与姓名不匹配校验")
        payload = {
            "name": "张三",
            "id_card": "110101199001011234",
            "action": "validate"
        }
        response, _ = self.send_request("verify_id_card_name", payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("name_mismatch", response.json().get("error_code", ""))

    def test_face_recognition_fail_retry(self):
        """功能测试-人脸识别失败重试机制"""
        logger.info("开始测试: 人脸识别失败重试机制")
        payload = {
            "face_image": "base64_obscured",
            "attempt": 1
        }
        response, _ = self.send_request("face_recognition", payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("recognition_failed", response.json().get("error_code", ""))

        # 重试成功
        payload["face_image"] = "base64_clear"
        payload["attempt"] = 2
        response, _ = self.send_request("face_recognition", payload)
        self.assertEqual(response.status_code, 200)
        self.assertIn("success", response.json().get("status", ""))

    def test_face_recognition_consistency(self):
        """功能测试-人脸识别与身份证照片一致性校验"""
        logger.info("开始测试: 人脸识别与身份证照片一致性校验")
        payload = {
            "face_image": "base64_different_face",
            "id_card_image": "base64_id_card"
        }
        response, _ = self.send_request("face_consistency_check", payload)
        self.assertEqual(response.status_code, 400)
        self.assertIn("face_mismatch", response.json().get("error_code", ""))


def run_smoke_test():
    """运行冒烟测试"""
    logger.info("开始执行冒烟测试")
    suite = unittest.TestSuite()
    suite.addTest(ZhejiangBankTest('test_open_account_success'))
    suite.addTest(ZhejiangBankTest('test_transfer_success'))
    suite.addTest(ZhejiangBankTest('test_loan_apply_success'))
    suite.addTest(ZhejiangBankTest('test_financial_product_purchase_success'))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    if result.wasSuccessful():
        print("测试通过")
    else:
        raise AssertionError("冒烟测试失败")


def run_functional_test():
    """运行功能测试"""
    logger.info("开始执行功能测试")
    suite = unittest.TestSuite()
    suite.addTest(ZhejiangBankTest('test_phone_boundary_10_digits'))
    suite.addTest(ZhejiangBankTest('test_phone_boundary_12_digits'))
    suite.addTest(ZhejiangBankTest('test_phone_boundary_11_digits'))
    suite.addTest(ZhejiangBankTest('test_id_card_17_digits'))
    suite.addTest(ZhejiangBankTest('test_id_card_19_digits'))
    suite.addTest(ZhejiangBankTest('test_id_card_18_digits'))
    suite.addTest(ZhejiangBankTest('test_non_zhejiang_phone_region_check'))
    suite.addTest(ZhejiangBankTest('test_id_card_name_mismatch'))
    suite.addTest(ZhejiangBankTest('test_face_recognition_fail_retry'))
    suite.addTest(ZhejiangBankTest('test_face_recognition_consistency'))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    if result.wasSuccessful():
        print("测试通过")
    else:
        raise AssertionError("功能测试失败")


if __name__ == "__main__":
    run_smoke_test()
    run_functional_test()
