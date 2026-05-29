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


# 定义 ZiyanState 类
class ZiyanState:
    def __init__(self):
        self.zy_zkg = "True"
        self.zy_kyxkg = "True"
        self.zy_applykg = "True"
        self.zy_submitkg = "True"
        self.zy_sendMobileCodekg = "True"
        self.zy_codesubmitkg = "True"
        self.zy_querykg = "True"
        self.zy_diqu = None
        self.zy_sjh = '131****0424'
        self.zy_querykg_response_data_zdy = ""
        self.zy_codesubmitkg_response_data_zdy = ""
        self.zy_sendMobileCodekg_response_data_zdy = ""
        self.zy_applykg_response_data_zdy = ""
        self.zy_kyxkg_response_data_zdy = ""
        self.zy_submitkg_response_data_zdy = ""

# 创建 ZiyanState 类的实例
ziyan_state = ZiyanState()

ziyan = ziyan_state

# 定义 bianliang 函数
def bianliang(key, value):
    # 检查传入的变量名是否存在于 ziyan_state 实例中
    logger.debug("进入bianliang方法,传入的键为：%s,传入的变量值为：%s",key,value)
    if hasattr(ziyan_state, key):
        # 修改实例变量的值
        setattr(ziyan_state, key, value)
        logger.info(f"变量 {key} 赋值为 {value}")
        return getattr(ziyan_state, key)
    else:
        logger.info("不存在的变量名：%s", key)
        return None
