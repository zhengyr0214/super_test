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
from selenium.common.exceptions import TimeoutException
import unittest
import json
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

name = "WEB_百信银行_江苏银税RPA授权"


def run_bxyh_jiangsu_ysrpa_test():
    driver = None
    now = datetime.now()
    try:
        start_time = datetime.now()
        driver_path = "/home/tdops/python/super_test_new/geckodriver"  # 替换为您的 msedgedriver 路径
        # 创建 Service 对象
        logger.info("正在创建Service对象...")
        service = Service(driver_path)
        logger.info("Service对象创建成功")
        # 配置 Firefox 浏览器选项
        options = Options()
        options.add_argument("--headless")  # 启用无窗口模式
        options.add_argument("--disable-gpu")  # 禁用 GPU 加速
        options.add_argument("--no-sandbox")  # 适用于某些服务器环境
        options.add_argument("--disable-dev-shm-usage")  # 解决资源问题
        #options.add_argument("--headless=new")  # Edge 109+ 版本需要这个参数
        # 启动 Firefox 浏览器
        logger.info("正在启动Firefox浏览器...")
        driver = webdriver.Firefox(service=service, options=options)
        logger.info("Firefox浏览器启动成功")
        #driver = webdriver.Edge(service=service,options=options) 无头模式
        driver.get("http://test.shujiankeji.cn/xjian-tas-ui/pages/index/skipPageTwo?appId=5d6f1bdc32ca4014b2c90596355cbc4b&timestamp=1744791827304&version=1.0&content=zJ4ATbwXKVv7YweN36msAklF0%2FWAvxKdTi493F8VNtUNuuY5xxDKXKNn1HQVP2YAbl4Fyu6fNoU2Yg84Ln0u1UUhv%2B%2FhbyobLck2YJ3BFHPs5mEkdUXO7Zfrn8fR34n3MNoRhEwue%2Bqv4X0%2F%2F6FGJrPs%2FaNS57JGGlziiu2NlLSUST%2FrK9ZUXgaFK1swk8rTVFkIrB8okN3oe%2BCUn9o%2BJg%3D%3D&sign=09c6c72e7682df9f6adff88b15ef6e939409a34049a562df34052a48d87b7d5c")
        logger.debug("执行动作：访问授权页面")
        driver.save_screenshot(f'robot/img/bxyh_rpa_request_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：robot/img/bxyh_rpa_request_{start_time}.png")
        driver.maximize_window()
        logger.debug("执行动作：浏览器最大化")
        driver.save_screenshot(f'robot/img/bxyh_rpa_max_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：robot/img/bxyh_rpa_max_{start_time}.png")
        # 找到用户名和密码输入框
        nsrsbh_field = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH,"//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view[1]/uni-view[2]/uni-view/uni-view[1]/uni-view[1]/uni-input/div/input")))
        nsrsbh_field.send_keys("91320118MA1WCA1748")
        logger.debug("执行动作：输入税号")
        driver.save_screenshot(f'robot/img/bxyh_rpa_nsrsbh_input_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：robot/img/bxyh_rpa_nsrsbh_input_{start_time}.png")
        username_field = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH,"//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view[1]/uni-view[2]/uni-view/uni-view[1]/uni-view[2]/uni-input/div/input")))
        username_field.send_keys("411421198906272019")
        logger.debug("执行动作：输入身份证号码")
        driver.save_screenshot(f'robot/img/bxyh_rpa_username_input_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：robot/img/bxyh_rpa_username_input_{start_time}.png")
        password_field = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH,"//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view[1]/uni-view[2]/uni-view/uni-view[1]/uni-view[3]/uni-input/div/input")))
        password_field.send_keys("13066668888")
        logger.debug("执行动作：输入手机号")
        driver.save_screenshot(f'robot/img/bxyh_rpa_password_input_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：robot/img/bxyh_rpa_password_input_{start_time}.png")
        yzm_button = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH,"//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view[1]/uni-view[2]/uni-view/uni-view[1]/uni-view[4]/uni-view")))
        yzm_button.click()
        logger.debug("执行动作：点击【获取验证码】")
        driver.save_screenshot(f'robot/img/bxyh_rpa_yzm_button_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：robot/img/bxyh_rpa_yzm_button_{start_time}.png")
        toast_locator = (By.XPATH,"//*[@id='u-a-t']/uni-toast/div/p")
        WebDriverWait(driver, 5).until(EC.text_to_be_present_in_element(toast_locator,"发送成功"))
        toast_element = driver.find_element(*toast_locator)
        toast_element_text = toast_element.text
        driver.save_screenshot(f'robot/img/bxyh_rpa_yzm_duanyan_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：robot/img/bxyh_rpa_yzm_duanyan_{start_time}.png")
        assert toast_element.text == "发送成功", "发送验证码Toast != 发送成功"
        logger.debug("执行断言：验证码发送断言通过,响应结果： %s",toast_element_text)
        submityzm_field = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH,"//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view[1]/uni-view[2]/uni-view/uni-view[1]/uni-view[4]/uni-input/div/input")))
        submityzm_field.send_keys("123456")
        logger.debug("执行动作：输入验证码")
        driver.save_screenshot(f'robot/img/bxyh_rpa_submityzm_input_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：robot/img/bxyh_rpa_submityzm_input_{start_time}.png")
        login_button = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH,"//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view[1]/uni-view[2]/uni-view/uni-view[2]/uni-view/uni-button")))
        login_button.click()
        logger.debug("执行动作：点击【授权】")
        driver.save_screenshot(f'robot/img/bxyh_rpa_login_button_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：robot/img/bxyh_rpa_login_button_{start_time}.png")
        ok_locator = (By.XPATH,"//*[@id='app']/uni-app/uni-page/uni-page-wrapper/uni-page-body/uni-view/uni-view/uni-view/uni-view[2]")
        WebDriverWait(driver, 30).until(EC.text_to_be_present_in_element(ok_locator, "授权成功！"))
        submit_element = driver.find_element(*ok_locator)
        submit_element_text = submit_element.text
        driver.save_screenshot(f'robot/img/bxyh_rpa_tjsq_duanyan_{start_time}.png')  # 保存截图
        logger.debug(f"保存截图：robot/img/bxyh_rpa_tjsq_duanyan_{start_time}.png")
        assert submit_element.text == "授权成功！", "授权结果 != 授权成功！"
        logger.debug("执行断言：授权结果断言通过,响应结果： %s", submit_element_text)
        current_time = datetime.now()
        end_time = datetime.now()
        oktime = end_time - start_time
        total_seconds = oktime.total_seconds()  # 转换为秒
        formatted_seconds = f"{total_seconds:.2f}"  # 保留两位小数
        # 格式化为指定格式：yyyy-mm-dd hh24:mi:ss
        formatted_time = current_time.strftime('%Y-%m-%d %H:%M:%S')
        return {
                    "title": name,
                    "duanyan": f"①银税RPA短信发送断言通过,响应结果：{toast_element_text} ②授权结果断言通过,响应结果：{submit_element_text}",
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
            shibaijieguo = submit_element_text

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
            shibaijieguo = submit_element_text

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
            shibaijieguo = submit_element_text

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



