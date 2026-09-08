from flask import request, render_template
import logging
from config.logging_config import setup_logging

# 在程序最开始配置日志
setup_logging(
    log_level=logging.DEBUG,
    log_dir="logs",
    console_output=True,
    file_output=True
)

logger = logging.getLogger(__name__)
from .mock_logger import log_change


DEFAULT_AREA = 'default'
SUPPORTED_AREAS = [
    'default',
    'anhui', 'beijing', 'chongqing', 'dalian', 'fujian', 'gansu',
    'guangdong', 'guangxi', 'guizhou', 'hainan', 'hebei', 'heilongjiang',
    'henan', 'hubei', 'hunan', 'jiangsu', 'jiangxi', 'jilin', 'liaoning',
    'neimenggu', 'ningbo', 'ningxia', 'qingdao', 'qinghai', 'shaanxi',
    'shandong', 'shanghai', 'shanxi', 'shenzhen', 'sichuan', 'tianjin',
    'xiamen', 'xinjiang', 'xizang', 'yunnan', 'zhejiang',
]
AREA_ALIASES = {
    'default': 'default',
    'js': 'jiangsu', 'jiangsu': 'jiangsu', '江苏': 'jiangsu', '江苏省': 'jiangsu',
    'zj': 'zhejiang', 'zhejiang': 'zhejiang', '浙江': 'zhejiang', '浙江省': 'zhejiang',
    'gd': 'guangdong', 'guangdong': 'guangdong', '广东': 'guangdong', '广东省': 'guangdong',
    'sz': 'shenzhen', 'shenzhen': 'shenzhen', '深圳': 'shenzhen', '深圳市': 'shenzhen',
    'bj': 'beijing', 'beijing': 'beijing', '北京': 'beijing', '北京市': 'beijing',
    'tj': 'tianjin', 'tianjin': 'tianjin', '天津': 'tianjin', '天津市': 'tianjin',
    'sh': 'shanghai', 'shanghai': 'shanghai', '上海': 'shanghai', '上海市': 'shanghai',
    'cq': 'chongqing', 'chongqing': 'chongqing', '重庆': 'chongqing', '重庆市': 'chongqing',
    'hebei': 'hebei', '河北': 'hebei', '河北省': 'hebei',
    'shanxi': 'shanxi', '山西': 'shanxi', '山西省': 'shanxi',
    'neimenggu': 'neimenggu', 'innermongolia': 'neimenggu', 'inner_mongolia': 'neimenggu', 'nm': 'neimenggu', '内蒙古': 'neimenggu', '内蒙古自治区': 'neimenggu',
    'liaoning': 'liaoning', '辽宁': 'liaoning', '辽宁省': 'liaoning',
    'jilin': 'jilin', '吉林': 'jilin', '吉林省': 'jilin',
    'heilongjiang': 'heilongjiang', '黑龙江': 'heilongjiang', '黑龙江省': 'heilongjiang',
    'anhui': 'anhui', '安徽': 'anhui', '安徽省': 'anhui',
    'fujian': 'fujian', '福建': 'fujian', '福建省': 'fujian',
    'jiangxi': 'jiangxi', '江西': 'jiangxi', '江西省': 'jiangxi',
    'shandong': 'shandong', '山东': 'shandong', '山东省': 'shandong',
    'henan': 'henan', '河南': 'henan', '河南省': 'henan',
    'hubei': 'hubei', '湖北': 'hubei', '湖北省': 'hubei',
    'hunan': 'hunan', '湖南': 'hunan', '湖南省': 'hunan',
    'guangxi': 'guangxi', '广西': 'guangxi', '广西壮族自治区': 'guangxi',
    'hainan': 'hainan', '海南': 'hainan', '海南省': 'hainan',
    'sichuan': 'sichuan', '四川': 'sichuan', '四川省': 'sichuan',
    'guizhou': 'guizhou', '贵州': 'guizhou', '贵州省': 'guizhou',
    'yunnan': 'yunnan', '云南': 'yunnan', '云南省': 'yunnan',
    'xizang': 'xizang', '西藏': 'xizang', '西藏自治区': 'xizang',
    'shaanxi': 'shaanxi', '陕西': 'shaanxi', '陕西省': 'shaanxi',
    'gansu': 'gansu', '甘肃': 'gansu', '甘肃省': 'gansu',
    'qinghai': 'qinghai', '青海': 'qinghai', '青海省': 'qinghai',
    'ningxia': 'ningxia', '宁夏': 'ningxia', '宁夏回族自治区': 'ningxia',
    'xinjiang': 'xinjiang', '新疆': 'xinjiang', '新疆维吾尔自治区': 'xinjiang',
    'ningbo': 'ningbo', '宁波': 'ningbo', '宁波市': 'ningbo',
    'xiamen': 'xiamen', '厦门': 'xiamen', '厦门市': 'xiamen',
    'qingdao': 'qingdao', '青岛': 'qingdao', '青岛市': 'qingdao',
    'dalian': 'dalian', '大连': 'dalian', '大连市': 'dalian',
}
BASE_KEYS = [
    'ysrpa_zkg',
    'ysrpa_submit',
    'ysrpa_sendSmsCode',
    'ysrpa_submitSmsCode',
    'ysrpa_getPhoneNumberSecond',
    'ysrpa_sendSmsCodeSecond',
    'ysrpa_submitSmsCodeSecond',
    'ysrpa_confirmAuth',
]
CUSTOM_KEYS = [
    'ysrpa_submit_custom_response_data_zdy',
    'ysrpa_sendSmsCode_custom_response_data_zdy',
    'ysrpa_submitSmsCode_custom_response_data_zdy',
    'ysrpa_getPhoneNumberSecond_custom_response_data_zdy',
    'ysrpa_sendSmsCodeSecond_custom_response_data_zdy',
    'ysrpa_submitSmsCodeSecond_custom_response_data_zdy',
    'ysrpa_confirmAuth_custom_response_data_zdy',
]
ALL_CONFIG_KEYS = BASE_KEYS + CUSTOM_KEYS


def normalize_area_code(area):
    area_text = str(area or '').strip().lower()
    if not area_text:
        return DEFAULT_AREA
    compact = area_text.replace('_', '').replace('-', '').replace(' ', '')
    return AREA_ALIASES.get(compact, AREA_ALIASES.get(area_text, area_text))

class AuthState:
    def __init__(self):
        self.ysrpa_zkg = "True"
        self.ysrpa_submit = "True"
        self.ysrpa_sendSmsCode = "True"
        self.ysrpa_submitSmsCode = "True"
        self.ysrpa_getPhoneNumberSecond = "True"
        self.ysrpa_sendSmsCodeSecond = "True"
        self.ysrpa_submitSmsCodeSecond = "True"
        self.ysrpa_confirmAuth = "True"
        self.ysrpa_submit_custom_response_data_zdy = ""
        self.ysrpa_sendSmsCode_custom_response_data_zdy = ""
        self.ysrpa_submitSmsCode_custom_response_data_zdy = ""
        self.ysrpa_getPhoneNumberSecond_custom_response_data_zdy = ""
        self.ysrpa_sendSmsCodeSecond_custom_response_data_zdy = ""
        self.ysrpa_submitSmsCodeSecond_custom_response_data_zdy = ""
        self.ysrpa_confirmAuth_custom_response_data_zdy = ""
        self.area_overrides = {}

    def normalize_area(self, area):
        return normalize_area_code(area)

    def _resolve_area_value(self, key, area):
        area_key = self.normalize_area(area)
        if area_key != DEFAULT_AREA:
            bucket = self.area_overrides.get(area_key, {})
            if key in bucket:
                return bucket.get(key)
        return getattr(self, key, '')

    def get_area_snapshot(self, area):
        area_key = self.normalize_area(area)
        snapshot = {}
        for key in ALL_CONFIG_KEYS:
            snapshot[key] = self._resolve_area_value(key, area_key)
        snapshot['config_area'] = area_key
        return snapshot

    def bianliang(self, key, value, area=None):
        area_key = self.normalize_area(area)
        logger.info("变量赋值-开始处理,地区：%s,传入KYE为：%s,VALUS为：%s", area_key, key, value)
        try:
            if hasattr(self, key):
                old_value = self._resolve_area_value(key, area_key)
                if area_key == DEFAULT_AREA:
                    setattr(self, key, value)
                else:
                    bucket = self.area_overrides.setdefault(area_key, {})
                    bucket[key] = value
                logger.info("变量赋值-处理完成！地区:%s 变量KEY:%s赋值为:%s", area_key, key, value)
                if str(old_value) != str(value):
                    changed_key = key if area_key == DEFAULT_AREA else f"{area_key}.{key}"
                    log_change("ya", changed_key, old_value, value)
                return self._resolve_area_value(key, area_key)
            else:
                logger.warning("变量赋值-处理异常！不存在的变量名：%s", key)
                return None
        except Exception as e:
            logger.error("变量赋值-捕获异常！异常原因为：%s", e)
            return "程序出错了！"

Auth_State = AuthState()

def kaig_ysrpa_auth():
    try:
        config_area = Auth_State.normalize_area(request.values.get('config_area') or request.args.get('area'))
        if request.method == 'POST':
            if 'ysrpa_zkg' in request.form:
                ysrpa_zkg = request.form['ysrpa_zkg']
                Auth_State.bianliang("ysrpa_zkg", ysrpa_zkg, area=config_area)
            if 'ysrpa_submit' in request.form:
                ysrpa_submit = str(request.form['ysrpa_submit'])
                Auth_State.bianliang("ysrpa_submit", ysrpa_submit, area=config_area)
                ysrpa_submit_response_data_zdy = request.form['ysrpa_submit_custom_response']
                print(ysrpa_submit_response_data_zdy)
                Auth_State.bianliang("ysrpa_submit_custom_response_data_zdy", ysrpa_submit_response_data_zdy, area=config_area)
            if 'ysrpa_sendSmsCode' in request.form:
                ysrpa_sendSmsCode = str(request.form['ysrpa_sendSmsCode'])
                Auth_State.bianliang("ysrpa_sendSmsCode", ysrpa_sendSmsCode, area=config_area)
                ysrpa_sendSmsCode_response_data_zdy = request.form['ysrpa_sendSmsCode_custom_response']
                Auth_State.bianliang("ysrpa_sendSmsCode_custom_response_data_zdy", ysrpa_sendSmsCode_response_data_zdy, area=config_area)
            if 'ysrpa_submitSmsCode' in request.form:
                ysrpa_submitSmsCode = str(request.form['ysrpa_submitSmsCode'])
                Auth_State.bianliang("ysrpa_submitSmsCode", ysrpa_submitSmsCode, area=config_area)
                ysrpa_submitSmsCode_response_data_zdy = request.form['ysrpa_submitSmsCode_custom_response']
                Auth_State.bianliang("ysrpa_submitSmsCode_custom_response_data_zdy", ysrpa_submitSmsCode_response_data_zdy, area=config_area)
            if 'ysrpa_getPhoneNumberSecond' in request.form:
                ysrpa_getPhoneNumberSecond = str(request.form['ysrpa_getPhoneNumberSecond'])
                Auth_State.bianliang("ysrpa_getPhoneNumberSecond", ysrpa_getPhoneNumberSecond, area=config_area)
                ysrpa_getPhoneNumberSecond_response_data_zdy = request.form['ysrpa_getPhoneNumberSecond_custom_response']
                Auth_State.bianliang("ysrpa_getPhoneNumberSecond_custom_response_data_zdy", ysrpa_getPhoneNumberSecond_response_data_zdy, area=config_area)
            if 'ysrpa_sendSmsCodeSecond' in request.form:
                ysrpa_sendSmsCodeSecond = str(request.form['ysrpa_sendSmsCodeSecond'])
                Auth_State.bianliang("ysrpa_sendSmsCodeSecond", ysrpa_sendSmsCodeSecond, area=config_area)
                ysrpa_sendSmsCodeSecond_response_data_zdy = request.form['ysrpa_sendSmsCodeSecond_custom_response']
                Auth_State.bianliang("ysrpa_sendSmsCodeSecond_custom_response_data_zdy", ysrpa_sendSmsCodeSecond_response_data_zdy, area=config_area)
            if 'ysrpa_submitSmsCodeSecond' in request.form:
                ysrpa_submitSmsCodeSecond = str(request.form['ysrpa_submitSmsCodeSecond'])
                Auth_State.bianliang("ysrpa_submitSmsCodeSecond", ysrpa_submitSmsCodeSecond, area=config_area)
                ysrpa_submitSmsCodeSecond_response_data_zdy = request.form['ysrpa_submitSmsCodeSecond_custom_response']
                Auth_State.bianliang("ysrpa_submitSmsCodeSecond_custom_response_data_zdy", ysrpa_submitSmsCodeSecond_response_data_zdy, area=config_area)
            if 'ysrpa_confirmAuth' in request.form:
                ysrpa_confirmAuth = str(request.form['ysrpa_confirmAuth'])
                Auth_State.bianliang("ysrpa_confirmAuth", ysrpa_confirmAuth, area=config_area)
                ysrpa_confirmAuth_response_data_zdy = request.form['ysrpa_confirmAuth_custom_response']
                Auth_State.bianliang("ysrpa_confirmAuth_custom_response_data_zdy", ysrpa_confirmAuth_response_data_zdy, area=config_area)

        snapshot = Auth_State.get_area_snapshot(config_area)
        config_area = snapshot.get('config_area', DEFAULT_AREA)

        return render_template(
            'ysrpa_auth.html',
            config_area=config_area,
            supported_areas=SUPPORTED_AREAS,
            ysrpa_zkg=snapshot.get('ysrpa_zkg'),
            ysrpa_submit=snapshot.get('ysrpa_submit'),
            ysrpa_sendSmsCode=snapshot.get('ysrpa_sendSmsCode'),
            ysrpa_submitSmsCode=snapshot.get('ysrpa_submitSmsCode'),
            ysrpa_getPhoneNumberSecond=snapshot.get('ysrpa_getPhoneNumberSecond'),
            ysrpa_sendSmsCodeSecond=snapshot.get('ysrpa_sendSmsCodeSecond'),
            ysrpa_submitSmsCodeSecond=snapshot.get('ysrpa_submitSmsCodeSecond'),
            ysrpa_confirmAuth=snapshot.get('ysrpa_confirmAuth'),
            ysrpa_submit_custom=snapshot.get('ysrpa_submit_custom_response_data_zdy'),
            ysrpa_sendSmsCode_custom=snapshot.get('ysrpa_sendSmsCode_custom_response_data_zdy'),
            ysrpa_submitSmsCode_custom=snapshot.get('ysrpa_submitSmsCode_custom_response_data_zdy'),
            ysrpa_getPhoneNumberSecond_custom=snapshot.get('ysrpa_getPhoneNumberSecond_custom_response_data_zdy'),
            ysrpa_sendSmsCodeSecond_custom=snapshot.get('ysrpa_sendSmsCodeSecond_custom_response_data_zdy'),
            ysrpa_submitSmsCodeSecond_custom=snapshot.get('ysrpa_submitSmsCodeSecond_custom_response_data_zdy'),
            ysrpa_confirmAuth_custom=snapshot.get('ysrpa_confirmAuth_custom_response_data_zdy'),
        )
    except Exception as e:
        logger.error("获取开关状态-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def get_auth_kaig(var_name, area=None):
    logger.debug("获取开关变量值-开始处理")
    try:
        area_key = Auth_State.normalize_area(area)
        response = Auth_State._resolve_area_value(var_name, area_key)
        logger.debug("获取开关变量值-处理完成！地区:%s 传入KYE为：%s,VALUS为：%s", area_key, var_name, response)
        return response
    except Exception as e:
        logger.error("获取开关变量值-捕获异常！异常原因为：%s", e)
        return "程序出错了！"
