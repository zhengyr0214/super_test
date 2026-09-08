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
file_handler = logging.FileHandler('weizhong_zhejiang_test.log')
file_handler.setLevel(logging.DEBUG)

# 设置日志格式
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console_handler.setFormatter(formatter)
file_handler.setFormatter(formatter)

# 将日志处理器添加到记录器
logger.addHandler(console_handler)
logger.addHandler(file_handler)

# 接口地址（根据实际环境配置）
BASE_URL = "http://test.example.com/api/weizhong/zhejiang"


class WeizhongZhejiangTest(unittest.TestCase):
    """微众银行浙江地区开通接口回归测试"""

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

    def test_open_account_zhejiang_success(self):
        """冒烟测试-浙江地区用户正常开通主流程"""
        logger.info("开始测试: 浙江地区用户正常开通主流程")
        payload = {
            "region": "浙江",
            "name": "张三",
            "id_card": "330102199001011234",
            "phone": "13812345678",
            "bank_card": "6222021234567890123",
            "face_verification": "pass",
            "occupation": "工程师",
            "income": "10000-20000",
            "risk_assessment": "completed",
            "login_password": "Test@123456",
            "transaction_password": "654321"
        }
        response, elapsed = self.send_request("open_account", payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("code"), 0)
        self.assertEqual(response.json().get("message"), "开通成功")
        logger.info("冒烟测试-开通主流程通过")

    def test_zhejiang_product_display(self):
        """冒烟测试-浙江地区专属产品展示"""
        logger.info("开始测试: 浙江地区专属产品展示")
        payload = {
            "region": "浙江",
            "user_id": "UZJ20240101001"
        }
        response, elapsed = self.send_request("products/list", payload, method="GET")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("code"), 0)
        products = response.json().get("data", {}).get("products", [])
        self.assertGreater(len(products), 0)
        logger.info(f"冒烟测试-产品展示通过，共{len(products)}个产品")

    def test_phone_valid_zhejiang(self):
        """功能测试-浙江合法手机号段校验"""
        logger.info("开始测试: 浙江合法手机号段校验")
        payload = {
            "region": "浙江",
            "phone": "13812345678"
        }
        response, elapsed = self.send_request("phone/verify", payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("code"), 0)
        self.assertEqual(response.json().get("data", {}).get("valid"), True)
        logger.info("功能测试-合法手机号段校验通过")

    def test_phone_boundary_10_digits(self):
        """功能测试-手机号边界值（10位）"""
        logger.info("开始测试: 手机号边界值（10位）")
        payload = {
            "region": "浙江",
            "phone": "1381234567"
        }
        response, elapsed = self.send_request("phone/verify", payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("code"), 1001)
        self.assertEqual(response.json().get("message"), "手机号格式错误")
        logger.info("功能测试-10位手机号边界值校验通过")

    def test_phone_boundary_12_digits(self):
        """功能测试-手机号边界值（12位）"""
        logger.info("开始测试: 手机号边界值（12位）")
        payload = {
            "region": "浙江",
            "phone": "138123456789"
        }
        response, elapsed = self.send_request("phone/verify", payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("code"), 1001)
        self.assertEqual(response.json().get("message"), "手机号格式错误")
        logger.info("功能测试-12位手机号边界值校验通过")

    def test_phone_non_zhejiang(self):
        """功能测试-非浙江归属地手机号"""
        logger.info("开始测试: 非浙江归属地手机号")
        payload = {
            "region": "浙江",
            "phone": "13612345678"
        }
        response, elapsed = self.send_request("phone/verify", payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("code"), 1002)
        self.assertEqual(response.json().get("message"), "手机号非浙江归属地")
        logger.info("功能测试-非浙江手机号校验通过")

    def test_address_valid_zhejiang(self):
        """功能测试-合法浙江地址校验"""
        logger.info("开始测试: 合法浙江地址校验")
        payload = {
            "region": "浙江",
            "address": "浙江省杭州市西湖区文一西路100号"
        }
        response, elapsed = self.send_request("address/verify", payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("code"), 0)
        self.assertEqual(response.json().get("data", {}).get("valid"), True)
        logger.info("功能测试-合法浙江地址校验通过")

    def test_address_non_zhejiang(self):
        """功能测试-非浙江地址校验"""
        logger.info("开始测试: 非浙江地址校验")
        payload = {
            "region": "浙江",
            "address": "江苏省南京市鼓楼区XX路XX号"
        }
        response, elapsed = self.send_request("address/verify", payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("code"), 1003)
        self.assertEqual(response.json().get("message"), "地址非浙江地区")
        logger.info("功能测试-非浙江地址校验通过")

    def test_id_card_ocr_18_digits(self):
        """功能测试-身份证OCR识别（18位新版）"""
        logger.info("开始测试: 身份证OCR识别（18位新版）")
        payload = {
            "id_card_front": "data:image/jpeg;base64,xxx",
            "id_card_back": "data:image/jpeg;base64,yyy",
            "id_card_number": "330102199001011234"
        }
        response, elapsed = self.send_request("idcard/ocr", payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("code"), 0)
        self.assertEqual(response.json().get("data", {}).get("id_card_number"), "330102199001011234")
        self.assertEqual(response.json().get("data", {}).get("id_card_type"), "new")
        logger.info("功能测试-18位身份证OCR识别通过")

    def test_id_card_ocr_15_digits(self):
        """功能测试-身份证OCR识别（15位旧版）"""
        logger.info("开始测试: 身份证OCR识别（15位旧版）")
        payload = {
            "id_card_front": "data:image/jpeg;base64,xxx",
            "id_card_back": "data:image/jpeg;base64,yyy",
            "id_card_number": "330102900101123"
        }
        response, elapsed = self.send_request("idcard/ocr", payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("code"), 0)
        self.assertEqual(response.json().get("data", {}).get("id_card_number"), "330102900101123")
        self.assertEqual(response.json().get("data", {}).get("id_card_type"), "old")
        logger.info("功能测试-15位身份证OCR识别通过")


def run_functional_test():
    """运行功能测试"""
    logger.info("========== 开始执行功能测试 ==========")
    suite = unittest.TestSuite()
    suite.addTest(WeizhongZhejiangTest('test_phone_valid_zhejiang'))
    suite.addTest(WeizhongZhejiangTest('test_phone_boundary_10_digits'))
    suite.addTest(WeizhongZhejiangTest('test_phone_boundary_12_digits'))
    suite.addTest(WeizhongZhejiangTest('test_phone_non_zhejiang'))
    suite.addTest(WeizhongZhejiangTest('test_address_valid_zhejiang'))
    suite.addTest(WeizhongZhejiangTest('test_address_non_zhejiang'))
    suite.addTest(WeizhongZhejiangTest('test_id_card_ocr_18_digits'))
    suite.addTest(WeizhongZhejiangTest('test_id_card_ocr_15_digits'))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    if result.wasSuccessful():
        logger.info("功能测试全部通过")
        print("测试通过")
    else:
        logger.error("功能测试存在失败用例")
        raise AssertionError("功能测试存在失败用例")


def run_smoke_test():
    """运行冒烟测试"""
    logger.info("========== 开始执行冒烟测试 ==========")
    suite = unittest.TestSuite()
    suite.addTest(WeizhongZhejiangTest('test_open_account_zhejiang_success'))
    suite.addTest(WeizhongZhejiangTest('test_zhejiang_product_display'))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    if result.wasSuccessful():
        logger.info("冒烟测试全部通过")
        print("测试通过")
    else:
        logger.error("冒烟测试存在失败用例")
        raise AssertionError("冒烟测试存在失败用例")


if __name__ == "__main__":
    logger.info("========== 微众银行浙江地区开通业务测试开始 ==========")
    run_smoke_test()
    run_functional_test()
    logger.info("========== 微众银行浙江地区开通业务测试结束 ==========")
