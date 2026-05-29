# -*- coding: utf-8 -*-
from flask import Flask, request, render_template, jsonify, after_this_request


def fujian_sw():
    global fj_zkg,NSRJCXX,NSRXXKZ,PZJGXX,BGDJMX,TZFXX,FZJGXX,ZZJGXX,SSWFXWDJ,AJXX,SBXX,YJSF,XQYZCFZB,XQYLRB,YBNSR,XGMNSR,NSRZGXXJGB,ZLBSCJB,QYZCFZB,QYLRB,YBQYZCFZB,YBQYLRB,XQYLRBNB,XYDJ,NSRSQ,DHNSRSQXX,NSRJCXX_response_data_zdy,NSRXXKZ_response_data_zdy,PZJGXX_response_data_zdy,BGDJMX_response_data_zdy,TZFXX_response_data_zdy,FZJGXX_response_data_zdy,ZZJGXX_response_data_zdy,SSWFXWDJ_response_data_zdy,AJXX_response_data_zdy,SBXX_response_data_zdy,YJSF_response_data_zdy,XQYZCFZB_response_data_zdy,XQYLRB_response_data_zdy,YBNSR_response_data_zdy,XGMNSR_response_data_zdy,NSRZGXXJGB_response_data_zdy,ZLBSCJB_response_data_zdy,QYZCFZB_response_data_zdy,QYLRB_response_data_zdy,YBQYZCFZB_response_data_zdy,YBQYLRB_response_data_zdy,XQYLRBNB_response_data_zdy,XYDJ_response_data_zdy,NSRSQ_response_data_zdy,DHNSRSQXX_response_data_zdy# 声明 fj_zkg 为全局变量
    if request.method == 'POST':
        # 更新 fj_zkg 的值
        if 'fj_zkg' in request.form:
            fj_zkg = request.form['fj_zkg']
        if 'NSRJCXX' in request.form:
            NSRJCXX = str(request.form['NSRJCXX'])
            NSRJCXX_response_data_zdy = request.form['NSRJCXX_custom_response']
        if 'NSRXXKZ' in request.form:
            NSRXXKZ = str(request.form['NSRXXKZ'])
            NSRXXKZ_response_data_zdy = request.form['NSRXXKZ_custom_response']
        if 'PZJGXX' in request.form:
            PZJGXX = str(request.form['PZJGXX'])
            PZJGXX_response_data_zdy = request.form['PZJGXX_custom_response']
        if 'BGDJMX' in request.form:
            BGDJMX = str(request.form['BGDJMX'])
            BGDJMX_response_data_zdy = request.form['BGDJMX_custom_response']
        if 'TZFXX' in request.form:
            TZFXX = str(request.form['TZFXX'])
            TZFXX_response_data_zdy = request.form['TZFXX_custom_response']
        if 'FZJGXX' in request.form:
            FZJGXX = str(request.form['FZJGXX'])
            FZJGXX_response_data_zdy = request.form['FZJGXX_custom_response']
        if 'ZZJGXX' in request.form:
            ZZJGXX = str(request.form['ZZJGXX'])
            ZZJGXX_response_data_zdy = request.form['ZZJGXX_custom_response']
        if 'SSWFXWDJ' in request.form:
            SSWFXWDJ = str(request.form['SSWFXWDJ'])
            SSWFXWDJ_response_data_zdy = request.form['SSWFXWDJ_custom_response']
        if 'AJXX' in request.form:
            AJXX = str(request.form['AJXX'])
            AJXX_response_data_zdy = request.form['AJXX_custom_response']
        if 'SBXX' in request.form:
            SBXX = str(request.form['SBXX'])
            SBXX_response_data_zdy = request.form['SBXX_custom_response']
        if 'YJSF' in request.form:
            YJSF = str(request.form['YJSF'])
            YJSF_response_data_zdy = request.form['YJSF_custom_response']
        if 'XQYZCFZB' in request.form:
            XQYZCFZB = str(request.form['XQYZCFZB'])
            XQYZCFZB_response_data_zdy = request.form['XQYZCFZB_custom_response']
        if 'XQYLRB' in request.form:
            XQYLRB = str(request.form['XQYLRB'])
            XQYLRB_response_data_zdy = request.form['XQYLRB_custom_response']
        if 'YBNSR' in request.form:
            YBNSR = str(request.form['YBNSR'])
            YBNSR_response_data_zdy = request.form['YBNSR_custom_response']
        if 'XGMNSR' in request.form:
            XGMNSR = str(request.form['XGMNSR'])
            XGMNSR_response_data_zdy = request.form['XGMNSR_custom_response']
        if 'NSRZGXXJGB' in request.form:
            NSRZGXXJGB = str(request.form['NSRZGXXJGB'])
            NSRZGXXJGB_response_data_zdy = request.form['NSRZGXXJGB_custom_response']
        if 'ZLBSCJB' in request.form:
            ZLBSCJB = str(request.form['ZLBSCJB'])
            ZLBSCJB_response_data_zdy = request.form['ZLBSCJB_custom_response']
        if 'QYZCFZB' in request.form:
            QYZCFZB = str(request.form['QYZCFZB'])
            QYZCFZB_response_data_zdy = request.form['QYZCFZB_custom_response']
        if 'QYLRB' in request.form:
            QYLRB = str(request.form['QYLRB'])
            QYLRB_response_data_zdy = request.form['QYLRB_custom_response']
        if 'YBQYZCFZB' in request.form:
            YBQYZCFZB = str(request.form['YBQYZCFZB'])
            YBQYZCFZB_response_data_zdy = request.form['YBQYZCFZB_custom_response']
        if 'YBQYLRB' in request.form:
            YBQYLRB = str(request.form['YBQYLRB'])
            YBQYLRB_response_data_zdy = request.form['YBQYLRB_custom_response']
        if 'XQYLRBNB' in request.form:
            XQYLRBNB = str(request.form['XQYLRBNB'])
            XQYLRBNB_response_data_zdy = request.form['XQYLRBNB_custom_response']
        if 'XYDJ' in request.form:
            XYDJ = str(request.form['XYDJ'])
            XYDJ_response_data_zdy = request.form['XYDJ_custom_response']
        if 'NSRSQ' in request.form:
            NSRSQ = str(request.form['NSRSQ'])
            NSRSQ_response_data_zdy = request.form['NSRSQ_custom_response']
        if 'DHNSRSQXX' in request.form:
            DHNSRSQXX = str(request.form['DHNSRSQXX'])
            DHNSRSQXX_response_data_zdy = request.form['DHNSRSQXX_custom_response']

    return render_template('fujian.html', fj_zkg=fj_zkg,NSRJCXX=NSRJCXX,NSRXXKZ=NSRXXKZ,PZJGXX=PZJGXX,BGDJMX=BGDJMX,TZFXX=TZFXX,FZJGXX=FZJGXX,ZZJGXX=ZZJGXX,SSWFXWDJ=SSWFXWDJ,AJXX=AJXX,SBXX=SBXX,YJSF=YJSF,XQYZCFZB=XQYZCFZB,XQYLRB=XQYLRB,YBNSR=YBNSR,XGMNSR=XGMNSR,NSRZGXXJGB=NSRZGXXJGB,ZLBSCJB=ZLBSCJB,QYZCFZB=QYZCFZB,QYLRB=QYLRB,YBQYZCFZB=YBQYZCFZB,YBQYLRB=YBQYLRB,XQYLRBNB=XQYLRBNB,XYDJ=XYDJ,NSRSQ=NSRSQ,DHNSRSQXX=DHNSRSQXX)
