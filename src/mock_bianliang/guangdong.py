import logging


# 创建日志记录器
logger = logging.getLogger(__name__)
# 设置日志级别
logger.setLevel(logging.DEBUG)
# 创建日志处理器（输出到控制台）
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.DEBUG)
# 创建日志处理器（输出到文件）
file_handler = logging.FileHandler('app.txt.log')
file_handler.setLevel(logging.DEBUG)

# 设置日志格式
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
console_handler.setFormatter(formatter)
file_handler.setFormatter(formatter)

# 将日志处理器添加到记录器
logger.addHandler(console_handler)
logger.addHandler(file_handler)

gd_zkg = 'True'
proNsrJrCpYyxx = "True"
proNsrJrCpYyxx_response_data_zdy = ""
proNsrNsrsqzt = "True"
proNsrNsrsqzt_response_data_zdy = ""
proNsrSqSsxx = "True"
proNsrSqSsxx_response_data_zdy = ""


def bianliang(bl, abc):
    # 使用 globals() 获取全局变量字典
    global_vars = globals()
    # 检查传入的变量名是否存在于全局变量中
    if bl in global_vars:
        # 修改全局变量的值
        global_vars[bl] = abc
        logging.info(f"变量 {bl} 赋值为 {abc}")
        return global_vars[bl]
    else:
        logging.info("不存在的变量名")
        return None