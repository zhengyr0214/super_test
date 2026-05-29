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


# 定义 ShouzhanState 类
class ShouzhanState:
    def __init__(self):
        self.sz_zkg = "True"
        self.sz_kyxkg = "True"
        self.sz_applykg = "True"
        self.sz_submitkg = "True"
        self.sz_sendMobileCodekg = "True"
        self.sz_codesubmitkg = "True"
        self.sz_querykg = "True"
        self.sz_diqu = None
        self.sz_sjh = '131****0424'
        self.sz_querykg_response_data_zdy = ""
        self.sz_codesubmitkg_response_data_zdy = ""
        self.sz_sendMobileCodekg_response_data_zdy = ""
        self.sz_applykg_response_data_zdy = ""
        self.sz_kyxkg_response_data_zdy = ""
        self.sz_submitkg_response_data_zdy = ""

# 创建 ShouzhanState 类的实例
shouzhan_state = ShouzhanState()

shouzhan = shouzhan_state

# 定义 bianliang 函数
def bianliang(key, value):
    # 检查传入的变量名是否存在于 shouzhan_state 实例中
    logger.debug("进入bianliang方法,传入的键为：%s,传入的变量值为：%s",key,value)
    if hasattr(shouzhan_state, key):
        # 修改实例变量的值
        setattr(shouzhan_state, key, value)
        logger.info(f"变量 {key} 赋值为 {value}")
        return getattr(shouzhan_state, key)
    else:
        logger.info("不存在的变量名：%s", key)
        return None
