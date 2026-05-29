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


# -*- coding: utf-8 -*-
sz_zkg = "True"
sz_kyxkg = "True"
sz_applykg = "True"
sz_submitkg = "True"
sz_sendMobileCodekg = "True"
sz_codesz_submitkg = "True"
sz_querykg = "True"
sz_diqu = None
sz_diqu_list = ["JIANGSU","NINGBO","SHANGHAI","FUJIAN","JIANGSU","SHENZHEN"]
sz_sjh = '131****0424'
sz_querykg_response_data_zdy = ""
sz_codesz_submitkg_response_data_zdy = ""
sz_sendMobileCodekg_response_data_zdy = ""
bgdjxx_data = None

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