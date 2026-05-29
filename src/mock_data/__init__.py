# _*_ coding: utf-8 _*_
"""
@Time : 2021/8/12 16:25 
@Author : FHY 
@Version: V0.1
@File : anli.py.py
@desc :
"""
import os
import sys
import configparser as cparser
# 全局变量
# cf =cparser.ConfigParser()
# cf.read()
# def returnAPP():
#     from tax_server.tax_app import cf
#     app.txt = cf.get("conf", "app.txt")
#     return app.txt
#
# print(returnAPP())


# 获取的值，应用名称从配置获取，一般为项目名
App = 'tax_app'

current_dir = os.path.dirname(os.path.abspath(__file__))

PUSH_TAX_DATA = 'pushTaxData'
AUTHORIZE_IS_VALID = 'authorizeIsValid'
QUERY_TAX = 'transferService'
APPLY_CREDIT = 'saveRzSqjgGx'
#广西
guangxi_response= os.path.join(current_dir, 'guangxi.json')
#授信申请信息提交接口
guangxi_rzsq="rzsq_dkxxtj_001"
#涉税信息查询接口
guangxi_sjcx="sjcx_sxsp_001"
#贷款申请信息接收接口
guangxi_dksq="dksq_xxjs_001"
#贷后授信信息接收接口
guangxi_dhsx="dhsx_xxjs_001"

#广西2.0的
guangxi2_response= os.path.join(current_dir, 'two.json')
#认证接口
guangxi_sq="guangxi_sq"
#取数接口
guangxi_qs="guangxi_qs"
#贷款申请信息接收接口
guangxi_sqfk="guangxi_sqfk"
#贷后授信信息接收接口
guangxi_sxfk="guangxi_sxfk"

#厦门
LOAN_FORWARD = 'loanForward'
LOAN_BACK = 'loanBack'
XIAMEN_RESPONSE = os.path.join(current_dir, 'xiamen.json')

#nsrsbh=91350211699926447
LOAN_FORWARD1 = 'loanForward1'
LOAN_BACK1 = 'loanBack1'
XIAMEN_RESPONSE1 = os.path.join(current_dir, 'xiamen1.json')

#nsrsbh=91350200MA34753B73
LOAN_FORWARD2 = 'loanForward2'
LOAN_BACK2 = 'loanBack2'
XIAMEN_RESPONSE2 = os.path.join(current_dir, 'xiamen2.json')

#nsrsbh=91350211089910448F
LOAN_FORWARD3 = 'loanForward3'
LOAN_BACK3= 'loanBack3'
XIAMEN_RESPONSE3 = os.path.join(current_dir, 'xiamen3.json')

#nsrsbh=913502063028127175
LOAN_FORWARD4 = 'loanForward4'
LOAN_BACK4= 'loanBack4'
XIAMEN_RESPONSE4 = os.path.join(current_dir, 'xiamen4.json')

#nsrsbh=91350200AB34753B66
LOAN_FORWARD5 = 'loanForward5'
LOAN_BACK5= 'loanBack5'
XIAMEN_RESPONSE5 = os.path.join(current_dir, 'xiamen5.json')

XIAMEN_DATAGRID_RESPONSE = os.path.join(current_dir, 'xiamen-datagrid.json')


#厦门加密
LOAN_FORWARD_JIAMI = 'loanForward'
LOAN_BACK_JIAMI = 'loanBack'
XIAMEN_RESPONSE_JIAMI = os.path.join(current_dir, 'xiamenjiami.json')

#nsrsbh=91350211699926447
LOAN_FORWARD_JIAMI1 = 'loanForward1'
LOAN_BACK_JIAMI1 = 'loanBack1'
XIAMEN_RESPONSE_JIAMI1 = os.path.join(current_dir, 'xiamenjiami1.json')

#nsrsbh=91350200MA34753B73
LOAN_FORWARD_JIAMI2 = 'loanForward2'
LOAN_BACK_JIAMI2 = 'loanBack2'
XIAMEN_RESPONSE_JIAMI2 = os.path.join(current_dir, 'xiamenjiami2.json')

#nsrsbh=91350211089910448F
LOAN_FORWARD_JIAMI3 = 'loanForward3'
LOAN_BACK_JIAMI3= 'loanBack3'
XIAMEN_RESPONSE_JIAMI3 = os.path.join(current_dir, 'xiamenjiami3.json')

#nsrsbh=913502063028127175
LOAN_FORWARD_JIAMI4 = 'loanForward4'
LOAN_BACK_JIAMI4= 'loanBack4'
XIAMEN_RESPONSE_JIAMI4 = os.path.join(current_dir, 'xiamenjiami4.json')

#nsrsbh=91350200AB34753B66
LOAN_FORWARD_JIAMI5 = 'loanForward5'
LOAN_BACK_JIAMI5= 'loanBack5'
XIAMEN_RESPONSE_JIAMI5 = os.path.join(current_dir, 'xiamenjiami5.json')


#天津
TIANJIN_RESPONSE = os.path.join(current_dir, 'tianjin.json')
AFTER_LOAN = 'financial_after_loan'
LOAN_COLLECT = 'loan_collect'
GET_DATA = 'getData'
AUTHENTICATION = 'authentication'

#云南
YUNNAN_RESPONSE = os.path.join(current_dir,'yunnan.json')
#短信验证码发送接口
YUNNAN_SMSSEND = 'SmsSend'
#企业授权接口
YUNNAN_AUTHORIZE = 'Authorize'
#获取企业涉税数据接口
YUNNAN_TAXDATA = 'TaxData'
#审批企业授信结果接口
YUNNAN_APPROVAL = 'Approval'
#测试网络连通接口
YUNNAN_NETTEST = 'NetTest'
#企业贷款反馈结果接口
YUNNAN_BANKDATA = 'BankData'

#云南（新）
YUNNANNEW_RESPONSE = os.path.join(current_dir,'yunnannew.json')
#短信验证码发送接口
YUNNANNEW_SMSSEND = 'SmsSend'
#企业授权接口
YUNNANNEW_AUTHORIZE = 'Authorize'
#获取企业涉税数据接口
YUNNANNEW_TAXDATA = 'TaxData'
#审批企业授信结果接口
YUNNANNEW_APPROVAL = 'Approval'
#测试网络连通接口
# YUNNANNEW_NETTEST = 'NetTest'
#企业贷款反馈结果接口
YUNNANNEW_BANKDATA = 'BankData'


#青岛
qingdao_response = os.path.join(current_dir,'qingdao.json')
#纳税人法人手机验证码接口
qingdao_sendcodes='sendcodes'
#纳税人授权接口
qingdao_sqxxcx='sqxxcx'
#电子税务局纳税人授权信息查询接口(还没有拿到报文）
qingdao_sqxxplcx='sqxxplcx'
#欠税纳税人分页查询接口
qingdao_qsnsrfycx='qsnsrfycx'
#纳税人税务涉税信息获取接口
qingdao_nsrcx='nsrcx'
#银行获取税务欠税协助查询书接口
qingdao_xzcxs= 'xzcxs'
#贷款企业明细接收接口
qingdao_dkfkxx= 'dkfkxx'
#出口退税数据查询接口(自己造的报文）
qingdao_cktscx= 'cktscx'
#纳税信用ABM级企业名单查询接口(自己造的报文）
qingdao_qyxymdcx = 'qyxymdcx'
#欠税企业银行账户查询接收接口
qingdao_qsnsrzhcx='qsnsrzhcx'
#获取纳税人法人手机验证码接口(异常)
qingdao_sendcodes_except='sendcodes_except'
#纳税人授权接口(异常)
qingdao_sqxxcx_except='sqxxcx_except'
#欠税纳税人分页查询接口(异常)
qingdao_qsnsrfycx_except= 'qsnsrfycx_except'
#欠税企业银行账户查询接收接口(异常)
qingdao_qsnsrzhcx_except= 'qsnsrzhcx_except'
#纳税人税务涉税信息获取接口(异常)
qingdao_nsrcx_except= 'nsrcx_except'
#贷款企业明细接收接口(异常)
qingdao_dkfkxx_except = 'dkfkxx_except'
#出口退税数据查询接口(异常)
qingdao_cktscx_except= 'cktscx_except'
#纳税信用ABM级企业名单查询接口(异常)
qingdao_qyxymdcx_except = 'qyxymdcx_except'
#银行不良率贷款信息接口
qingdao_yhbldkxx= 'yhbldkxx'
#银行不良率贷款信息接口(异常)
qingdao_yhbldkxx_except = 'yhbldkxx_except'
#授权申请
qingdao_sqsqxx = 'sqsqxx'
#授权申请异常
qingdao_sqsqxx_except='sqsqxx_except'
#贷款明细
qingdao_dkfkxxmx='dkfkxxmx'
#贷款明细异常
qingdao_dkfkxxmx_except='dkfkxxmx_except'



#重庆
chongqing_response = os.path.join(current_dir,'chongqing.json')
#获取token的认证接口
chongqing_loanToken="loanToken"
#税务取数接口
chongqing_loanData = "loanData"


#河南(旧，返回0的)
henanold_response = os.path.join(current_dir,'henanold.json')
#短信验证接口
henanold_yyf="YSHD.YHJK.FSYZM"
#短信验证接口异常
henanold_yyf_except="YSHD.YHJK.FSYZM.EXCEPT"
#认证授权接口
henanold_yys="YSHD.YHJK.SMRZ"
#认证授权接口异常
henanold_yys_except="YSHD.YHJK.SMRZ.EXCEPT"
#纳税人涉税信息接口
henanold_ysc="YSHD.SSCX.CXSSXX"
#纳税人贷款申请状态返回的接口
henanold_yyd="YSHD.YHJK.DKSQ"
#纳税人贷款申请状态返回的接口异常
henanold_yyd_except="YSHD.YHJK.DKSQ.EXCEPT"
#纳税人银行账户信息反馈接口
henanold_ysy="YSHD.SSCX.YHZHXX"
#纳税人银行账户信息反馈接口异常
henanold_ysy_except="YSHD.SSCX.YHZHXX.EXCEPT"
#获取调用凭证接口
henanold_yot="YSHD.OAUTH.TOKEN"
#反馈的接口
henanold_ysg="YSHD.SPJG.GXSPJG"
#反馈的接口异常
henanold_ysg_except="YSHD.SPJG.GXSPJG.EXCEPT"
#贷款信息反馈
henanold_yxd="YSHD.XXFK.DKXX"
#贷款信息反馈异常
henanold_yxd_except="YSHD.XXFK.DKXX.EXCEPT"
#还款信息反馈
henanold_yxh="YSHD.XXFK.HKXX"
#还款信息反馈异常
henanold_yxh_except="YSHD.XXFK.HKXX.EXCEPT"
#不良贷款信息
henanold_yxb="YSHD.XXFK.BLDKXX"
#不良贷款信息异常
henanold_yxb_except="YSHD.XXFK.BLDKXX.EXCEPT"
#此接口未知
henanold_yxy="YSHD.XXFK.YHZHXX"
#纳税人授信延期
henanold_yyn="YSHD.YSFWXY.NSRDKXXYQ"
#查询纳税人每个月的信息
henanold_yscm="YSHD.SSCX.CXSSXXM"
#纳税人每个月涉税信息查询为空
henanold_yscm_null="YSHD.SSCX.CXSSXXM_RESPONSE_NULL"
#银行不良贷款信息
henanold_yxyb="YSHD.XXFK.YHBLDKLXX"
#银行不良贷款信息异常
henanold_yxyb_except="YSHD.XXFK.YHBLDKLXX.EXCEPT"
#贷款产品不良贷款率信息
henanold_yxdb="YSHD.XXFK.DKCPBLDKLXX"
#贷款产品不良贷款率信息异常
henanold_yxdb_except="YSHD.XXFK.DKCPBLDKLXX.EXCEPT"

#河南(新，返回000的)
henan_response = os.path.join(current_dir,'henan.json')
#短信验证接口
henan_yyf="YSHD.YHJK.FSYZM"
#短信验证接口异常
henan_yyf_except="YSHD.YHJK.FSYZM.EXCEPT"
#认证授权接口
henan_yys="YSHD.YHJK.SMRZ"
#认证授权接口——验证码过期
henan_yys_yzmgq="YSHD.YHJK.SMRZ.YZMGQ"
#认证授权接口——法人与身份证号不匹配
henan_yys_zjhmex="YSHD.YHJK.SMRZ.ZJHMEX"
#认证授权接口异常
henan_yys_except="YSHD.YHJK.SMRZ.EXCEPT"
#纳税人涉税信息接口
henan_ysc="YSHD.SSCX.CXSSXX"
#纳税人贷款申请状态返回的接口
henan_yyd="YSHD.YHJK.DKSQ"
#纳税人贷款申请状态返回的接口异常
henan_yyd_except="YSHD.YHJK.DKSQ.EXCEPT"
#纳税人银行账户信息反馈接口
henan_ysy="YSHD.SSCX.YHZHXX"
#纳税人银行账户信息反馈接口异常
henan_ysy_except="YSHD.SSCX.YHZHXX.EXCEPT"
#获取调用凭证接口
henan_yot="YSHD.OAUTH.TOKEN"
#反馈的接口
henan_ysg="YSHD.SPJG.GXSPJG"
#反馈的接口异常
henan_ysg_except="YSHD.SPJG.GXSPJG.EXCEPT"
#贷款信息反馈
henan_yxd="YSHD.XXFK.DKXX"
#贷款信息反馈异常
henan_yxd_except="YSHD.XXFK.DKXX.EXCEPT"
#还款信息反馈
henan_yxh="YSHD.XXFK.HKXX"
#还款信息反馈异常
henan_yxh_except="YSHD.XXFK.HKXX.EXCEPT"
#不良贷款信息
henan_yxb="YSHD.XXFK.BLDKXX"
#不良贷款信息异常
henan_yxb_except="YSHD.XXFK.BLDKXX.EXCEPT"
#此接口未知
henan_yxy="YSHD.XXFK.YHZHXX"
#纳税人授信延期
henan_yyn="YSHD.YSFWXY.NSRDKXXYQ"
#查询纳税人每个月的信息
henan_yscm="YSHD.SSCX.CXSSXXM"
#纳税人每个月涉税信息查询为空
henan_yscm_null="YSHD.SSCX.CXSSXXM_RESPONSE_NULL"
#银行不良贷款信息
henan_yxyb="YSHD.XXFK.YHBLDKLXX"
#银行不良贷款信息异常
henan_yxyb_except="YSHD.XXFK.YHBLDKLXX.EXCEPT"
#贷款产品不良贷款率信息
henan_yxdb="YSHD.XXFK.DKCPBLDKLXX"
#贷款产品不良贷款率信息异常
henan_yxdb_except="YSHD.XXFK.DKCPBLDKLXX.EXCEPT"

#新疆
xinjiang_response = os.path.join(current_dir,'xinjiang.json')
#获取身份获取令牌接口
xinjiang_token ="Token"
#贷前涉税信息获取接口
xinjiang_xsydt ="XJ.SY.YSHD.DZSWJCX.TAXINFO"
#授信结果接收接口
xinjiang_xsydc="XJ.SY.YSHD.DZSWJCX.CREDITNO"
#贷款数据反馈接口
xinjiang_xsydl="XJ.SY.YSHD.DZSWJCX.LOANBACK"
#银行授权详细请求
xinjiang_xsyda="XJ.SY.YSHD.DZSWJCX.AUTHINFO"
#线下信息推送接口
xinjiang_offline="XJ.SY.YSHD.DZSWJCX.OFFLINE"
#异常返回
xinjiang_except="XJ.SY.YSHD.DZSWJCX.EXCEPT"




#陕西（旧）
shaanxi_response = os.path.join(current_dir,'shaanxi.json')
#TAX_NEW_INTERFACE.（新）银行涉税信息查询接口
TAX_NEW_INTERFACE="TAX.NEW.INTERFACE"
#（新）银行涉税信息查询接口
SXSW_SYHD_SJJKGL_QUERYKFSJ="SXSW.SYHD.SJJKGL.QUERYKFSJ"
#SXSW_SYHD_SJJKGL_SAVEQYSJSQXX.（新）银行涉税信息查询接口
SXSW_SYHD_SJJKGL_SAVEQYSJSQXX="SXSW.SYHD.SJJKGL.SAVEQYSJSQXX"
#银行回调授信结果状态
SXSW_SYHD_SJJKGL_QYJBXXYZ="SXSW.SYHD.SJJKGL.QYJBXXYZ"
#企业贷款申请数据反馈
SXSW_SYHD_SJFK_SAVEQYDKSQSJFKXX="SXSW.SYHD.SJFK.SAVEQYDKSQSJFKXX"
#企业贷款放贷数据反馈
SXSW_SYHD_SJFK_SAVEQYDKFDXXSJFK="SXSW.SYHD.SJFK.SAVEQYDKSQSJFKXX"
#企业还款数据反馈
SXSW_SYHD_SJFK_SAVEQYHKSJFKXX="SXSW.SYHD.SJFK.SAVEQYDKSQSJFKXX"


#陕西(新)
shaanxi_response_new = os.path.join(current_dir,'shaanxinew.json')
#认证授权
shaanxi_renzheng="shaanxirenzheng"
#涉税接口
shaanxi_sheshui="shaanxisheshui"
#贷款授信接口
shaanxi_dksx="shaanxidksx"
#贷后信息接口
shaanxi_dhxx="shaanxidhxx"
#陕西推数接口
shaanxi_tuishu="shaanxituishu"
#陕西推数端口和地址
shaanxituishu_duankouanddizhi="shaanxituishu_duankouanddizhi"
#陕西异常
shaanxi_except="shaanxiexcept"
#授权码失效时间
shaanxi_time="shaanxi_time"
#重复授权
shaanxi_chongfushouquan="shaanxi_chongfushouquan"
#授权码失效或无效
shaanxi_sqmshixiao="shaanxi_sqmshixiao"

#陕西(新)--加密
shaanxi_response_new_jiami = os.path.join(current_dir,'shaanxinewjiami.json')
#认证授权--加密
shaanxi_renzheng_jiami="shaanxi_renzheng_jiami"
#涉税接口--加密
shaanxi_sheshui_jiami="shaanxi_sheshui_jiami"
#贷款授信接口--加密
shaanxi_dksx_jiami="shaanxi_dksx_jiami"
#贷款授信接口--加密
shaanxi_dhxx_jiami="shaanxi_dhxx_jiami"
#贷后信息接口--加密
shaanxi_tuishu_jiami="shaanxi_tuishu_jiami"
#陕西推数端口和地址--加密
shaanxituishu_duankouanddizhi_jiami="shaanxituishu_duankouanddizhi_jiami"
#陕西异常--加密
shaanxi_except_jiami="shaanxi_except_jiami"
#授权码失效时间--加密
shaanxi_time_jiami="shaanxi_time_jiami"
#重复授权--加密
shaanxi_chongfushouquan_jiami="shaanxi_chongfushouquan_jiami"
#授权码失效或无效--加密
shaanxi_sqmshixiao_jiami="shaanxi_sqmshixiao_jiami"


#陕西(最新)--加密
shaanxi_response_newjiami = os.path.join(current_dir,'shaanxirealnewjiami.json')
#认证授权--最新加密
shaanxi_renzheng_newjiami="shaanxi_renzheng_newjiami"
#涉税接口--最新加密
shaanxi_sheshui_newjiami="shaanxi_sheshui_newjiami"
#贷款授信接口--最新加密
shaanxi_dksx_newjiami="shaanxi_dksx_newjiami"
#贷款授信接口--最新加密
shaanxi_dhxx_newjiami="shaanxi_dhxx_newjiami"
#贷后信息接口--最新加密
shaanxi_tuishu_newjiami="shaanxi_tuishu_newjiami"
#陕西推数端口和地址--最新加密
shaanxituishu_duankouanddizhi_newjiami="shaanxituishu_duankouanddizhi_newjiami"
#陕西异常--最新加密
shaanxi_except_newjiami="shaanxi_except_newjiami"
#授权码失效时间--最新加密
shaanxi_time_newjiami="shaanxi_time_newjiami"
#重复授权--最新加密
shaanxi_chongfushouquan_newjiami="shaanxi_chongfushouquan_newjiami"
#授权码失效或无效--最新加密
shaanxi_sqmshixiao_newjiami="shaanxi_sqmshixiao_newjiami"
#报文开始--最新加密
shaanxi_first_newjiami="shaanxi_first"
#报文结尾--最新加密
shaanxi_last_newjiami="shaanxi_last"


#湖北
HUBEI_RESPONSE = os.path.join(current_dir,'hubei.json')
HUBEI_HDPT_SQXX="HDPT.SQXX"
HUBEI_HDPT_QYXX_ENTERPRISE="HDPT.QYXX.ENTERPRISE"
HUBEI_HDPT_QYXX_BUSSINESS="HDPT.QYXX.BUSSINESS"
HUBEI_HDPT_QYXX="HDPT.QYXX"
HUBEI_HDPT_DKJG="HDPT.DKJG"
HUBEI_HDPT_DKYE="HDPT.DKYE"
HUBEI_EXCEPT="HDPT.EXCEPT"
HUBEI_NSRLX_TYPE1 = "1"
HUBEI_NSRLX_TYPE2 = "2"
HUBEI_NSRLX_TYPE3 = "3"
#湖北个体工商户
HUBEI_RESPONSE_GTGSH = os.path.join(current_dir,'hubeigtgsh.json')

#湖北webservice
HUBEI_RESPONSE_WEBS = os.path.join(current_dir,'hubeiweb.json')
HUBEI_HDPT_SQXX_WEBS="HDPT.SQXX"
HUBEI_HDPT_QYXX_ENTERPRISE_WEBS="HDPT.QYXX.ENTERPRISE"
HUBEI_HDPT_QYXX_BUSSINESS_WEBS="HDPT.QYXX.BUSSINESS"
HUBEI_HDPT_QYXX_WEBS="HDPT.QYXX"
HUBEI_HDPT_DKJG_WEBS="HDPT.DKJG"
HUBEI_HDPT_DKYE_WEBS="HDPT.DKYE"
HUBEI_EXCEPT_WEBS="HDPT.EXCEPT"
HUBEI_NSRLX_TYPE1_WEBS = "1"
HUBEI_NSRLX_TYPE2_WEBS = "2"
HUBEI_NSRLX_TYPE3_WEBS = "3"
#湖北个体工商户webservice
HUBEI_RESPONSE_GTGSH_WEBS = os.path.join(current_dir,'hubeigtgshweb.json')


#湖南
hunan_response=os.path.join(current_dir,'hunan.json')
HUNAN_AUTH = "authorization"
HUNAN_LOAN = "dmzLoanMsgReceiveService"
HUNAN_AFTER = "dmzLoanAfterMsgReceiveService"
HUNAN_SMSAUTH="SMSAuthService"
HUNAN_SMSVS="SMSVerService"
HUNAN_TFSERVICE="transferService"
HUNAN_AUTH_EXCEPT = "authorizationEXCEPT"
HUNAN_LOAN_EXCEPT = "dmzLoanMsgReceiveServiceEXCEPT"
HUNAN_AFTER_EXCEPT = "dmzLoanAfterMsgReceiveServiceEXCEPT"
HUNAN_SMSAUTH_EXCEPT="SMSAuthServiceEXCEPT"
HUNAN_SMSVS_EXCEPT="SMSVerServiceEXCEPT"
HUNAN_TFSERVICE_EXCEPT="transferServiceEXCEPT"

#海南
hainan_response=os.path.join(current_dir,'hainan.json')
HAINAN_AUTH = "authorization"
HAINAN_TFSERVICE="transferService"
HAINAN_LOAN = "dmzLoanMsgReceiveService"
HAINAN_AFTER = "dmzLoanAfterMsgReceiveService"
HAINAN_AUTH_EXCEPT = "authorizationExcept"
HAINAN_TFSERVICE_EXCEPT = "transferServiceExcept"
HAINAN_LOAN_EXCEPT = "dmzLoanMsgReceiveServiceExcept"
HAINAN_AFTER_EXCEPT = "dmzLoanAfterMsgReceiveServiceExcept"

#福建
fujian_response = os.path.join(current_dir,'fujian.json')
#认证取数纳税人基础信息
fujian_NSRJCXX="NSRJCXX.QUERY.SY.JS"
#认证取数获取纳税人扩展信息
fujian_NSRXXKZ="NSRXXKZ.QUERY.SY.JS"
#获取稽查案件信息
fujian_AJXX="AJXX.QUERY.SY.JS"
#获取纳税人资格认定结果表信息
fujian_NSRZGXXJGB="NSRZGXXJGB.QUERY.SY.JS"
#获取企业利润表（一般企业会计制度）信息
fujian_YBQYLRB="YBQYLRB.QUERY.SY.JS"
#获取一般企业资产负债表信息
fujian_YBQYZCFZB="YBQYZCFZB.QUERY.SY.JS"
#获取企业利润表信息
fujian_QYLRB="QYLRB.QUERY.SY.JS"
#获取批准机构信息
fujian_PZJGXX="PZJGXX.QUERY.SY.JS"
#获取投资方信息
fujian_TZFXX="TZFXX.QUERY.SY.JS"
#获取分支机构信息
fujian_FZJGXX="FZJGXX.QUERY.SY.JS"
#获取总机构信息
fujian_ZZJGXX="ZZJGXX.QUERY.SY.JS"
#获取企业违法违章信息
fujian_SSWFXWDJ="SSWFXWDJ.QUERY.SY.JS"
#获取申报信息
fujian_SBXX="SBXX.QUERY.SY.JS"
#获取一般纳税人申报明细表信息
fujian_XQYZCFZB="XQYZCFZB.QUERY.SY.JS"
#获取小企业利润年报信息
fujian_XQYLRBNB="XQYLRBNB.QUERY.SY.JS"
#获取信用等级信息
fujian_XYDJ="XYDJ.QUERY.SY.JS"
#获取单户纳税人授权信息
fujian_DHNSRSQXX="DHNSRSQXX.QUERY.SY.JS"
#获取已授权纳税人最新数据推送
fujian_NSRSQ="NSRSQ.SAVE.SY.JS"
#获取企业变更信息
fujian_BGDJMX="BGDJMX.QUERY.SY.JS"
#获取企业资产负债表（企业会计制度)信息
fujian_QYZCFZB="QYZCFZB.QUERY.SY.JS"
#获取企业利润表（小企业会计制度）
fujian_XQYLRB="XQYLRB.QUERY.SY.JS"
#获取企业财报申报主表信息
fujian_ZLBSCJB="ZLBSCJB.QUERY.SY.JS"
#获取小规模纳税人申报明细主表
fujian_XGMNSR="XGMNSR.QUERY.SY.JS"
#获取一般纳税人申报明细主表
fujian_YBNSR="YBNSR.QUERY.SY.JS"
#获取企业征收信息
fujian_YJSF="YJSF.QUERY.SY.JS"
#反馈信息接口
fujian_SYHZFK= "SYHZFK.SAVE.SY.JS"
#反馈信息异常
fujian_EXCEPT= "SYHZFK.SAVE.SY.EXCEPT"

#大连
dalian_response = os.path.join(current_dir,'dalian.json')
#P0300银行提供税局身份认证申请信息接口
dalian_P0300="P0300"
#P0301银行请求税局身份认证接口
dalian_P0301="P0301"
#P0302银行传送电子授权书文件给税局接口
dalian_P0302="P0302"
#P0303银行回传授信结果给税局接口
dalian_P0303="P0303"
#P0304银行向银税互动平台传输贷款数据接口
dalian_P0304="P0304"
#P0305涉税数据查询接口
dalian_P0305="P0305"
#P0306银行向银税互动平台传输贷款结清信息接口
dalian_P0306="P0306"
#P0307银行向银税互动平台提交续期贷款信息接口
dalian_P0307="P0307"
#异常请求
dalian_PEXCEPT="PEXCEPT"

#广东
GUANGDONG_RESPONSE = os.path.join(current_dir, 'guangdong.json')
#查询纳税人授权申请信息
GUANGDONG_PRONSRJRCPYYXX="gov.gdntax.nfzx.csi.ssxxwebservice.ISsxxWebserviceCsi.proNsrJrCpYyxx"
#查询纳税人是否授权1
GUANGDONG_PRONSRNSRSQZT="gov.gdntax.nfzx.csi.ssxxwebservice.ISsxxWebserviceCsi.proNsrNsrsqzt"
#贷前查询纳税人3年历史涉税信息
GUANGDONG_PRONSRSQSSXX="gov.gdntax.nfzx.csi.ssxxwebservice.ISsxxWebserviceCsi.proNsrSqSsxx"
#贷前、贷后实时查询纳税人发票开具信息2
GUANGDONG_PRONSRGFFPKJXX="gov.gdntax.nfzx.csi.ssxxwebservice.ISsxxWebserviceCsi.proNsrGfFpKjXx"
#回写给税务局金融机构的信贷审批结果
GUANGDONG_PRODSFHXAFTER="gov.gdntax.nfzx.csi.ssxxwebservice.ISsxxWebserviceCsi.proDsfHxAfter"
#贷后实时查询纳税人的涉税信息1
GUANGDONG_PRONSRSQSSXXA="gov.gdntax.nfzx.csi.ssxxwebservice.ISsxxWebserviceCsi.proNsrSqssxxAfter"
#查询风险防控信息
GUANGDONG_PROJRFXFKXX="gov.gdntax.nfzx.csi.ssxxwebservice.ISsxxWebserviceCsi.proJrFxfkxx"
#查询金融机构未回写客户明细信息
GUANGDONG_PRODSFSQANDHXCOUNTQUERY="gov.gdntax.nfzx.csi.ssxxwebservice.ISsxxWebserviceCsi.proDsfSqAndHxCountQuery"

##贷后实时查询纳税人的涉税信息1（nsrsbh=91442000MA53695161）
GUANGDONG_RESPONSE1 = os.path.join(current_dir,'guangdong1.json')
GUANGDONG_PRONSRSQSSXXA1="gov.gdntax.nfzx.csi.ssxxwebservice.ISsxxWebserviceCsi.proNsrSqssxxAfter"

#宁波
ningbo_response=os.path.join(current_dir,'ningbo.json')
#获取纳税人授权信息
ningbo_qysqxxQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.qysqxxQuery"
#获取企业基础信息
ningbo_nsrjcxxQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.nsrjcxxQuery"
#获取企业基础信息扩展
ningbo_nsrxxkzQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.nsrxxkzQuery"
#获取企业申报信息
ningbo_sbxxQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.sbxxQuery"
#获取一般纳税人申报明细主表
ningbo_ybnsrQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.ybnsrQuery"
##获取小规模纳税人申报明细主表
ningbo_xgmnsrQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.xgmnsrQuery"
#获取企业财报申报主表信息
ningbo_zlbscjbQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.zlbscjbQuery"
#获取企业资产负债表（企业会计制度）信息
ningbo_qyzcfzbQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.qyzcfzbQuery"
#获取企业利润表（企业会计制度）信息
ningbo_qylrbQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.qylrbQuery"
#获取企业资产负债表（一般企业会计准则）信息
ningbo_ybqyzcfzbQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.ybqyzcfzbQuery"
#获取企业利润表（一般企业会计准则）信息
ningbo_ybqylrbQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.ybqylrbQuery"
#获取企业资产负债表（小企业会计准则）
ningbo_xqyzcfzbQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.xqyzcfzbQuery"
#获取企业利润表（小企业会计准则）
ningbo_xqylrbQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.xqylrbQuery"
#获取企业利润表（小企业会计准则）年报信息
ningbo_xqylrbnbQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.xqylrbnbQuery"
#获取企业征收信息
ningbo_qyzsxxQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.qyzsxxQuery"
#获取纳税人信用级别
ningbo_xydjQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.xydjQuery"
#获取个体生产经营纳税申报信息
ningbo_gtscjynssbQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.gtscjynssbQuery"
#获取企业稽查案件信息
ningbo_ajxxQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.ajxxQuery"
#获取纳税人已授权但未申请贷款的信息（没有报文）
ningbo_qysqxxplQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.qysqxxplQuery"
#授信基本信息反馈
ningbo_sxjbxxTran="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.sxjbxxTran"
#法人授权解除（没有报文）
ningbo_frsqjcTran="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.frsqjcTran"
#查询企业违章信息
ningbo_qywfwzQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.qywfwzQuery"
#获取企业变更信息
ningbo_bgdjmxQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.bgdjmxQuery"
#获取企业批准机构接口
ningbo_pzjgxxQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.pzjgxxQuery"
#获取企业投资方接口
ningbo_tzfxxQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.tzfxxQuery"
#获取企业分支机构接口
ningbo_fzjgxxQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.fzjgxxQuery"
#获取企业欠税信息接口
ningbo_qyqsxxQuery="gov.etax.dzswj.nbdzswj.service.syhd.ISyhdFrService.qyqsxxQuery"
#获取token接口
ningbo_token="token"


# 山西
shanxi_response = os.path.join(current_dir,'shanxi.json')
# 注册接口
shanxi_register = "ZX_SXGSZC"
# 贷后反馈接口
shanxi_feedback = "feedback"
# 取数、贷后取数接口
shanxi_Fetching = "ZX_SXGS"
# 贷款申请审批结果接口
shanxi_dksqspjg = "dksqspjg"

#黑龙江
HLjiang_response = os.path.join(current_dir, 'HLjiang.json')
#贷后反馈接口
HLjiang_FHDKJYEDFSS="DZSWJ.YSHD.DK.FHDKJYEDFSS"



#内蒙古航信推数
neimenggu_response = os.path.join(current_dir,'neimenggu--shuijutuishu.json')
#获取验证码接口
neimenggu_y1="YSHD001"
#企业认证接口
neimenggu_y2="YSHD002"
#取数接口
neimenggu_y3="YSHD003"
#企业贷款接收接口
neimenggu_y5="YSHD005"
#企业贷款接收接口
neimenggu_y6="YSHD006"
#获取验证码接口异常
neimenggu_y1_except="YSHD001EXCEPT"
#企业认证接口异常
neimenggu_y2_except="YSHD002EXCEPT"
#企业贷款接收接口异常
neimenggu_y5_except="YSHD005EXCEPT"
#企业贷款接收接口异常
neimenggu_y6_except="YSHD006EXCEPT"
#无产品-银行端企业贷款支用明细情况接口
neimenggu_wu_y7="YSHD007WU"
#无产品-银行端企业贷款支用明细情况接口异常
neimenggu_wu_y7_except="YSHD007WUEXCEPT"
#有产品-银行端企业贷款支用明细情况接口
neimenggu_you_y7="YSHD007YOU"
#有产品-银行端企业贷款支用明细情况接口异常
neimenggu_you_y7_except="YSHD007YOUEXCEPT"
#有产品-获取验证码接口
neimenggu_you_y1="YSHD001_YOU"
#有产品-企业认证接口
neimenggu_you_y2="YSHD002_YOU"
#有产品-取数接口
neimenggu_you_y3="YSHD003_YOU"
#有产品-企业贷款接收接口
neimenggu_you_y5="YSHD005_YOU"
#有产品-企业贷款接收接口
neimenggu_you_y6="YSHD006_YOU"
#有产品-获取验证码接口异常
neimenggu_y1_you_except="YSHD001EXCEPT_YOU"
#有产品-企业认证接口异常
neimenggu_y2_you_except="YSHD002EXCEPT_YOU"
#有产品-企业贷款接收接口异常
neimenggu_y5_you_except="YSHD005EXCEPT_YOU"
#有产品-企业贷款接收接口异常
neimenggu_y6_you_except="YSHD006EXCEPT_YOU"
#有产品-service_code不存在与接口文档
neimenggu_noservicecode_except="YSHDSERVICECODE_EXCEPT"
#无产品-service_id不存在与接口文档
neimenggu_noserviceid_except="YSHDSERVICEID_EXCEPT"

#贵州
guizhou_response = os.path.join(current_dir,'guizhou.json')
#短信验证码申请发送接口
guizhou_nsrdxyzmsqfs="nsrdxyzmsqfs"
#短信验证码申请发送接口异常
guizhou_nsrdxyzmsqfs_except="nsrdxyzmsqfs_except"
#贷款申请信息接口
guizhou_dksqxx="dksqxx"
#异常
guizhou_dksqxx_except="dksqxx_except"
#贷款中信申请信息接口小规模纳税人
guizhouzx_dksqxx="dksqxxzx"
#款中信申请信息异常
guizhouzx_dksqxx_except="dksqxxzx_except"
#贷款中信申请信息接口一般纳税人
guizhouzxyb_dksqxx="dksqxxzxyb"

#四川
SICHUAN_RESPONSE = os.path.join(current_dir,'sichuan.json')
SC_TOKEN_URL="token"
SC_HMD_DZSWJ_CX_NSXXNEW_URL="SC.HMD.DZSWJ.CX.NSXXNEW"
SC_HMD_DZSWJ_JY_TBSXZTNEW_URL="SC.HMD.DZSWJ.JY.TBSXZTNEW"
SC_HMD_DZSWJ_JY_TBDKZT_URL="SC.HMD.DZSWJ.JY.TBDKZT"

#河北
hebei_response = os.path.join(current_dir,'hebei.json')
HE_QT_YSHD_DZSWJ_ISSXXSERVICE_SAVEDHXX="HE.QT.YSHD.DZSWJ.ISSXXSERVICE.SAVEDHXX"
HE_QT_YSHD_DZSWJ_ISSXXSERVICE_SAVEDHXX_EXCEPT="HE.QT.YSHD.DZSWJ.ISSXXSERVICE.SAVEDHXXEXCEPT"
HE_QT_YSHD_DZSWJ_ISSXXSERVICE_SAVECXHZXX="HE.QT.YSHD.DZSWJ.ISSXXSERVICE.SAVECXHZXX"
HE_QT_YSHD_DZSWJ_ISSXXSERVICE_SAVEDKQYMXXX="HE.QT.YSHD.DZSWJ.ISSXXSERVICE.SAVEDKQYMXXX"
HE_DJ_DDDL_DZSWJ_ILOGINSERVICE_UPLOGINNOLIST="HE.DJ.DDDL.DZSWJ.ILOGINSERVICE.UPLOGINNOLIST"
HE_QT_YSHD_DZSWJ_ISSXXSERVICE_SENDMESSAGETOFR="HE.QT.YSHD.DZSWJ.ISSXXSERVICE.SENDMESSAGETOFR"
HE_QT_YSHD_DZSWJ_ISSXXSERVICE_CHECKMESSAGE="HE.QT.YSHD.DZSWJ.ISSXXSERVICE.CHECKMESSAGE"


#深圳
SHENZHEN_RESPONSE = os.path.join(current_dir, 'shenzhen.json')
SHENZHEN_SUIE = 'suie'
#JCXX
SHENZHEN_GET_DATA01 = 'getData01'
#JCXX不正常
SHENZHEN_GET_BUZHENGCHANGDATA01 = 'getDatabuzhengchang01'
#JCXX注销
SHENZHEN_GET_ZHUXIAODATA01 = 'getDatazhuxiao01'
#JCXX清算
SHENZHEN_GET_QINGSUANDATA01 = 'getDataqingsuan01'
#JCXX其他
SHENZHEN_GET_QITADATA01 = 'getDataqita01'
#BGXX
SHENZHEN_GET_DATA02 = 'getData02'
#TZFXX
SHENZHEN_GET_DATA03 = 'getData03'
#SBXX
SHENZHEN_GET_DATA04 = 'getData04'
#XGMSB
SHENZHEN_GET_DATA05 = 'getData05'
#YBNSRZZSSBB
SHENZHEN_GET_DATA06 = 'getData06'
#ZSXX
SHENZHEN_GET_DATA07 = 'getData07'
#LRB
SHENZHEN_GET_DATA08 = 'getData08'
#ZCFZB
SHENZHEN_GET_DATA09 = 'getData09'
#WFWZXX
SHENZHEN_GET_DATA10 = 'getData10'
#JC_AJXX
SHENZHEN_GET_DATA11 = 'getData11'
#NSRZGRDXX
SHENZHEN_GET_DATA12 = 'getData12'
#XYDJ
SHENZHEN_GET_DATA13 = 'getData13'
SHENZHEN_GET_DATA14 = 'getData14'
SHENZHEN_FAPIAO = 'fapiao'
SHENZHEN_AFTERLOAD = "afterload"
SHENZHEN_EXCEPT = "except"
SHENZHEN_FKXX="fkxx"
SHENZHEN_CXSSXXDKZQN="cxssxxDkzqn"


#重庆
chongqing_response = os.path.join(current_dir,'chongqing.json')
#获取token的认证接口
chongqing_loanToken="loanToken"
#税务取数接口
chongqing_loanData = "loanData"
#反馈token--跟贷前用的同一个接口
#chongqing_fankuiToken = "fankuiToken"



#上海
SHANGHAI_RESPONSE = os.path.join(current_dir, 'shanghai.json')

SHANGHAI_AUTH = 'auth'
SHANGHAI_GETTAXINFO = 'getTaxInfo'
SHANGHAI_RECEIVECREDITINFOADD = "receiveCreditInfoAdd"
SHANGHAI_BANKAUTHORIZATIONCHANGE = "bankAuthorizationChange"
SHANGHAI_BANKRECEIVEAPPLYREVOCATION = "bankReceiveApplyRevocation"
SHANGHAI_RECEIVECREDITINFOUPDATE = "receiveCreditInfoUpdate"
SHANGHAI_RECEIVEAFTERCREDITINFOUPDATE = "receiveAfterCreditInfoUpdate"
SHANGHAI_BANKRECEIVEMINGXIINFO = "bankReceiveMingxiInfo"
SHANGHAI_RECEIVEAFTERCREDITINFOADD = "receiveAfterCreditInfoAdd"

#四川new
NEWSICHUAN_RESPONSE = os.path.join(current_dir, 'sichuannew.json')

NEWSICHUAN_YSHDSQSJCX = 'YSHDSQSJCX'
NEWSICHUAN_YSHDSQSJCX_EXCEPT = 'YSHDSQSJCX_EXCEPT'
NEWSICHUAN_YSHDSSXXCX = "YSHDSSXXCX"
NEWSICHUAN_YSHDSSXXCX_EXCEPT = "YSHDSSXXCX_EXCEPT"
NEWSICHUAN_YSHDYWBLQK = "YSHDYWBLQK"
NEWSICHUAN_YSHDYWBLQK_EXCEPT = "YSHDYWBLQK_EXCEPT"
NEWSICHUAN_YSHDDKMXSJHX = "YSHDDKMXSJHX"
NEWSICHUAN_YSHDDKMXSJHX_EXCEPT = "YSHDDKMXSJHX_EXCEPT"
NEWSICHUAN_YSHDDKHZSJHX = "YSHDDKHZSJHX"
NEWSICHUAN_YSHDDKHZSJHX_EXCEPT = "YSHDDKHZSJHX_EXCEPT"
NEWSICHUAN_YSHDYHSXMX = "YSHDYHSXMX"
NEWSICHUAN_YSHDYHSXMX_EXCEPT = "YSHDYHSXMX_EXCEPT"
NEWSICHUAN_YSHDYHJCSX = "YSHDYHJCSX"
NEWSICHUAN_YSHDYHJCSX_EXCEPT = "YSHDYHJCSX_EXCEPT"
NEWSICHUAN_GETKEY = "GETKEY"

#甘肃
GANSU_RESPONSE = os.path.join(current_dir, 'gansu.json')
#获取Token
GANSU_GETTOKEN = 'getToken'
#获取Token异常
GANSU_EXCEPT = 'getException'
#订单获取
GANSU_ORDERNUMGET = 'orderNumGet'
#企业基础数据获取接口
GANSU_BASEMESGET = 'baseMesGet'
#申报信息获取接口
GANSU_SBMESGET = 'SbMesGet'
#缴税信息获取接口
GANSU_JSMESGET = 'JsMesGet'
#财务报表获取接口
GANSU_CWMESGET = 'CwMesGet'
#当月申报信息获取接口
GANSU_DYSBMESGET = 'DySbMesGet'
#当月缴税信息获取接口
GANSU_DYJSMESGET = 'DyJsMesGet'
#当月财务报表获取接口
GANSU_DYCWMESGET = 'DyCwMesGet'
#审批结果反馈接口
GANSU_ORDERMESSET = 'OrderMesSet'
#特殊情况订单终止反馈接口
GANSU_ORDERSTOP = 'OrderStop'
#查询订单情况
GANSU_ORDERMESGET = 'OrderMesGet'
#违法违章信息获取接口
GANSU_WFWZMESGET = 'wfwzMesGet'
#稽查查补信息获取接口
GANSU_JCCBMESGET = 'jccbMesGet'
#未反馈订单号获取接口
GANSU_FKMESGET = 'FkMesGet'
#变更信息获取接口
GANSU_BGMESGET = 'bgMesGet'
#留底退税信息获取接口
GANSU_LDTSMESGET = 'ldtsMesGet'
#订单获取补偿接口
GANSU_ORDERNUMCOMPENSATEGET = 'orderNumCompensateGet'




#天津发改委
tianjin2_response = os.path.join(current_dir,'tianjin_fagaiwei.json')
#认证
tianjin2_auth = "yshd.service.rzxx"
#取数01
tianjin2_qushu01 = "yshd.service.cxssxx01"
#取数02
tianjin2_qushu02 = "yshd.service.cxssxx02"
#取数03
tianjin2_qushu03 = "yshd.service.cxssxx03"
#取数04
tianjin2_qushu04 = "yshd.service.cxssxx04"
#取数05
tianjin2_qushu05 = "yshd.service.cxssxx05"
#取数06
tianjin2_qushu06 = "yshd.service.cxssxx06"
#取数07
tianjin2_qushu07 = "yshd.service.cxssxx07"
#取数08
tianjin2_qushu08 = "yshd.service.cxssxx08"
#取数09
tianjin2_qushu09 = "yshd.service.cxssxx09"
#取数10
tianjin2_qushu10 = "yshd.service.cxssxx10"
#取数11
tianjin2_qushu11 = "yshd.service.cxssxx11"
#取数12
tianjin2_qushu12 = "yshd.service.cxssxx12"
#取数17
tianjin2_qushu17 = "yshd.service.cxssxx17"
#取数18
tianjin2_qushu18 = "yshd.service.cxssxx18"
#取数19
tianjin2_qushu19 = "yshd.service.cxssxx19"
#取数20
tianjin2_qushu20 = "yshd.service.cxssxx20"
#反馈明细
tianjin2_mxxx = "yshd.service.mxxx"
#授信信息
tianjin2_sxxx = "yshd.service.sxxx"
#放款信息
tianjin2_fkxx = "yshd.service.fkxx"


#天津发改委神码税局接口
tianjin2_response_shenma = os.path.join(current_dir,'tianjin_shenma.json')
#认证
tianjin2_auth_shenma = "yshd.service.rzxx_shenma"
#取数01
tianjin2_qushu01_shenma = "yshd.service.cxssxx01_shenma"
#取数02
tianjin2_qushu02_shenma = "yshd.service.cxssxx02_shenma"
#取数03
tianjin2_qushu03_shenma = "yshd.service.cxssxx03_shenma"
#取数04
tianjin2_qushu04_shenma = "yshd.service.cxssxx04_shenma"
#取数05
tianjin2_qushu05_shenma = "yshd.service.cxssxx05_shenma"
#取数06
tianjin2_qushu06_shenma = "yshd.service.cxssxx06_shenma"
#取数07
tianjin2_qushu07_shenma = "yshd.service.cxssxx07_shenma"
#取数08
tianjin2_qushu08_shenma = "yshd.service.cxssxx08_shenma"
#取数09
tianjin2_qushu09_shenma = "yshd.service.cxssxx09_shenma"
#取数10
tianjin2_qushu10_shenma = "yshd.service.cxssxx10_shenma"
#取数11
tianjin2_qushu11_shenma = "yshd.service.cxssxx11_shenma"
#取数12
tianjin2_qushu12_shenma = "yshd.service.cxssxx12_shenma"
#取数17
tianjin2_qushu17_shenma = "yshd.service.cxssxx17_shenma"
#取数18
tianjin2_qushu18_shenma = "yshd.service.cxssxx18_shenma"
#取数19
tianjin2_qushu19_shenma = "yshd.service.cxssxx19_shenma"
#取数20
tianjin2_qushu20_shenma = "yshd.service.cxssxx20_shenma"
#反馈明细
tianjin2_mxxx_shenma = "yshd.service.mxxx_shenma"
#授信信息
tianjin2_sxxx_shenma = "yshd.service.sxxx_shenma"
#放款信息
tianjin2_fkxx_shenma = "yshd.service.fkxx_shenma"







#辽宁256
liaoning_response = os.path.join(current_dir,'liaoning.json')
#辽宁128加解密
liaoning_response128 = os.path.join(current_dir,'liaoning128.json')
#授权取数
liaoning_auth = "shouquan"
liaoning_auth_except = "shouquanExcept"
liaoning_preloan = "preloan"
liaoning_preloan_except = "preloanExcept"

#浙江
zhejiang_response = os.path.join(current_dir,'zhejiang.json')
#getbgxx
zhejiang_getbgxx="getbgxx"
#getcwkjzdbaxx
zhejiang_getcwkjzdbaxx="getcwkjzdbaxx"
#getfzjgxx
zhejiang_getfzjgxx="getfzjgxx"
#getjcajxx
zhejiang_getjcajxx="getjcajxx"
#getjksxx
zhejiang_getjksxx="getjksxx"
#getnsrjcxx
zhejiang_getnsrjcxx="getnsrjcxx"
#getnsrzgxx
zhejiang_getnsrzgxx="getnsrzgxx"
#getqsxx
zhejiang_getqsxx="getqsxx"
#getqylrxx_n
zhejiang_getqylrxx_n="getqylrxx_n"
#getqyzcfzxx_n
zhejiang_getqyzcfzxx_n="getqyzcfzxx_n"
#getsbxx
zhejiang_getsbxx="getsbxx"
#gettzfxx
zhejiang_gettzfxx="gettzfxx"
#getwfxwdjxx
zhejiang_getwfxwdjxx="getwfxwdjxx"
#getwszxx
zhejiang_getwszxx="getwszxx"
#getxgmnsrsbxx
zhejiang_getxgmnsrsbxx="getxgmnsrsbxx"
#getxqylrnbxx
zhejiang_getxqylrnbxx="getxqylrnbxx"
#getxqylrxx
zhejiang_getxqylrxx="getxqylrxx"
#getxqyxjllxx
zhejiang_getxqyxjllxx="getxqyxjllxx"
#getxqyzcfzxx
zhejiang_getxqyzcfzxx="getxqyzcfzxx"
#getybnsrsbxx
zhejiang_getybnsrsbxx="getybnsrsbxx"
#getybqylrxx
zhejiang_getybqylrxx="getybqylrxx"
#getybqyxjllxx
zhejiang_getybqyxjllxx="getybqyxjllxx"
#getybqyzcfzxx
zhejiang_getybqyzcfzxx="getybqyzcfzxx"
#getyjsk
zhejiang_getyjsk="getyjsk"
#getzlbscjxx
zhejiang_getzlbscjxx="getzlbscjxx"
#getzzjgxx
zhejiang_getzzjgxx="getzzjgxx"
#getqyxjllxx_n
zhejiang_getqyxjllxx_n="getqyxjllxx_n"
#getqyjszh
zhejiang_getqyjszh="getqyjszh"
#getqyldts
zhejiang_getqyldts="getqyldts"
#getfpmyhz
zhejiang_getfpmyhz="getfpmyhz"
#dzdzgetsyqyxx
zhejiang_dzdzgetsyqyxx="dzdzgetsyqyxx"
#getqyxyjb
zhejiang_getqyxyjb="getqyxyjb"
#getqyxyjb
zhejiang_getqyxyjb="getqyxyjb"
#dzdzgetxyqyxx
zhejiang_dzdzgetxyqyxx="dzdzgetxyqyxx"
#zjjckgetjcxx
zhejiang_zjjckgetjcxx="zjjckgetjcxx"
#zjjckgetscqysbhz
zhejiang_zjjckgetscqysbhz="zjjckgetscqysbhz"
#zjjckgettsths
zhejiang_zjjckgettsths="zjjckgettsths"
#zjjckgetcktssp
zhejiang_zjjckgetcktssp="zjjckgetcktssp"
#zjjckgetwmqymtshz
zhejiang_zjjckgetwmqymtshz="zjjckgetwmqymtshz"
#zjexception
zhejiang_zjexception="zjexception"

#山东
shandong_response = os.path.join(current_dir,'shandong.json')
shandong_nsrsxxx = "nsrsxxx"
shandong_nsrsxxx_except = "nsrsxxxExcept"
shandong_nsrzyxx = "nsrzyxx"
shandong_nsrzyxx_except = "nsrzyxxExcept"
shandong_yhhzxx = "yhhzxx"
shandong_yhhzxx_except = "yhhzxxExcept"
shandong_yhfhmx = "yhfhmx"
shandong_yhfhmx_except = "yhfhmxExcept"
shandong_other = "other"
shandong_other_except = "otherExcept"

#盛京用
shengjin_response = os.path.join(current_dir,'shengjinesb.json')