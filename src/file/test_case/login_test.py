# -*- coding: utf-8 -*-
from os import close
from time import sleep
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.firefox.service import Service  # 改为Firefox的Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
import time
from selenium.webdriver.firefox.options import Options  # 改为Firefox的Options
from selenium.common.exceptions import TimeoutException
import unittest
import json
import logging
import string
import secrets
# 创建日志记录器
logger = logging.getLogger(__name__)
# 设置日志级别
logger.setLevel(logging.DEBUG)
# 创建日志处理器（输出到控制台）
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.DEBUG)
# 创建日志处理器（输出到文件）
file_handler = logging.FileHandler('app.log')
file_handler.setLevel(logging.DEBUG)

# 设置日志格式
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console_handler.setFormatter(formatter)
file_handler.setFormatter(formatter)

# 将日志处理器添加到记录器
logger.addHandler(console_handler)
logger.addHandler(file_handler)

name = "WEB_RPA授权_无验证码"

prefix = "TEST"
charset = string.ascii_uppercase + string.digits
random_part = ''.join(secrets.choice(charset) for _ in range(18))
result = prefix + random_part  # 或 f"{prefix}{random_part}

def run_login_test():
    driver = None
    now = datetime.now()
    try:
        start_time = datetime.now()
        driver_path = "/home/tdops/python/super_test_new/geckodriver"  # 替换为您的 msedgedriver 路径
        # 创建 Service 对象
        service = Service(driver_path)
        # 配置 Edge 浏览器选项
        options = Options()
        options.add_argument("--headless")  # 启用无窗口模式
        options.add_argument("--disable-gpu")  # 禁用 GPU 加速
        options.add_argument("--no-sandbox")  # 适用于某些服务器环境
        options.add_argument("--disable-dev-shm-usage")  # 解决资源问题
        #options.add_argument("--headless=new")  # Edge 109+ 版本需要这个参数
        # 启动 Edge 浏览器
        driver = webdriver.Firefox(service=service, options=options)
        # driver = webdriver.Edge(service=service,options=options) 无头模式
        #driver.maximize_window()
        driver.get("http://test.shujiankeji.cn/xjian-tas-ui/pages/areas/login_3300?content=VwwaJfnNkXLgIeNVsn%252FLPhoO4VKTSzTntoQ%252FECeXSRolzduZdzh6dHIXg8Jon2yd2pS%252FYxiPMc8HrQFIgpgp%252B9BFEbiVN6wO115LMAiySdOjS26X9D9OU1412OPXz%252Bej5sOehJnVGeL8NsY1fXWYUB2xMBIFwx8A87%252FZ2%252FCPdfDDH4rGG0CDyWBUFaFWBgb1Dtk5GttwNxpB5q2J8RT7%252FTpUe6qvzATjJEUVYx09d%252FcDORKOziTl1PD0s1B%252FZEM%252Fn0PhDj%252BGncly8ku18mGnAw%253D%253D")
        logger.debug("执行动作：访问授权页面")
        driver.save_screenshot(f'robot/img/{result}_rpa_login_request.png')  # 保存截图
        logger.debug(f"保存截图：robot/img/{result}_rpa_login_request.png")
        driver.maximize_window()
        logger.debug("执行动作：浏览器最大化")
        driver.save_screenshot(f'robot/img/{result}_rpa_login_max.png')  # 保存截图
        logger.debug(f"保存截图：robot/img/{result}_rpa_login_max.png")
        # 找到用户名和密码输入框
        nsrsbh_field = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view[2]/uni-view/uni-view[2]/uni-view[1]/uni-input/div/input")))
        nsrsbh_field.send_keys(result)
        logger.debug("执行动作：输入税号")
        driver.save_screenshot(f'robot/img/{result}_rpa_login_nsrsbh_input.png')  # 保存截图
        logger.debug(f"保存截图：robot/img/{result}_rpa_login_nsrsbh_input.png")
        username_field = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view[2]/uni-view/uni-view[2]/uni-view[2]/uni-input/div/input")))
        username_field.send_keys("123456")
        logger.debug("执行动作：输入用户名")
        driver.save_screenshot(f'robot/img/{result}_rpa_login_username_input.png')  # 保存截图
        logger.debug(f"保存截图：robot/img/{result}_rpa_login_username_input.png")
        password_field = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view[2]/uni-view/uni-view[2]/uni-view[3]/uni-input/div/input")))
        password_field.send_keys("123456")
        logger.debug("执行动作：输入密码")
        driver.save_screenshot(f'robot/img/{result}_rpa_login_password_input.png')  # 保存截图
        logger.debug(f"保存截图：robot/img/{result}_rpa_login_password_input.png")
        xieyi_button = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view[2]/uni-view/uni-view[3]/uni-view[2]/uni-text/span/uni-text[1]/span")))
        xieyi_button.click()
        logger.debug("执行动作：点击协议")
        driver.save_screenshot(f'robot/img/{result}_rpa_login_xieyi_button.png')  # 保存截图
        logger.debug(f"保存截图：robot/img/{result}_rpa_login_xieyi_button.png")
        xieyi_ty_button = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "uni-view uni-button.xieyiBtn")))
        xieyi_ty_button.click()
        logger.debug("执行动作：点击【同意】")
        driver.save_screenshot(f'robot/img/{result}_rpa_login_xieyi_ty_button.png')  # 保存截图
        logger.debug(f"保存截图：robot/img/{result}_rpa_login_xieyi_ty_button.png")
        login_button = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view[2]/uni-view/uni-view[4]/uni-view/uni-button")))
        login_button.click()
        logger.debug("执行动作：点击【授权】")
        driver.save_screenshot(f'robot/img/{result}_rpa_login_login_button.png')  # 保存截图
        logger.debug(f"保存截图：robot/img/{result}_rpa_login_login_button.png")
        ok_locator = (By.XPATH,"//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view/uni-view/uni-view[2]")
        WebDriverWait(driver, 60).until(EC.text_to_be_present_in_element(ok_locator,"授权成功！"))
        submit_element = driver.find_element(*ok_locator)
        submit_element_text = submit_element.text
        if submit_element.text == None:
            submit_element.text = "授权失败"
            logger.debug("执行断言：授权结果断言不通过,授权结果为空")
        assert submit_element.text == "授权成功！", "授权结果 != 授权成功！"
        logger.debug("执行断言：授权结果断言通过,响应结果： %s", submit_element_text)
        current_time = datetime.now()
        end_time = datetime.now()
        oktime = end_time - start_time
        total_seconds = oktime.total_seconds()  # 转换为秒
        formatted_seconds = f"{total_seconds:.2f}"  # 保留两位小数
        # 格式化为指定格式：yyyy-mm-dd hh24:mi:ss
        formatted_time = current_time.strftime('%Y-%m-%d %H:%M:%S')
        true = {
                "success": "true",
                "message": "测试通过",
                "datetime" : formatted_time,
                "oktime": formatted_seconds,
                "duanyan": f"“{name}”测试用例授权结果断言结果【{submit_element_text}】 PASS"
            }
        false = {
            "success": "false",
            "message": "测试不通过",
            "datetime" : formatted_time,
            "oktime" : formatted_seconds,
            "duanyan" : f"“{name}”测试用例授权结果断言结果【{submit_element_text}】 FAIL"
        }
        true_json = json.dumps(true)
        false_json = json.dumps(false)

        # 验证登录是否成功
        if submit_element_text == "授权成功！":
            logger.debug("测试通过")
            driver.close()
            return true_json
        else:
            logger.debug("测试不通过")
            driver.close()
            return false_json
    except AssertionError as e:
        ok_locator = (By.CLASS_NAME,"uni-simple-toast__text")
        WebDriverWait(driver, 60).until(EC.visibility_of_element_located(ok_locator))
        submit_element = driver.find_element(*ok_locator)
        submit_element_text = submit_element.text
        logger.debug(f"登录测试异常: {str(e)}")
        return {
            "success": "false",
            "message": f"测试不通过",
            "duanyan": f"“{name}”测试用例提交授权断言结果【{submit_element_text}】 FAIL",
            "datetime": "",
            "oktime": ""
        }
    except Exception as e:
        ok_locator = (By.CLASS_NAME, "uni-simple-toast__text")
        WebDriverWait(driver, 60).until(EC.visibility_of_element_located(ok_locator))
        submit_element = driver.find_element(*ok_locator)
        submit_element_text = submit_element.text
        logger.debug(f"登录测试异常: {str(e)}")
        return {
            "success": "false",
            "message": f"测试不通过",
            "duanyan": f"“{name}”测试用例提交授权断言结果【{submit_element_text}】 FAIL",
            "datetime": "",
            "oktime": ""
        }
    finally:
        # 确保浏览器被正确关闭
        if driver is not None:
            try:
                logger.info("正在关闭浏览器...")
                driver.quit()
                logger.info("浏览器已关闭")
            except Exception as e:
                logger.error(f"关闭浏览器时出错: {str(e)}")


