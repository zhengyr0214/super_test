# -*- coding: utf-8 -*-
from flask import Flask, request, render_template, jsonify, after_this_request

def xiamen_sw():
    global xm_zkg,dqjk,dqjk_response_data_zdy# 声明 sz_zkg 为全局变量
    if request.method == 'POST':
        # 更新 xm_zkg 的值
        if 'xm_zkg' in request.form:
            xm_zkg = request.form['xm_zkg']
        if 'dqjk' in request.form:
            dqjk = str(request.form['dqjk'])
            dqjk_response_data_zdy = request.form['dqjk_custom_response']

    return render_template('xiamen.html', xm_zkg=xm_zkg,dqjk=dqjk)