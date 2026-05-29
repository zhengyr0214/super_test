# -*- coding: utf-8 -*-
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
import unittest
import json
from selenium.common.exceptions import TimeoutException
import logging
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

name = "WEB_百信银行_浙江忘记密码"


def run_bxyh_zhejiang_password_test():
    driver = None
    now = datetime.now()
    try:
        now = datetime.now()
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
        #driver = webdriver.Edge(service=service,options=options) 无头模式
        driver.get("http://test.shujiankeji.cn/xjian-tas-ui/pages/index/skipPageTwo?appId=6a7a62d4df1542f1aa7ad4f371089088&timestamp=1748576991926&version=1.0&content=lNQ9UamSp9BsZw5eimggV29Ma0NyV%2BjONBx0QvDgpYERqE8UuKF7isus9FhhJUWvT7yNOCXXQTTYuQg74zK9dOY%2F%2BQRVqRqjVzF9JDn5CtfzaFEGu1uqzbUazKttg1RE&sign=45452c66a5836950d0121c66e3a9a3c9d97fcea53ef42fddb293b3a08a80eec2")
        logger.debug("执行动作：访问授权页面")
        driver.save_screenshot(f'test_houtai/robot/img/bxyh_zhejiang_password_request_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：test_houtai/robot/img/bxyh_zhejiang_password_request_{start_time}.png")
        driver.maximize_window()
        logger.debug("执行动作：浏览器最大化")
        driver.save_screenshot(f'test_houtai/robot/img/bxyh_zhejiang_password_max_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：test_houtai/robot/img/bxyh_zhejiang_password_max_{start_time}.png")
        # 找到用户名和密码输入框

        sleep(1)

        fw_current_url = driver.current_url
        logger.debug("当前访问页面的 URL 是： %s", fw_current_url)

        yzm_button = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH,"//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view[1]/uni-view[2]/uni-view/uni-view[1]/uni-view[3]/uni-view")))
        yzm_button.click()
        logger.debug("执行动作：点击【忘记密码】")
        driver.save_screenshot(f'test_houtai/robot/img/bxyh_zhejiang_password_yzm_button_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：test_houtai/robot/img/bxyh_zhejiang_password_yzm_button_{start_time}.png")

        # 获取当前页面的 URL
        current_url = driver.current_url
        logger.debug("当前跳转页面的 URL 是： %s", current_url)
        assert current_url== "http://test.shujiankeji.cn/xjian-tas-ui/pages/forgetpwd/index?areaCode=3300", "当前页面链接非浙江地区"
        tz_url_element_text = "正确跳转地址"
        logger.debug("执行断言：地址断言通过,响应结果： %s", tz_url_element_text)

        sfz_field = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH,"//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view[2]/uni-view/uni-view/uni-view[2]/uni-input/div/input")))
        sfz_field.send_keys("445281199712305117")
        logger.debug("执行动作：输入身份证")
        driver.save_screenshot(f'test_houtai/robot/img/bxyh_zhejiang_password_sfz_input_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：test_houtai/robot/img/bxyh_zhejiang_password_sfz_input_{start_time}.png")

        sq_tj_button = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view[2]/uni-view/uni-button")))
        sq_tj_button.click()
        logger.debug("执行动作：点击【提交】")
        driver.save_screenshot(f'test_houtai/robot/img/bxyh_zhejiang_password_sq_tj_button_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：test_houtai/robot/img/bxyh_zhejiang_password_sq_tj_button_{start_time}.png")

        yzm_hq_button = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view[2]/uni-view/uni-view[2]/uni-view[2]/uni-view")))
        yzm_hq_button.click()
        logger.debug("执行动作：点击【获取验证码】")
        driver.save_screenshot(f'test_houtai/robot/img/bxyh_zhejiang_password_yzm_hq_button_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：test_houtai/robot/img/bxyh_zhejiang_password_yzm_hq_button_{start_time}.png")

        toast_locator = (By.XPATH,"//*[@id='u-a-t']/uni-toast/div/p")
        WebDriverWait(driver, 30).until(EC.text_to_be_present_in_element(toast_locator,"发送成功"))
        toast_element = driver.find_element(*toast_locator)
        toast_element_text = toast_element.text
        driver.save_screenshot(f'test_houtai/robot/img/bxyh_zhejiang_password_yzm_duanyan_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：test_houtai/robot/img/bxyh_zhejiang_password_yzm_duanyan_{start_time}.png")
        assert toast_element.text == "发送成功", "发送验证码Toast != 发送成功"
        logger.debug("执行断言：验证码发送断言通过,响应结果： %s", toast_element_text)

        sleep(30)
        """
        yzm_field = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH,"//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view[2]/uni-view/uni-view/uni-view[2]/uni-input/div/input")))
        yzm_field.send_keys("445281199712305117")
        logger.debug("执行动作：输入身份证")
        driver.save_screenshot(f'test_houtai/robot/img/bxyh_zhejiang_password_sfz_input_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：test_houtai/robot/img/bxyh_zhejiang_password_sfz_input_{start_time}.png")
        """

        yzm_tj_button = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view[2]/uni-view/uni-button")))
        yzm_tj_button.click()
        logger.debug("执行动作：点击【下一步】")
        driver.save_screenshot(f'test_houtai/robot/img/bxyh_zhejiang_password_yzm_tj_button_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：test_houtai/robot/img/bxyh_zhejiang_password_yzm_tj_button_{start_time}.png")

        new_pas_field = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH,"//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view[2]/uni-view/uni-view[1]/uni-view[3]/uni-view/uni-view/uni-input/div/input")))
        new_pas_field.send_keys("zbx_test")
        logger.debug("执行动作：输入新密码")
        driver.save_screenshot(f'test_houtai/robot/img/bxyh_zhejiang_password_new_pas_input_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：test_houtai/robot/img/bxyh_zhejiang_password_new_pas_input_{start_time}.png")

        two_pas_field = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH,"//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view[2]/uni-view/uni-view[1]/uni-view[4]/uni-view/uni-view/uni-input/div/input")))
        two_pas_field.send_keys("zbx_test")
        logger.debug("执行动作：二次输入密码")
        driver.save_screenshot(f'test_houtai/robot/img/bxyh_zhejiang_password_two_pas_input_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：test_houtai/robot/img/bxyh_zhejiang_password_two_pas_input_{start_time}.png")

        pas_tj_button = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view[2]/uni-view/uni-button")))
        pas_tj_button.click()
        logger.debug("执行动作：点击【下一步】")
        driver.save_screenshot(f'test_houtai/robot/img/bxyh_zhejiang_password_pas_tj_button_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：test_houtai/robot/img/bxyh_zhejiang_password_pas_tj_button_{start_time}.png")

        toast_locator = (By.XPATH,"//*[@id='u-a-t']/uni-toast/div/p")
        WebDriverWait(driver, 5).until(EC.text_to_be_present_in_element(toast_locator,"密码已修改"))
        toast_element = driver.find_element(*toast_locator)
        toast_element_text = toast_element.text
        driver.save_screenshot(f'test_houtai/robot/img/bxyh_zhejiang_password_yzm_duanyan_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：test_houtai/robot/img/bxyh_zhejiang_password_yzm_duanyan_{start_time}.png")
        assert toast_element.text == "密码已修改", "密码提交Toast != 密码已修改"
        logger.debug("执行断言：验证码发送断言通过,响应结果： %s", toast_element_text)

        sleep(5)

        hd_current_url = driver.current_url
        logger.debug("当前回调页面的 URL 是： %s", hd_current_url)
        assert hd_current_url == fw_current_url, "当前页面链接未正确回调"
        hd_url_element_text = "正确完成回调"
        logger.debug("执行断言：地址断言通过,响应结果： %s", hd_url_element_text)


        current_time = datetime.now()
        end_time = datetime.now()
        oktime = end_time - start_time
        total_seconds = oktime.total_seconds()  # 转换为秒
        formatted_seconds = f"{total_seconds:.2f}"  # 保留两位小数
        # 格式化为指定格式：yyyy-mm-dd hh24:mi:ss
        formatted_time = current_time.strftime('%Y-%m-%d %H:%M:%S')
        return {
                    "title": name,
                    "duanyan": f"①跳转页面断言通过,响应结果：{tz_url_element_text} ②短信发送断言通过,响应结果：{toast_element_text} ③回调地址断言通过,响应结果：{hd_url_element_text}",
                    "success": "true",
                    "oktime": formatted_seconds,
                    "datetime": formatted_time,
                    "message":"通过"
                }

    except AssertionError as e:
        end_time = datetime.now()
        oktime = end_time - start_time
        total_seconds = oktime.total_seconds()  # 转换为秒
        formatted_seconds = f"{total_seconds:.2f}"  # 保留两位小数
        # 格式化为指定格式：yyyy-mm-dd hh24:mi:ss
        formatted_time = end_time.strftime('%Y-%m-%d %H:%M:%S')
        if 'submit_element_text' not in locals():
            if 'toast_element_text' not in locals():
                shibaijieguo = "短信发送超时"
            else:
                shibaijieguo = toast_element_text
        else:
            shibaijieguo = hd_url_element_text

        return {
                "title": name,
                "duanyan": f"提交授权断言不通过,响应结果：{shibaijieguo}",
                "success": "false",
                "oktime": formatted_seconds,
                "datetime": formatted_time,
                "message":"不通过"
            }

    except TypeError as e:
        end_time = datetime.now()
        oktime = end_time - start_time
        total_seconds = oktime.total_seconds()  # 转换为秒
        formatted_seconds = f"{total_seconds:.2f}"  # 保留两位小数
        # 格式化为指定格式：yyyy-mm-dd hh24:mi:ss
        formatted_time = end_time.strftime('%Y-%m-%d %H:%M:%S')
        if 'submit_element_text' not in locals():
            if 'toast_element_text' not in locals():
                shibaijieguo = "短信发送超时"
            else:
                shibaijieguo = toast_element_text
        else:
            shibaijieguo = hd_url_element_text

        return {
                "title": name,
                "duanyan": f"提交授权断言不通过,响应结果：{shibaijieguo}",
                "success": "false",
                "oktime": formatted_seconds,
                "datetime": formatted_time,
                "message":"不通过"
            }

    except Exception as e:
        end_time = datetime.now()
        oktime = end_time - start_time
        total_seconds = oktime.total_seconds()  # 转换为秒
        formatted_seconds = f"{total_seconds:.2f}"  # 保留两位小数
        # 格式化为指定格式：yyyy-mm-dd hh24:mi:ss
        formatted_time = end_time.strftime('%Y-%m-%d %H:%M:%S')
        if 'submit_element_text' not in locals():
            if 'toast_element_text' not in locals():
                shibaijieguo = "短信发送超时"
            else:
                shibaijieguo = toast_element_text
        else:
            shibaijieguo = hd_url_element_text

        return {
                "title": name,
                "duanyan": f"提交授权断言不通过,响应结果：{shibaijieguo}",
                "success": "false",
                "oktime": formatted_seconds,
                "datetime": formatted_time,
                "message":"不通过"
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


