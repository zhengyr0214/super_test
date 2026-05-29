# -*- coding: utf-8 -*-
from flask import Flask, request, render_template, jsonify, after_this_request

def guangdong_sw():
    global gd_zkg,proNsrJrCpYyxx,proNsrNsrsqzt,proNsrSqSsxx,proNsrJrCpYyxx_response_data_zdy,proNsrNsrsqzt_response_data_zdy,proNsrSqSsxx_response_data_zdy# 声明 sz_zkg 为全局变量
    if request.method == 'POST':
        # 更新 gd_zkg 的值
        if 'gd_zkg' in request.form:
            gd_zkg = request.form['gd_zkg']
        if 'proNsrJrCpYyxx' in request.form:
            proNsrJrCpYyxx = str(request.form['proNsrJrCpYyxx'])
            proNsrJrCpYyxx_response_data_zdy = request.form['proNsrJrCpYyxx_custom_response']
        if 'proNsrNsrsqzt' in request.form:
            proNsrNsrsqzt = str(request.form['proNsrNsrsqzt'])
            proNsrNsrsqzt_response_data_zdy = request.form['proNsrNsrsqzt_custom_response']
        if 'proNsrSqSsxx' in request.form:
            proNsrSqSsxx = str(request.form['proNsrSqSsxx'])
            proNsrSqSsxx_response_data_zdy = request.form['proNsrSqSsxx_custom_response']

    return render_template('guangdong.html', gd_zkg=gd_zkg,proNsrJrCpYyxx=proNsrJrCpYyxx,proNsrNsrsqzt=proNsrNsrsqzt,proNsrSqSsxx=proNsrSqSsxx)
