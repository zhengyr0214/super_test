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

zj_zkg = "True"
getNSRJCXX = "True"
getNSRJCXX_response_data_zdy = ""
getNSRZGXX = "True"
getNSRZGXX_response_data_zdy = ""
getBGXX = "True"
getBGXX_response_data_zdy = ""
getTZFXX = "True"
getTZFXX_response_data_zdy = ""
getZZJGXX = "True"
getZZJGXX_response_data_zdy = ""
getFZJGXX = "True"
getFZJGXX_response_data_zdy = ""
getQYXYJB = "True"
getQYXYJB_response_data_zdy = ""
getSBXX = "True"
getSBXX_response_data_zdy = ""
getYBNSRSBXX = "True"
getYBNSRSBXX_response_data_zdy = ""
getXGMNSRSBXX = "True"
getXGMNSRSBXX_response_data_zdy = ""
getYJSK = "True"
getYJSK_response_data_zdy = ""
getJKSXX = "True"
getJKSXX_response_data_zdy = ""
getWSZXX = "True"
getWSZXX_response_data_zdy = ""
getCWKJZDBAXX = "True"
getCWKJZDBAXX_response_data_zdy = ""
getZLBSCJXX = "True"
getZLBSCJXX_response_data_zdy = ""
getQYZCFZXX_N = "True"
getQYZCFZXX_N_response_data_zdy = ""
getYBQYZCFZXX = "True"
getYBQYZCFZXX_response_data_zdy = ""
getXQYZCFZXX = "True"
getXQYZCFZXX_response_data_zdy = ""
getQYLRXX_N = "True"
getQYLRXX_N_response_data_zdy = ""
getXQYLRXX = "True"
getXQYLRXX_response_data_zdy = ""
getXQYLRNBXX = "True"
getXQYLRNBXX_response_data_zdy = ""
getQYXJLLXX_N = "True"
getQYXJLLXX_N_response_data_zdy = ""
getYBQYXJLLXX = "True"
getYBQYXJLLXX_response_data_zdy = ""
getXQYXJLLXX = "True"
getXQYXJLLXX_response_data_zdy = ""
getWFXWDJXX = "True"
getWFXWDJXX_response_data_zdy = ""
getJCAJXX = "True"
getJCAJXX_response_data_zdy = ""
getQSXX = "True"
getQSXX_response_data_zdy = ""
getYBQYLRXX = "True"
getYBQYLRXX_response_data_zdy = ""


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