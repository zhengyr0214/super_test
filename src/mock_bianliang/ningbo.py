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
nb_zkg = 'True'
qysqxxQuery = "True"
qysqxxQuery_response_data_zdy = ""
nsrjcxxQuery = "True"
nsrjcxxQuery_response_data_zdy = ""
nsrxxkzQuery = "True"
nsrxxkzQuery_response_data_zdy = ""
pzjgxxQuery = "True"
pzjgxxQuery_response_data_zdy = ""
bgdjmxQuery = "True"
bgdjmxQuery_response_data_zdy = ""
tzfxxQuery = "True"
tzfxxQuery_response_data_zdy = ""
fzjgxxQuery = "True"
fzjgxxQuery_response_data_zdy = ""
sbxxQuery = "True"
sbxxQuery_response_data_zdy = ""
ybnsrQuery = "True"
ybnsrQuery_response_data_zdy = ""
xgmnsrQuery = "True"
xgmnsrQuery_response_data_zdy = ""
zlbscjbQuery = "True"
zlbscjbQuery_response_data_zdy = ""
qyzcfzbQuery = "True"
qyzcfzbQuery_response_data_zdy = ""
qylrbQuery = "True"
qylrbQuery_response_data_zdy = ""
ybqyzcfzbQuery = "True"
ybqyzcfzbQuery_response_data_zdy = ""
ybqylrbQuery = "True"
ybqylrbQuery_response_data_zdy = ""
xqyzcfzbQuery = "True"
xqyzcfzbQuery_response_data_zdy = ""
xqylrbQuery = "True"
xqylrbQuery_response_data_zdy = ""
xqylrbnbQuery = "True"
xqylrbnbQuery_response_data_zdy = ""
qyzsxxQuery = "True"
qyzsxxQuery_response_data_zdy = ""
xydjQuery = "True"
xydjQuery_response_data_zdy = ""
qyqsxxQuery = "True"
qyqsxxQuery_response_data_zdy = ""
qywfwzQuery = "True"
qywfwzQuery_response_data_zdy = ""
gtscjynssbQuery = "True"
gtscjynssbQuery_response_data_zdy = ""
ajxxQuery = "True"
ajxxQuery_response_data_zdy = ""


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