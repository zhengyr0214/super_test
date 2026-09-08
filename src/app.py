# -*- coding: utf-8 -*-
from flask import Flask, session,request,render_template,jsonify,Response,send_file
from datetime import datetime, timedelta
import os
from functools import wraps
import datetime
import logging

from services.aikef import aikef_index,run_aichat
from mock_kg.rpa_shouzhan import rpa_shouzhan
from services.anli import get_anlilist,download_anlifile,upload_anlifile,get_folders,create_folder
from services.bug import get_buglist,add_bug,update_bug,import_excel
from services.robot import run_robot,get_robotlogs,list_robot_scripts
from mock_kg.ysrpa_zhejiang import kaig_rpays_zhejiang
from mock_kg.ysrpa_jiangsu import kaig_rpays_jiangsu
from mock_kg.yh_qilu import kaig_yh_qilu
from mock_kg.yh_jincheng import kaig_yh_jincheng
from services.count import get_files_in_directory,count_expected_results,post_banben,post_xuqiu,post_wendang,load_bugs,get_stats,get_api_count
from services.testjih import add_plan,get_planlist,post_testjihua_banben,post_testjihua_xuqiu,post_testjihua_anli,post_testjihua_renyuan,delete_plan,update_plan,validate_plan_completion,complete_plan_with_actions,download_plan_report
from services.xuqiu import get_requirements,add_requirements,get_requirements_xq,update_requirements_xq,download_attachment,get_versions,add_versions,get_versions_xq,update_versions_xq,get_banks,add_banks,get_banks_xq,update_banks_xq,delete_requirement_attachment,upload_requirement_attachment
from services.wiki import get_banklist,add_banklist,add_word,get_documents, update_document, import_word, delete_document, export_document
from services.sendQx import new_send_to_kafka,open_msg,run_kafka_main,inst_xc_origin,upload_s3_file,sele_xc_qx_records,get_kafka_logs
from services.mock_rpa_sz_xiadan import rpa_shouzhan_apply
from services.mock_rpa_sz_tijiao import rpa_shouzhan_submit
from services.mock_rpa_sz_fasongduanxin import rpa_shouzhan_sendMobileCode
from services.mock_rpa_sz_lunxun import rpa_shouzhan_query
from services.mock_rpa_sz_yzmtj import rpa_shouzhan_codeSubmit
from services.mock_ysrpa_get_sms_code_3300 import get_sms_code_3300
from services.mock_ysrpa_login_3300 import get_login_3300
from services.mock_ysrpa_get_sms_code_3200 import get_sms_code_3200
from services.mock_ysrpa_login_3200 import get_login_3200
from services.login import require_login,houtai_login,houtai_logout,houtai_check_session,houtai_update_config,houtai_get_auth_logs
from services.deepseek_service import run_deepseek,download_file,aids_index
from services.ab_compare_bridge import ab_compare_index, proxy_ab_compare
from mock_kg.rpa_ziyan import rpa_ziyan
from mock_kg.ziyan_logger import log_call
from mock_kg.mock_logger import log_call as log_mock_call

from services.mock_rpa_zy_xiadan import rpa_ziyan_apply
from services.mock_rpa_zy_tijiao import rpa_ziyan_submit,send_nsrsbh
from services.mock_rpa_zy_fasongduanxin import rpa_ziyan_sendMobileCode
from services.mock_rpa_zy_lunxun import rpa_ziyan_query
from services.mock_rpa_zy_yzmtj import rpa_ziyan_codeSubmit
from services.mock_rpa_sz_tijiao import *
from config.logging_config import setup_logging
from services.mock_ysrpa_auth import ysrpa_submit,ysrpa_sendSmsCode,ysrpa_submitSmsCode,ysrpa_getPhoneNumberSecond,ysrpa_sendSmsCodeSecond,ysrpa_submitSmsCodeSecond,ysrpa_confirmAuth
from mock_kg.ysrpa_auth import kaig_ysrpa_auth
from services.mock_rpa_qxy import login_qxy,submitValidCode_qxy
from mock_kg.rpa_qxy import kaig_rpa_qxy
from services.phone import get_httplist,add_http,dele_http,update_http,get_folder_data,add_folder,update_folder,delete_folder,move_window
from services.xmind import get_projects,get_project,get_project_stats,get_test_case,update_test_case_status,update_test_case_notes,upload_attachment,get_attachment,delete_attachment,export_project,delete_project,upload_xmind,check_execution_completion
from services.mock_yh_jcyh_sq import jcyh_sq
from services.data_file import api_data_file_upload,api_data_file_list,api_data_file_preview,api_data_file_download,api_data_file_delete,api_data_file_map
from services.online_cases import list_online_cases,create_online_case,get_online_case,update_online_case,delete_online_case,sync_online_case_to_repo,load_online_case_from_repo,save_online_case_to_repo


def _env_bool(name, default=False):
    return str(os.getenv(name, '1' if default else '0')).strip().lower() in ('1', 'true', 'yes', 'on')


# 在程序最开始配置日志（环境变量可覆盖）
setup_logging(
    log_level=os.getenv('LOG_LEVEL', os.getenv('APP_LOG_LEVEL', 'INFO')),
    log_dir=os.getenv('LOG_DIR', 'logs'),
    console_output=_env_bool('LOG_CONSOLE', True),
    file_output=_env_bool('LOG_FILE', True),
    werkzeug_level=os.getenv('WERKZEUG_LOG_LEVEL', 'WARNING'),
    suppress_werkzeug_noise=_env_bool('SUPPRESS_WERKZEUG_NOISE', True),
    force_reconfigure=True,
)

logger = logging.getLogger(__name__)

# 获取项目根目录路径
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
template_dir = os.path.join(project_root, 'templates')

# 统一静态资源目录：优先使用 src/static，兼容 images
static_dir_candidates = [
    os.path.join(project_root, 'src', 'static'),
    os.path.join(project_root, 'images')
]
static_dir = next((path for path in static_dir_candidates if os.path.isdir(path)), static_dir_candidates[0])

app = Flask(__name__,static_folder=static_dir,template_folder=template_dir)
app.secret_key = '515326'  # 请在生产环境中使用更复杂的密钥


app.config['DEBUG'] = _env_bool('FLASK_DEBUG', False)

# 添加这一行来初始化CORS支持
from flask_cors import CORS
CORS(app)  # 允许所有来源访问
# 统一UI资源（自动注入到所有HTML页面）
UNIFIED_SYSTEM_CSS = '/static/css/unified-system.css?v=20260729.42'
UNIFIED_SYSTEM_JS = '/static/js/unified-system.js?v=20260826.6'


@app.after_request
def inject_unified_ui_assets(response):
    """为全部 HTML 响应注入统一样式与交互增强脚本。"""
    content_type = (response.headers.get('Content-Type') or '').lower()

    # 仅处理 html，避免影响 API/下载/流式响应
    if 'text/html' not in content_type:
        return response
    if response.direct_passthrough:
        return response

    try:
        body = response.get_data(as_text=True)
        if not body:
            return response

        # 全局替换硬编码远程服务器地址（配置化：config.py REMOTE_HOST/REMOTE_PORT）
        try:
            from config.config import Config as _Cfg
            _remote = '{}:{}'.format(_Cfg.REMOTE_HOST, _Cfg.REMOTE_PORT)
            # 统一替换前端历史硬编码地址（本地/测试/线上切换仅改 config.py 或环境变量）
            body = body.replace('10.58.12.85:5001', _remote)
            body = body.replace('127.0.0.1:5001', _remote)
            body = body.replace('10.58.12.85', _Cfg.REMOTE_HOST)
            body = body.replace('127.0.0.1', _Cfg.REMOTE_HOST)
        except Exception:
            pass

        if '</head>' in body:
            body = body.replace(
                '<head>',
                '<head><style>html,body{background:#fff!important}header,.header{background:#fff!important;color:#0f172a!important;border-bottom:1px solid #e2e8f0!important;box-shadow:0 1px 2px rgba(15,23,42,.06)!important}header h1,.header h1{color:#0f172a!important}</style>',
                1
            )

        if UNIFIED_SYSTEM_CSS not in body and '</head>' in body:
            body = body.replace(
                '</head>',
                f'    <link rel="stylesheet" href="{UNIFIED_SYSTEM_CSS}">\n</head>',
                1
            )

        if UNIFIED_SYSTEM_JS not in body and '</body>' in body:
            body = body.replace(
                '</body>',
                f'    <script src="{UNIFIED_SYSTEM_JS}"></script>\n</body>',
                1
            )

        response.set_data(body)
        response.headers['Content-Length'] = str(len(body.encode('utf-8')))
        return response
    except Exception:
        return response

# 挡板日志采用各路由显式记录，避免 after_request 重复采集
@app.after_request
def capture_mock_response(response):
    return response

#首页
@app.route('/', methods=['GET'])
def html_index():
    logger.debug("请求接口：/,响应结果：index.html")
    return render_template('index.html')

#案例列表
@app.route('/anlilist.html', methods=['GET'])
def html_aililist():
    logger.debug("请求接口：/anlilist,响应结果：anlilist.html")
    return render_template('anlilist.html')

#案例仓库
@app.route('/anlihebing.html', methods=['GET'])
def html_anlihebing():
    logger.debug("请求接口：/anlihebing,响应结果：anlihebing.html")
    return render_template('anlihebing.html')

#案例上传
@app.route('/anliup.html', methods=['GET'])
def html_anliup():
    logger.debug("请求接口：/anliup,响应结果：anliup.html")
    return render_template('anliup.html')

#案例执行
@app.route('/xmind.html', methods=['GET'])
def html_xmind():
    logger.debug("请求接口：/xmind.html,响应结果：xmind.html")
    return render_template('xmind.html')

#版本
@app.route('/banben.html', methods=['GET'])
def html_banben():
    logger.debug("请求接口：/banben,响应结果：banben.html")
    return render_template('banben.html')

#银行登记
@app.route('/bank.html', methods=['GET'])
def html_bank():
    logger.debug("请求接口：/bank,响应结果：bank.html")
    return render_template('bank.html')

#BUG
@app.route('/bug.html', methods=['GET'])
def html_bug():
    logger.debug("请求接口：/bug,响应结果：bug.html")
    return render_template('bug.html')

#挡板配置
@app.route('/qianshou.html', methods=['GET'])
def html_qianshou():
    logger.debug("请求接口：/qianshou,响应结果：qianshou.html")
    return render_template('qianshou.html')

#自动化
@app.route('/robot.html', methods=['GET'])
def html_robot():
    logger.debug("请求接口：/robot,响应结果：robot.html")
    return render_template('robot.html')

#通用
@app.route('/tongyong.html', methods=['GET'])
def html_tongyong():
    logger.debug("请求接口：/tongyong,响应结果：tongyong.html")
    return render_template('tongyong.html')

#WIKI文档
@app.route('/wiki.html', methods=['GET'])
def html_wiki():
    logger.debug("请求接口：/wiki,响应结果：wiki.html")
    return render_template('wiki.html')

#需求管理
@app.route('/xuqiu.html', methods=['GET'])
def html_xuqiu():
    logger.debug("请求接口：/xuqiu,响应结果：xuqiu.html")
    return render_template('xuqiu.html')

#测试计划
@app.route('/testjihua.html', methods=['GET'])
def html_jihua():
    logger.debug("请求接口：/testjihua,响应结果：testjihua.html")
    return render_template('testjihua.html')

#ai客服
@app.route('/ai.html', methods=['GET'])
def html_aikef():
    logger.debug("请求接口：/ai.html,调用方法：html_aikef")
    response = aikef_index()
    return response

#ai案例
@app.route('/deepseek.html', methods=['GET'])
def html_aianli():
    logger.debug("请求接口：/deepseek.html,响应结果：deepseek.html")
    response = aids_index()
    return response


#ai智能比对
@app.route('/deepseek-bid.html', methods=['GET'])
def html_ai_compare():
    logger.debug("请求接口：/deepseek-bid.html,响应结果：deepseek-bid.html")
    return ab_compare_index()

#AI智能比对代理（将 ab_compare_tool 服务挂到当前系统下）
@app.route('/ab-compare/', defaults={'subpath': ''}, methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'])
@app.route('/ab-compare/<path:subpath>', methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'])
def proxy_ai_compare(subpath):
    return proxy_ab_compare(subpath)
#小工具
@app.route('/sendkafka.html', methods=['GET'])
def html_sendkafka():
    logger.debug("请求接口：/sendkafka,响应结果：sendkafka.html")
    return render_template('sendkafka.html')

#结果检查
@app.route('/jiancha.html', methods=['GET'])
def html_jiancha():
    logger.debug("请求接口：/jiancha,响应结果：jiancha.html")
    return render_template('jiancha.html')

#多窗口测试
@app.route('/phone.html', methods=['GET'])
def html_phone():
    logger.debug("请求接口：/phone,响应结果：phone.html")
    return render_template('phone.html')

#首展挡板
@app.route('/shouzhan', methods=['GET', 'POST'])
def function_kaig_rpa_shouzhan():
    logger.debug("请求接口：/shouzhan,调用方法：rpa_shouzhan")
    response = rpa_shouzhan()
    return response

#案例列表获取接口
@app.route('/api/files', methods=['GET'])
def function_get_anlilist():
    logger.debug("请求接口：/api/files,调用方法：get_anlilist")
    response = get_anlilist()
    return response

#案例列表文件夹列表
@app.route('/api/folders', methods=['GET'])
def function_get_folders():
    logger.debug("请求接口：/api/folders调用方法：get_folders")
    response = get_folders()
    return response

#案例列表文件夹列表
@app.route('/api/folders', methods=['POST'])
def function_create_folder():
    logger.debug("请求接口：/api/folders调用方法：create_folder")
    response = create_folder()
    return response

#案例下载接口
@app.route('/api/download', methods=['GET'])
def function_download_anlifile():
    logger.debug("请求接口：/api/download,调用方法：download_anlifile")
    response = download_anlifile()
    return response

#案例上传接口
@app.route('/api/upload', methods=['POST'])
def function_upload_anlifile():
    logger.debug("请求接口：/api/upload,调用方法：upload_anlifile")
    response = upload_anlifile()
    return response

#执行自动化测试接口
@app.route('/execute-test', methods=['POST'])
def function_run_robot():
    logger.debug("请求接口：/execute-test,调用方法：run_robot")
    response = run_robot()
    return response

#自动化脚本列表接口
@app.route('/api/robot/scripts', methods=['GET'])
def function_list_robot_scripts():
    logger.debug("请求接口：/api/robot/scripts,调用方法：list_robot_scripts")
    response = list_robot_scripts()
    return response
#自动化日志获取接口
@app.route('/robot_logs', methods=['POST','GET'])
def function_get_robotlogs():
    logger.debug("请求接口：/robot_logs,调用方法：get_robotlogs")
    response = get_robotlogs()
    return response

#BUG列表获取接口
@app.route("/api/get_bug", methods=['GET'])
def function_get_buglist():
    logger.debug("请求接口：/api/get_bug,调用方法：get_buglist")
    response = get_buglist()
    return response

#BUG新增接口
@app.route("/api/add_bug", methods=['POST'])
def function_add_bug():
    logger.debug("请求接口：/api/add_bug,调用方法：add_bug")
    response = add_bug()
    return response

#BUG更新接口
@app.route("/api/update_bug/<int:id>", methods=['PUT'])
def function_update_bug(id):
    logger.debug("请求接口：/api/update_bug/<int:id>,调用方法：update_bug,传参%s",id)
    response = update_bug(id)
    return response

#浙江RPA银税挡板
@app.route('/rpays_zhejiang', methods=['GET', 'POST'])
def function_kaig_rpays_zhejiang():
    logger.debug("请求接口：/rpays_zhejiang,调用方法：kaig_rpays_zhejiang")
    response = kaig_rpays_zhejiang()
    return response

#江苏RPA银税挡板
@app.route('/rpays_jiangsu', methods=['GET', 'POST'])
def function_kaig_rpays_jiangsu():
    logger.debug("请求接口：/rpays_jiangsu,调用方法：kaig_rpays_jiangsu")
    response = kaig_rpays_jiangsu()
    return response

#齐鲁银行挡板
@app.route('/qlyh', methods=['GET', 'POST'])
def function_kaig_yh_qilu():
    logger.debug("请求接口：/qlyh,调用方法：kaig_yh_qilu")
    response = kaig_yh_qilu()
    return response

#金城银行挡板
@app.route('/jcyh', methods=['GET', 'POST'])
def function_kaig_yh_jincheng():
    logger.debug("请求接口：/jcyh,调用方法：kaig_yh_jincheng")
    response = kaig_yh_jincheng()
    return response

#发送KAFKA
@app.route('/send_to_kafka', methods=['GET', 'POST'])
def function_run_kafkaMQ():
    logger.debug("请求接口：/send_to_kafka,调用方法：run_kafka_main")
    response = run_kafka_main()
    return jsonify(response)

#写入上传记录
@app.route('/inst_xc_origin', methods=['GET', 'POST'])
def function_inst_xc_origin():
    logger.debug("请求接口：/inst_xc_origin,调用方法：inst_xc_origin")
    response = inst_xc_origin()
    return jsonify(response)

#上传文件至S3
@app.route('/new_upload_file', methods=['GET', 'POST'])
def function_upload_s3file():
    logger.debug("请求接口：/new_upload_file,调用方法：upload_s3_file")
    response = upload_s3_file()
    return jsonify(response)

#查询清洗记录
@app.route('/sele_xc_qx_records', methods=['GET', 'POST'])
def function_sele_xc_qx_records():
    logger.debug("请求接口：/sele_xc_qx_records,调用方法：sele_xc_qx_records")
    response = sele_xc_qx_records()
    return jsonify(response)

#kafka日志
@app.route('/get_kafka_logs', methods=['POST','GET'])
def function_get_kafka_logs():
    logger.debug("请求接口：/get_kafka_logs,调用方法：get_kafka_logs")
    bdc = get_kafka_logs()
    return bdc

#ai客服
@app.route('/run_aichat', methods=['POST'])
def function_run_aichat():
    logger.debug("请求接口：/run_aichat,调用方法：run_aichat")
    response = run_aichat()
    return response

#ai案例
@app.route('/api/deepseek', methods=['POST'])
def function_run_aianli():
    logger.debug("请求接口：/api/deepseek,调用方法：run_deepseek")
    response = run_deepseek()
    return response

#下载AI案例接口
@app.route('/api/download/<filename>', methods=['GET'])
def function_down_aifile(filename):
    logger.debug("请求接口：/api/download/<filename>,调用方法：download_file,传入参数：%s",filename)
    response = download_file(filename)
    return response

#银行登记项目列表
@app.route('/get_banklist', methods=['GET','POST'])
def function_get_banklist():
    logger.debug("请求接口：/get_banklist,调用方法：get_banklist")
    response = get_banklist()
    return response

#银行登记项目列表新增
@app.route('/add_banklist', methods=['POST'])
def function_add_bank():
    logger.debug("请求接口：/add_banklist,调用方法：add_banklist")
    response = add_banklist()
    return response

#首页统计
@app.route('/api/count', methods=['POST'])
def function_count_all():
    logger.debug("请求接口：/api/count,调用方法：get_api_count")
    response = get_api_count()
    return response

# 更新WIKI文档
@app.route('/api/document/<doc_id>', methods=['PUT'])
def function_update_wiki(doc_id):
    logger.debug("请求接口：/api/document/<doc_id>,调用方法：update_document")
    data = request.get_json()
    response = update_document(doc_id, data)
    return response

# 删除WIKI文档
@app.route('/api/document/<doc_id>', methods=['DELETE'])
def function_delete_wiki(doc_id):
    logger.debug("请求接口：/api/document/<doc_id>,调用方法：delete_document")
    return delete_document(doc_id)

# 导出WIKI文档
@app.route('/api/document/<doc_id>/export', methods=['GET'])
def function_export_wiki(doc_id):
    logger.debug("请求接口：/api/document/<doc_id>/export,调用方法：export_document")
    return export_document(doc_id)

# 添加WIKI新文档
@app.route('/add_word', methods=['POST'])
def function_add_wiki():
    logger.debug("请求接口：/api/add_word,调用方法：add_word")
    return add_word()

#WIKI文档导入
@app.route('/api/wiki/import', methods=['POST'])
def function_import_wiki():
    logger.debug("请求接口：/api/wiki/import,调用方法：import_word")
    return import_word()

#WIKI文档列表
@app.route('/get_documents', methods=['GET'])
def function_get_wikilist():
    logger.debug("请求接口：/get_documents,调用方法：get_documents")
    return get_documents()


#需求列表
@app.route("/api/requirements", methods=['GET','POST'])
def function_get_requirements():
    method = request.method
    if method == 'GET':
        logger.debug("GET请求接口：/api/requirements,调用方法：get_requirements")
        response = get_requirements()
        return response
    elif method == 'POST':
        logger.debug("POST请求接口：/api/requirements,调用方法：add_requirements")
        response = add_requirements()
        return response

#需求详情
@app.route("/api/requirements/<int:id>", methods=['GET'])
def function_get_requirements_xq(id):
    logger.debug("请求接口：/api/requirements/<int:id>,调用方法：get_requirements_xq")
    response = get_requirements_xq(id)
    return response

#更新需求
@app.route("/api/requirements/<int:id>", methods=['PUT'])
def function_update_requirements_xq(id):
    logger.debug("请求接口：/api/requirements/<int:id>,调用方法：update_requirements_xq")
    response = update_requirements_xq(id)
    return response



#下载附件
@app.route("/api/attachments/<path:filename>", methods=['GET'])
def function_download_attachment(filename):
    logger.debug("请求接口：/api/attachments,调用方法：download_attachment")
    response = download_attachment(filename)
    return response

#登记版本
@app.route("/api/versions", methods=['POST','GET'])
def function_add_versions():
    method = request.method
    if method == "GET":
        logger.debug("请求接口：/api/versions,调用方法：get_versions")
        response = get_versions()
        return response
    elif method == "POST":
        logger.debug("请求接口：/api/versions,调用方法：add_versions")
        response = add_versions()
        return response

#版本详情
@app.route("/api/versions/<int:id>", methods=['GET'])
def function_get_versions_xq(id):
    logger.debug("请求接口：/api/versions/<int:id>,调用方法：get_versions_xq,传参：%s",id)
    response = get_versions_xq(id)
    return response

#修改版本详情
@app.route("/api/versions/<int:id>", methods=['PUT'])
def function_update_versions_xq(id):
    logger.debug("请求接口：/api/versions/<int:id>,调用方法：update_versions_xq,传参：%s",id)
    response = update_versions_xq(id)
    return response

#银行登记
@app.route("/api/banks", methods=['GET'])
def function_get_bankslist():
    logger.debug("请求接口：/api/banks,调用方法：get_banks")
    response = get_banks()
    return response

#新增银行
@app.route("/api/banks", methods=['POST'])
def function_postall_banks():
    logger.debug("请求接口：/api/banks,调用方法：add_banks")
    response = add_banks()
    return response

#银行详情
@app.route("/api/banks/<int:id>", methods=['GET'])
def function_getall_banks_xq(id):
    logger.debug("请求接口：/api/banks/<int:id>,调用方法：get_banks_xq,传参：%s",id)
    response = get_banks_xq(id)
    return response

#修改银行详情
@app.route("/api/banks/<int:id>", methods=['PUT'])
def function_updateall_banks_xq(id):
    logger.debug("请求接口：/api/banks/<int:id>,调用方法：update_banks_xq,传参：%s",id)
    response = update_banks_xq(id)
    return response


#更新需求
@app.route('/api/requirements/<int:req_id>/attachments', methods=['POST'])
def function_upload_requirement_attachment(req_id):
    logger.debug("请求接口：/api/requirements/<int:req_id>/attachments,调用方法：upload_requirement_attachment,传参：%s",req_id)
    response = upload_requirement_attachment(req_id)
    return response


#删除需求
@app.route('/api/requirements/<int:req_id>/attachments/<int:att_id>', methods=['DELETE'])
def function_del_versions_xq(req_id, att_id):
    logger.debug("请求接口：/api/requirements/<int:req_id>/attachments/<int:att_id>,调用方法：delete_requirement_attachment,传参：%s",req_id,att_id)
    response = delete_requirement_attachment(req_id, att_id)
    return response


#版本
#版本
@app.route('/api/options', methods=['GET','POST'])
def function_jihua_versions():
    data = request.get_json()
    type = data['type']
    if type == "banben":
        logger.debug("请求接口：/api/options,调用方法：post_testjihua_banben")
        response = post_testjihua_banben()
        return response
    elif type == "xuqiu":
        logger.debug("请求接口：/api/options,调用方法：post_testjihua_xuqiu")
        response = post_testjihua_xuqiu()
        return response
    elif type == "anli":
        logger.debug("请求接口：/api/options,调用方法：post_testjihua_anli")
        response = post_testjihua_anli()
        return response
    elif type == "renyuan":
        logger.debug("请求接口：/api/options,调用方法：post_testjihua_renyuan")
        response = post_testjihua_renyuan()
        return response
    else:
        return "程序出错了！"

#新增测试计划
@app.route("/api/add_plan", methods=['POST'])
def function_add_plan():
    logger.debug("请求接口：/api/add_plan,调用方法：add_plan")
    response = add_plan()
    return response

#删除测试计划
@app.route("/api/delete_plan", methods=['POST'])
def function_delete_plan():
    logger.debug("请求接口：/api/delete_plan,调用方法：delete_plan")
    response = delete_plan()
    return response

#更新测试计划
@app.route("/api/update_plan", methods=['POST'])
def function_update_plan():
    logger.debug("请求接口：/api/update_plan,调用方法：update_plan")
    response = update_plan()
    return response

#测试计划列表
@app.route("/api/get_planlist", methods=['GET'])
def function_get_planlist():
    logger.debug("请求接口：/api/get_planlist,调用方法：get_planlist")
    response = get_planlist()
    return response


#测试计划完成前校验
@app.route("/api/plan/complete/check", methods=['POST'])
def function_validate_plan_completion():
    logger.debug("请求接口：/api/plan/complete/check,调用方法：validate_plan_completion")
    response = validate_plan_completion()
    return response


#测试计划完成确认
@app.route("/api/plan/complete/confirm", methods=['POST'])
def function_complete_plan_with_actions():
    logger.debug("请求接口：/api/plan/complete/confirm,调用方法：complete_plan_with_actions")
    response = complete_plan_with_actions()
    return response


#下载测试计划报告
@app.route("/api/plan/report/download", methods=['GET'])
def function_download_plan_report():
    logger.debug("请求接口：/api/plan/report/download,调用方法：download_plan_report")
    response = download_plan_report()
    return response

#SZ下单接口
@app.route('/tax/apply/order', methods=['POST'])
def function_rpa_shouzhan_xiadan():
    logger.debug("请求接口：/tax/apply/order,调用方法：rpa_shouzhan_apply")
    response = rpa_shouzhan_apply()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:500] if response else ''
    except: _resp_text = ''
    log_mock_call("sz", "/tax/apply/order", _resp_text)
    return response

#SZ提交授权接口
@app.route('/tax/auth/submit', methods=['POST'])
def function_rpa_shouzhan_submit():
    logger.debug("请求接口：/tax/auth/submit,调用方法：rpa_shouzhan_submit")
    response = rpa_shouzhan_submit()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:500] if response else ''
    except: _resp_text = ''
    log_mock_call("sz", "/tax/auth/submit", _resp_text)
    return response

#SZ发送验证码接口
@app.route('/tax/auth/sendMobileCode', methods=['POST'])
def function_rpa_shouzhan_sendsms():
    logger.debug("请求接口：/tax/auth/sendMobileCode,调用方法：rpa_shouzhan_sendMobileCode")
    response = rpa_shouzhan_sendMobileCode()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:500] if response else ''
    except: _resp_text = ''
    log_mock_call("sz", "/tax/auth/sendMobileCode", _resp_text)
    return response

#SZ验证码提交接口
@app.route('/tax/auth/codeSubmit', methods=['POST'])
def function_rpa_shouzhan_yzmtj():
    logger.debug("请求接口：/tax/auth/codeSubmit,调用方法：")
    response = rpa_shouzhan_codeSubmit()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:500] if response else ''
    except: _resp_text = ''
    log_mock_call("sz", "/tax/auth/codeSubmit", _resp_text)
    return response

#SZ轮询接口
@app.route('/tax/auth/query', methods=['POST'])
def function_rpa_shouzhan_lunxun():
    logger.debug("请求接口：/tax/auth/query,调用方法：rpa_shouzhan_query")
    response = rpa_shouzhan_query(send_shouzhan_nsrsbh.nsrsbh)
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:500] if response else ''
    except: _resp_text = ''
    log_mock_call("sz", "/tax/auth/query", _resp_text)
    return response

#浙江银税rpa获取验证码接口
@app.route('/api/3300/v2/send_sms', methods=['POST'])
def get_sms_code_kg():
    logger.debug(f"请求接口：/api/3300/v2/send_sms,调用方法：get_sms_code_3300")
    response = get_sms_code_3300()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:1000] if response else ''
    except: _resp_text = ''
    log_mock_call("zj", "/api/3300/v2/send_sms", _resp_text)
    return response

#浙江银税rpa登录接口
@app.route('/api/3300/v2/login', methods=['POST'])
def get_login_kg():
    logger.debug(f"请求接口：/api/3300/v2/login,调用方法：get_login_3300")
    response = get_login_3300()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:1000] if response else ''
    except: _resp_text = ''
    log_mock_call("zj", "/api/3300/v2/login", _resp_text)
    return response

#江苏银税rpa获取验证码接口
@app.route('/api/3200/v2/send_sms', methods=['POST'])
def get_sms_code_kg_3200():
    logger.debug(f"请求接口：/api/3200/v2/send_sms,调用方法：get_sms_code_3200")
    response = get_sms_code_3200()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:1000] if response else ''
    except: _resp_text = ''
    log_mock_call("js", "/api/3200/v2/send_sms", _resp_text)
    return response

#江苏银税rpa登录接口
@app.route('/api/3200/v2/login', methods=['POST'])
def get_login_kg_3200():
    logger.debug(f"请求接口：/api/3200/v2/login,调用方法：get_login_3200")
    response = get_login_3200()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:1000] if response else ''
    except: _resp_text = ''
    log_mock_call("js", "/api/3200/v2/login", _resp_text)
    return response

#登录接口
@app.route('/api/login', methods=['POST'])
def function_houtai_login():
    logger.debug(f"请求接口：/api/login,调用方法：login")
    response = houtai_login()
    return response

#登出接口
@app.route('/api/logout', methods=['POST'])
@require_login
def function_houtai_logout():
    logger.debug(f"请求接口：/api/logout,调用方法：logout")
    response = houtai_logout()
    return response

#检查接口
@app.route('/api/check_session', methods=['GET'])
@require_login
def function_houtai_check_session():
    logger.debug(f"请求接口：/api/check_session,调用方法：check_session")
    response = houtai_check_session()
    return response

#更新接口
@app.route('/api/update_config', methods=['POST'])
@require_login
def function_houtai_update_config():
    logger.debug(f"请求接口：/api/update_config,调用方法：update_config")
    response = houtai_update_config()
    return response

#登录日志接口
@app.route('/api/auth_logs', methods=['GET'])
@require_login
def function_houtai_get_auth_logs():
    logger.debug(f"请求接口：/api/auth_logs,调用方法：get_auth_logs")
    response = houtai_get_auth_logs()
    return response

#自研挡板
@app.route('/ziyan', methods=['GET', 'POST'])
def function_kaig_rpa_ziyan():
    logger.debug("请求接口：/ziyan,调用方法：rpa_ziyan")
    response = rpa_ziyan()
    return response

#自研挡板日志
@app.route('/api/ziyan_logs', methods=['GET'])
def function_ziyan_logs():
    from flask import jsonify
    from mock_kg.ziyan_logger import get_logs
    log_type = request.args.get('type')
    limit = int(request.args.get('limit', 50))
    return jsonify({'success': True, 'data': get_logs(limit, log_type)})

#通用挡板日志
@app.route('/api/mock_logs/<name>', methods=['GET'])
def function_mock_logs(name):
    from flask import jsonify
    from mock_kg.mock_logger import get_logs
    log_type = request.args.get('type')
    limit = int(request.args.get('limit', 50))
    return jsonify({'success': True, 'data': get_logs(name, limit, log_type)})

#汇总挡板日志
@app.route('/api/mock_logs_all', methods=['GET'])
def function_mock_logs_all():
    from flask import jsonify
    from mock_kg.mock_logger import get_logs
    all_names = ['zy', 'sz', 'zj', 'js', 'ql', 'jc', 'qx', 'ya']
    log_type = request.args.get('type')
    limit = int(request.args.get('limit', 200))
    all_logs = []
    for name in all_names:
        logs = get_logs(name, limit=20, log_type=log_type)
        for l in logs:
            l['_source'] = name
        all_logs.extend(logs)
    # Sort by timestamp desc
    all_logs.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
    return jsonify({'success': True, 'data': all_logs[:limit]})

#自研下单接口
@app.route('/tax/apply/order/new', methods=['POST'])
def function_rpa_ziyan_xiadan():
    logger.debug("请求接口：/tax/apply/order/new,调用方法：rpa_ziyan_apply")
    response = rpa_ziyan_apply()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:500] if response else ''
    except: _resp_text = ''
    log_mock_call("zy", "/tax/apply/order/new", _resp_text)
    return response

#自研提交授权接口
@app.route('/tax/auth/submit/new', methods=['POST'])
def function_rpa_ziyan_submit():
    logger.debug("请求接口：/tax/auth/submit/new,调用方法：rpa_ziyan_submit")
    response = rpa_ziyan_submit()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:500] if response else ''
    except: _resp_text = ''
    log_mock_call("zy", "/tax/auth/submit/new", _resp_text)
    return response

#自研发送验证码接口
@app.route('/tax/auth/sendMobileCode/new', methods=['POST'])
def function_rpa_ziyan_sendsms():
    logger.debug("请求接口：/tax/auth/sendMobileCode/new,调用方法：rpa_ziyan_sendMobileCode")
    response = rpa_ziyan_sendMobileCode()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:500] if response else ''
    except: _resp_text = ''
    log_mock_call("zy", "/tax/auth/sendMobileCode/new", _resp_text)
    return response

#自研验证码提交接口
@app.route('/tax/auth/codeSubmit/new', methods=['POST'])
def function_rpa_ziyan_yzmtj():
    logger.debug("请求接口：/tax/auth/codeSubmit/new,调用方法：")
    response = rpa_ziyan_codeSubmit()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:500] if response else ''
    except: _resp_text = ''
    log_mock_call("zy", "/tax/auth/codeSubmit/new", _resp_text)
    return response

#自研轮询接口
@app.route('/tax/auth/query/new', methods=['POST'])
def function_rpa_ziyan_lunxun():
    logger.debug("请求接口：/tax/auth/query/new,调用方法：rpa_ziyan_query")
    response = rpa_ziyan_query(send_nsrsbh.nsrsbh)
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:500] if response else ''
    except: _resp_text = ''
    log_mock_call("zy", "/tax/auth/query/new", _resp_text)
    return response


#银税RPA
#江苏RPA银税挡板
@app.route('/ysrpa_auth', methods=['GET', 'POST'])
def function_kaig_ysrpa_auth():
    logger.debug("请求接口：/ysrpa_auth,调用方法：kaig_ysrpa_auth")
    try: _req_text = (request.get_data(as_text=True) or '')[:500]
    except: _req_text = ''
    response = kaig_ysrpa_auth()
    return response
#1.提交登录要素
@app.route('/yshd/task/submit', methods=['POST'])
def function_ysrpa_submit():
    logger.debug("请求接口：/yshd/task/submit,调用方法：ysrpa_submit")
    try: _req_text = (request.get_data(as_text=True) or '')[:500]
    except: _req_text = ''
    response = ysrpa_submit()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:500] if response else ''
    except: _resp_text = ''
    log_mock_call("ya", "/yshd/task/submit", _resp_text, _req_text)
    return response
#2.触发【发送验证码】动作
@app.route('/yshd/auth/sendSmsCode', methods=['POST'])
def function_ysrpa_sendSmsCode():
    logger.debug("请求接口：/yshd/auth/sendSmsCode,调用方法：ysrpa_sendSmsCode")
    try: _req_text = (request.get_data(as_text=True) or '')[:500]
    except: _req_text = ''
    response = ysrpa_sendSmsCode()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:500] if response else ''
    except: _resp_text = ''
    log_mock_call("ya", "/yshd/auth/sendSmsCode", _resp_text, _req_text)
    return response
#3.提交【短信验证码】
@app.route('/yshd/auth/submitSmsCode', methods=['POST'])
def function_ysrpa_submitSmsCode():
    logger.debug("请求接口：/yshd/auth/submitSmsCode,调用方法：ysrpa_submitSmsCode")
    try: _req_text = (request.get_data(as_text=True) or '')[:500]
    except: _req_text = ''
    response = ysrpa_submitSmsCode()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:500] if response else ''
    except: _resp_text = ''
    log_mock_call("ya", "/yshd/auth/submitSmsCode", _resp_text, _req_text)
    return response
#4.获取【⼆次短验的⼿机号码】
@app.route('/yshd/auth/getPhoneNumberSecond', methods=['POST'])
def function_ysrpa_getPhoneNumberSecond():
    logger.debug("请求接口：/yshd/auth/getPhoneNumberSecond,调用方法：ysrpa_getPhoneNumberSecond")
    try: _req_text = (request.get_data(as_text=True) or '')[:500]
    except: _req_text = ''
    response = ysrpa_getPhoneNumberSecond()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:500] if response else ''
    except: _resp_text = ''
    log_mock_call("ya", "/yshd/auth/getPhoneNumberSecond", _resp_text, _req_text)
    return response
#5.触发【⼆次发送验证码】动作
@app.route('/yshd/auth/sendSmsCodeSecond', methods=['POST'])
def function_ysrpa_sendSmsCodeSecond():
    logger.debug("请求接口：/yshd/auth/sendSmsCodeSecond,调用方法：ysrpa_sendSmsCodeSecond")
    try: _req_text = (request.get_data(as_text=True) or '')[:500]
    except: _req_text = ''
    response = ysrpa_sendSmsCodeSecond()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:500] if response else ''
    except: _resp_text = ''
    log_mock_call("ya", "/yshd/auth/sendSmsCodeSecond", _resp_text, _req_text)
    return response
#6.提交【⼆次短信验证码】
@app.route('/yshd/auth/submitSmsCodeSecond', methods=['POST'])
def function_ysrpa_submitSmsCodeSecond():
    logger.debug("请求接口：/yshd/auth/submitSmsCodeSecond,调用方法：ysrpa_submitSmsCodeSecond")
    try: _req_text = (request.get_data(as_text=True) or '')[:500]
    except: _req_text = ''
    response = ysrpa_submitSmsCodeSecond()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:500] if response else ''
    except: _resp_text = ''
    log_mock_call("ya", "/yshd/auth/submitSmsCodeSecond", _resp_text, _req_text)
    return response
#7.进行银税授权
@app.route('/yshd/auth/confirmAuth', methods=['POST'])
def function_ysrpa_confirmAuth():
    logger.debug("请求接口：/yshd/auth/confirmAuth,调用方法：ysrpa_confirmAuth")
    try: _req_text = (request.get_data(as_text=True) or '')[:500]
    except: _req_text = ''
    response = ysrpa_confirmAuth()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:500] if response else ''
    except: _resp_text = ''
    log_mock_call("ya", "/yshd/auth/confirmAuth", _resp_text, _req_text)
    return response

#企享云挡板
@app.route('/rpa_qxy', methods=['GET', 'POST'])
def function_kaig_rpa_qxy():
    logger.debug("请求接口：/rpa_qxy,调用方法：kaig_rpa_qxy")
    response = kaig_rpa_qxy()
    return response
#提交验证码
@app.route('/api/tax/auth/submitValidCode_qxy', methods=['POST'])
def function_submitValidCode_qxy():
    logger.debug("请求接口：/api/tax/auth/submitValidCode_qxy,调用方法：submitValidCode_qxy")
    response = submitValidCode_qxy()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:500] if response else ''
    except: _resp_text = ''
    log_mock_call("qx", "/api/tax/auth/submitValidCode_qxy", _resp_text)
    return response
#提交登录
@app.route('/api/tax/auth/login_qxy', methods=['POST'])
def function_login_qxy():
    logger.debug("请求接口：/api/tax/auth/login_qxy,调用方法：login_qxy")
    response = login_qxy()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:500] if response else ''
    except: _resp_text = ''
    log_mock_call("qx", "/api/tax/auth/login_qxy", _resp_text)
    return response

#新增测试窗口
@app.route("/httplist", methods=['GET'])
def function_httplist():
    logger.debug("请求接口：/httplist,调用方法：get_httplist")
    response = get_httplist()
    return response

#修改测试窗口
@app.route("/httpadd", methods=['POST'])
def function_httpadd():
    logger.debug("请求接口：/httpadd,调用方法：add_http")
    response = add_http()
    return response

#删除测试窗口
@app.route("/httpdele/<int:window_id>", methods=['DELETE'])
def function_httpdele(window_id):
    logger.debug("请求接口：/httpdele,调用方法：dele_http")
    response = dele_http(window_id)
    return response

#更新测试窗口
@app.route("/httpupdate", methods=['POST'])
def function_httpupdate():
    logger.debug("请求接口：/httpupdate,调用方法：update_http")
    response = update_http()
    return response

@app.route("/folderlist", methods=['GET'])
def function_folderlist():
    logger.debug("请求接口：/folderlist,调用方法：get_folder_data")
    response = get_folder_data()
    return response

@app.route("/folderadd", methods=['POST'])
def function_folderadd():
    logger.debug("请求接口：/folderadd,调用方法：add_folder")
    response = add_folder()
    return response

@app.route("/folderupdate", methods=['POST'])
def function_folderupdate():
    logger.debug("请求接口：/folderupdate,调用方法：update_folder")
    response = update_folder()
    return response

@app.route("/folderdele/<int:folder_id>", methods=['DELETE'])
def function_delete_folder(folder_id):
    logger.debug("请求接口：/folderdele/<int:folder_id>,调用方法：delete_folder")
    response = delete_folder(folder_id)
    return response

@app.route("/windowmove", methods=['POST'])
def function_move_window():
    logger.debug("请求接口：/windowmove,调用方法：move_window")
    response = move_window()
    return response

#导入BUG
@app.route('/api/import_excel', methods=['POST'])
def function_handle_import_excel():
    logger.debug("请求接口：/api/import_excel,调用方法：import_excel")
    return import_excel()

#案例执行
@app.route('/api/upload-xmind', methods=['POST'])
def function_upload_xmind():
    logger.debug("请求接口：/api/upload-xmind,调用方法：upload_xmind")
    return upload_xmind()

@app.route('/api/projects', methods=['GET'])
def function_get_projects():
    logger.debug("请求接口：/api/projects,调用方法：get_projects")
    return get_projects()

@app.route('/api/project/<project_id>', methods=['GET'])
def function_get_project(project_id):
    logger.debug("请求接口：/api/project/<project_id>,调用方法：get_project")
    return get_project(project_id)

@app.route('/api/project/<project_id>/stats', methods=['GET'])
def function_get_project_stats(project_id):
    logger.debug("请求接口：/api/project/<project_id>/stats,调用方法：get_project_stats")
    return get_project_stats(project_id)

@app.route('/api/test-case/<test_case_id>', methods=['GET'])
def function_get_test_case(test_case_id):
    logger.debug("请求接口：/api/test-case/<test_case_id>,调用方法：get_test_case")
    return get_test_case(test_case_id)

@app.route('/api/test-case/<test_case_id>/status', methods=['PUT'])
def function_update_test_case_status(test_case_id):
    logger.debug("请求接口：/api/test-case/<test_case_id>/status,调用方法：update_test_case_status")
    return update_test_case_status(test_case_id)

@app.route('/api/test-case/<test_case_id>/notes', methods=['PUT'])
def function_update_test_case_notes(test_case_id):
    logger.debug("请求接口：/api/test-case/<test_case_id>/notes,调用方法：update_test_case_notes")
    return update_test_case_notes(test_case_id)

@app.route('/api/upload-attachment', methods=['POST'])
def function_upload_attachment():
    logger.debug("请求接口：/api/upload-attachment,调用方法：upload_attachment")
    return upload_attachment()

@app.route('/api/attachment/<attachment_id>', methods=['GET'])
def function_get_attachment(attachment_id):
    logger.debug("请求接口：/api/attachment/<attachment_id>,调用方法：get_attachment")
    return get_attachment(attachment_id)

@app.route('/api/attachment/<attachment_id>', methods=['DELETE'])
def function_delete_attachment(attachment_id):
    logger.debug("请求接口：/api/attachment/<attachment_id>,调用方法：delete_attachment")
    return delete_attachment(attachment_id)

@app.route('/api/project/<project_id>/export', methods=['GET'])
def function_export_project(project_id):
    logger.debug("请求接口：/api/project/<project_id>/export,调用方法：export_project")
    return export_project(project_id)

@app.route('/api/project/<project_id>', methods=['DELETE'])
def function_delete_project(project_id):
    logger.debug("请求接口：/api/project/<project_id>,调用方法：delete_project")
    return delete_project(project_id)

@app.route('/api/project_stats_by_name', methods=['GET','POST'])
def function_check_execution_completion():
    logger.debug("请求接口：/api/project_stats_by_name,调用方法：check_execution_completion")
    return check_execution_completion()

#金城获取授权链接接口
@app.route('/zbx/taxAuth/authInvoke', methods=['POST'])
def function_jcyh_authinvoke():
    logger.debug("请求接口：/zbx/taxAuth/authInvoke,调用方法：jcyh_sq")
    response = jcyh_sq()
    try: _resp_text = str(response.get_data() or response.get_json(silent=True) or response.data or response)[:500] if response else ''
    except: _resp_text = ''
    log_mock_call("jc", "/zbx/taxAuth/authInvoke", _resp_text)
    return response


@app.route('/data_file.html', methods=['GET'])
def html_data_file():
    return render_template('data_file.html')

@app.route('/api/data_file/upload', methods=['POST'])
def function_data_file_upload():
    logger.debug("请求接口：/api/data_file/upload,调用方法：api_data_file_upload")
    response = api_data_file_upload()
    return response

@app.route('/api/data_file/files', methods=['GET'])
def function_data_file_list():
    logger.debug("请求接口：/api/data_file/upload,调用方法：api_data_file_upload")
    response = api_data_file_list()
    return response

@app.route('/api/data_file/preview', methods=['GET'])
def function_data_file_preview():
    logger.debug("请求接口：/api/data_file/upload,调用方法：api_data_file_upload")
    response = api_data_file_preview()
    return response

@app.route('/api/data_file/download', methods=['GET'])
def function_data_file_download():
    logger.debug("请求接口：/api/data_file/upload,调用方法：api_data_file_upload")
    response = api_data_file_download()
    return response

@app.route('/api/data_file/delete', methods=['DELETE'])
def function_data_file_delete():
    logger.debug("请求接口：/api/data_file/upload,调用方法：api_data_file_upload")
    response = api_data_file_delete()
    return response

@app.route('/api/data_file/map', methods=['GET', 'POST', 'PUT', 'DELETE'])
def function_data_file_map():
    logger.debug("请求接口：/api/data_file/upload,调用方法：api_data_file_upload")
    response = api_data_file_map()
    return response





#??????
@app.route('/online_cases.html', methods=['GET'])
def html_online_cases():
    logger.debug("?????/online_cases.html,?????online_cases.html")
    return render_template('online_cases.html')

#??????
@app.route('/api/online_cases', methods=['GET'])
def function_list_online_cases():
    logger.debug("?????/api/online_cases,?????list_online_cases")
    return list_online_cases()

#??????
@app.route('/api/online_cases', methods=['POST'])
def function_create_online_case():
    logger.debug("?????/api/online_cases,?????create_online_case")
    return create_online_case()

#????????????
@app.route('/api/online_cases/repo/load', methods=['POST'])
def function_load_online_case_from_repo():
    logger.debug("?????/api/online_cases/repo/load,?????load_online_case_from_repo")
    return load_online_case_from_repo()

#??????
@app.route('/api/online_cases/<case_id>', methods=['GET'])
def function_get_online_case(case_id):
    logger.debug("?????/api/online_cases/<case_id>,?????get_online_case")
    return get_online_case(case_id)

#??????
@app.route('/api/online_cases/<case_id>', methods=['PUT'])
def function_update_online_case(case_id):
    logger.debug("?????/api/online_cases/<case_id>,?????update_online_case")
    return update_online_case(case_id)

#??????
@app.route('/api/online_cases/<case_id>', methods=['DELETE'])
def function_delete_online_case(case_id):
    logger.debug("?????/api/online_cases/<case_id>,?????delete_online_case")
    return delete_online_case(case_id)

#???????????
@app.route('/api/online_cases/<case_id>/sync', methods=['POST'])
def function_sync_online_case(case_id):
    logger.debug("?????/api/online_cases/<case_id>/sync,?????sync_online_case_to_repo")
    return sync_online_case_to_repo(case_id)

#????????????????
@app.route('/api/online_cases/<case_id>/repo/save', methods=['POST'])
def function_save_online_case_to_repo(case_id):
    logger.debug("?????/api/online_cases/<case_id>/repo/save,?????save_online_case_to_repo")
    return save_online_case_to_repo(case_id)


if __name__ == '__main__':
    logger.info("测试平台启动!")
    # ===== 测试Agent =====
@app.route('/api/test_agent/generate', methods=['POST'])
def api_test_agent_generate():
    from services.test_agent import test_agent_generate
    return test_agent_generate()

@app.route('/api/test_agent/parse_requirement', methods=['POST'])
def api_test_agent_parse_requirement():
    from services.test_agent import test_agent_parse_requirement
    return test_agent_parse_requirement()

@app.route('/api/test_agent/write', methods=['POST'])
def api_test_agent_write():
    from services.test_agent import test_agent_write
    return test_agent_write()

app.run(host=os.getenv('APP_HOST', '0.0.0.0'), port=int(os.getenv('APP_PORT', '5001')), debug=app.config['DEBUG'], use_reloader=app.config['DEBUG'])










