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
            "agreement_signed": True
        }
        response, elapsed = self.send_request("open_account", payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("code"), 0)
        self.assertEqual(response.json().get("message"), "开通成功")
        logger.info("冒烟测试-浙江地区用户正常开通主流程通过")

    def test_open_account_non_zhejiang_rejected(self):
        """冒烟测试-非浙江地区用户开通被拒绝"""
        logger.info("开始测试: 非浙江地区用户开通被拒绝")
        payload = {
            "region": "江苏",
            "name": "李四",
            "id_card": "320102199001011234",
            "phone": "13912345678",
            "bank_card": "6222021234567890124",
            "face_verification": "pass",
            "agreement_signed": True
        }
        response, elapsed = self.send_request("open_account", payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("code"), 1001)
        self.assertEqual(response.json().get("message"), "非浙江地区用户暂不支持开通")
        logger.info("冒烟测试-非浙江地区用户开通被拒绝通过")

    def test_identity_verification_failed(self):
        """冒烟测试-身份信息校验失败提示"""
        logger.info("开始测试: 身份信息校验失败提示")
        payload = {
            "region": "浙江",
            "name": "张三",
            "id_card": "330102199001011235",  # 错误身份证号
            "phone": "13812345678",
            "bank_card": "6222021234567890123",
            "face_verification": "pass",
            "agreement_signed": True
        }
        response, elapsed = self.send_request("identity_verify", payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("code"), 2001)
        self.assertEqual(response.json().get("message"), "身份信息校验失败")
        logger.info("冒烟测试-身份信息校验失败提示通过")

    def test_id_card_18_digits_valid(self):
        """功能测试-身份证号18位边界值测试（合法）"""
        logger.info("开始测试: 身份证号18位边界值测试（合法）")
        payload = {
            "region": "浙江",
            "name": "王五",
            "id_card": "330102199001011234",
            "phone": "13712345678"
        }
        response, elapsed = self.send_request("identity_verify", payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("code"), 0)
        self.assertEqual(response.json().get("message"), "身份校验通过")
        logger.info("功能测试-身份证号18位边界值测试（合法）通过")

    def test_id_card_17_digits_invalid(self):
        """功能测试-身份证号17位（少于法定长度）"""
        logger.info("开始测试: 身份证号17位（少于法定长度）")
        payload = {
            "region": "浙江",
            "name": "王五",
            "id_card": "33010219900101123",  # 17位
            "phone": "13712345678"
        }
        response, elapsed = self.send_request("identity_verify", payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("code"), 2002)
        self.assertEqual(response.json().get("message"), "身份证号长度必须为18位")
        logger.info("功能测试-身份证号17位（少于法定长度）通过")

    def test_id_card_19_digits_invalid(self):
        """功能测试-身份证号19位（多于法定长度）"""
        logger.info("开始测试: 身份证号19位（多于法定长度）")
        payload = {
            "region": "浙江",
            "name": "王五",
            "id_card": "3301021990010112345",  # 19位
            "phone": "13712345678"
        }
        response, elapsed = self.send_request("identity_verify", payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("code"), 2002)
        self.assertEqual(response.json().get("message"), "身份证号长度必须为18位")
        logger.info("功能测试-身份证号19位（多于法定长度）通过")

    def test_phone_11_digits_valid(self):
        """功能测试-手机号11位边界值测试（合法）"""
        logger.info("开始测试: 手机号11位边界值测试（合法）")
        payload = {
            "region": "浙江",
            "name": "赵六",
            "id_card": "330102199001011234",
            "phone": "13812341234"
        }
        response, elapsed = self.send_request("send_verification_code", payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("code"), 0)
        self.assertEqual(response.json().get("message"), "验证码发送成功")
        logger.info("功能测试-手机号11位边界值测试（合法）通过")

    def test_phone_10_digits_invalid(self):
        """功能测试-手机号10位（少于法定长度）"""
        logger.info("开始测试: 手机号10位（少于法定长度）")
        payload = {
            "region": "浙江",
            "name": "赵六",
            "id_card": "330102199001011234",
            "phone": "1381234123"  # 10位
        }
        response, elapsed = self.send_request("send_verification_code", payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("code"), 3001)
        self.assertEqual(response.json().get("message"), "手机号长度必须为11位")
        logger.info("功能测试-手机号10位（少于法定长度）通过")

    def test_phone_12_digits_invalid(self):
        """功能测试-手机号12位（多于法定长度）"""
        logger.info("开始测试: 手机号12位（多于法定长度）")
        payload = {
            "region": "浙江",
            "name": "赵六",
            "id_card": "330102199001011234",
            "phone": "138123412345"  # 12位
        }
        response, elapsed = self.send_request("send_verification_code", payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("code"), 3001)
        self.assertEqual(response.json().get("message"), "手机号长度必须为11位")
        logger.info("功能测试-手机号12位（多于法定长度）通过")

    def test_phone_contains_non_digit(self):
        """功能测试-手机号含非数字字符"""
        logger.info("开始测试: 手机号含非数字字符")
        payload = {
            "region": "浙江",
            "name": "赵六",
            "id_card": "330102199001011234",
            "phone": "138abc12345"  # 含字母
        }
        response, elapsed = self.send_request("send_verification_code", payload)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json().get("code"), 3002)
        self.assertEqual(response.json().get("message"), "手机号只能包含数字")
        logger.info("功能测试-手机号含非数字字符通过")


def run_smoke_test():
    """运行冒烟测试"""
    logger.info("========== 开始执行冒烟测试 ==========")
    suite = unittest.TestSuite()
    suite.addTest(WeizhongZhejiangTest('test_open_account_zhejiang_success'))
    suite.addTest(WeizhongZhejiangTest('test_open_account_non_zhejiang_rejected'))
    suite.addTest(WeizhongZhejiangTest('test_identity_verification_failed'))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    if result.wasSuccessful():
        print("测试通过")
    else:
        print("测试失败")
    return result.wasSuccessful()


def run_function_test():
    """运行功能测试"""
    logger.info("========== 开始执行功能测试 ==========")
    suite = unittest.TestSuite()
    suite.addTest(WeizhongZhejiangTest('test_id_card_18_digits_valid'))
    suite.addTest(WeizhongZhejiangTest('test_id_card_17_digits_invalid'))
    suite.addTest(WeizhongZhejiangTest('test_id_card_19_digits_invalid'))
    suite.addTest(WeizhongZhejiangTest('test_phone_11_digits_valid'))
    suite.addTest(WeizhongZhejiangTest('test_phone_10_digits_invalid'))
    suite.addTest(WeizhongZhejiangTest('test_phone_12_digits_invalid'))
    suite.addTest(WeizhongZhejiangTest('test_phone_contains_non_digit'))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    if result.wasSuccessful():
        print("测试通过")
    else:
        print("测试失败")
    return result.wasSuccessful()


if __name__ == "__main__":
    smoke_success = run_smoke_test()
    function_success = run_function_test()
    if smoke_success and function_success:
        print("测试通过")
    else:
        print("测试失败")
