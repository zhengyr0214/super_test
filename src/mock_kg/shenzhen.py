# -*- coding: utf-8 -*-
from flask import Flask, request, render_template, jsonify, after_this_request

def shenzhen_sw():
    global sz_zkg,cxssxx,cxssxx_response_data_zdy# 声明 sz_zkg 为全局变量
    if request.method == 'POST':
        # 更新 sz_zkg 的值
        if 'sz_zkg' in request.form:
            sz_zkg = request.form['sz_zkg']
        if 'cxssxx' in request.form:
            cxssxx = str(request.form['cxssxx'])
            cxssxx_response_data_zdy = request.form['cxssxx_custom_response']

    return render_template('shenzhen.html', sz_zkg=sz_zkg,cxssxx=cxssxx)