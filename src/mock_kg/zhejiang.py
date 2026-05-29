# -*- coding: utf-8 -*-
from flask import Flask, request, render_template, jsonify, after_this_request
from super_test.qianshou.bianliang import zhejiang
from super_test.qianshou.bianliang.zhejiang import bianliang,zj_zkg,getNSRJCXX,getNSRZGXX,getBGXX,getTZFXX, getZZJGXX,getFZJGXX,getQYXYJB,getSBXX,getYBNSRSBXX,getXGMNSRSBXX,getYJSK,getJKSXX,getWSZXX,getCWKJZDBAXX,getZLBSCJXX,getQYZCFZXX_N,getYBQYZCFZXX,getXQYLRXX,getXQYLRNBXX,getQYXJLLXX_N,getYBQYXJLLXX,getXQYXJLLXX,getWFXWDJXX,getJCAJXX,getQSXX,getYBQYLRXX,getQYLRXX_N,getXQYZCFZXX,getNSRJCXX_response_data_zdy,getNSRZGXX_response_data_zdy,getBGXX_response_data_zdy,getTZFXX_response_data_zdy,getZZJGXX_response_data_zdy,getFZJGXX_response_data_zdy,getQYXYJB_response_data_zdy,getSBXX_response_data_zdy,getYBNSRSBXX_response_data_zdy,getXGMNSRSBXX_response_data_zdy,getYJSK_response_data_zdy,getJKSXX_response_data_zdy,getWSZXX_response_data_zdy,getCWKJZDBAXX_response_data_zdy,getZLBSCJXX_response_data_zdy,getQYZCFZXX_N_response_data_zdy,getYBQYZCFZXX_response_data_zdy,getXQYZCFZXX_response_data_zdy,getQYLRXX_N_response_data_zdy,getYBQYLRXX_response_data_zdy,getXQYLRXX_response_data_zdy,getQYXJLLXX_N_response_data_zdy,getYBQYXJLLXX_response_data_zdy,getXQYXJLLXX_response_data_zdy,getWFXWDJXX_response_data_zdy,getJCAJXX_response_data_zdy,getQSXX_response_data_zdy,getXQYLRNBXX_response_data_zdy


def zhejiang_sw():
    global zj_zkg, getNSRJCXX,getNSRZGXX,getBGXX,getTZFXX, getZZJGXX,getFZJGXX,getQYXYJB,getSBXX,getYBNSRSBXX,getXGMNSRSBXX,getYJSK,getJKSXX,getWSZXX,getCWKJZDBAXX,getZLBSCJXX,getQYZCFZXX_N,getYBQYZCFZXX,getXQYLRXX,getXQYLRNBXX,getQYXJLLXX_N,getYBQYXJLLXX,getXQYXJLLXX,getWFXWDJXX,getJCAJXX,getQSXX,getYBQYLRXX,getQYLRXX_N,getXQYZCFZXX,getNSRJCXX_response_data_zdy,getNSRZGXX_response_data_zdy,getBGXX_response_data_zdy,getTZFXX_response_data_zdy,getZZJGXX_response_data_zdy,getFZJGXX_response_data_zdy,getQYXYJB_response_data_zdy,getSBXX_response_data_zdy,getYBNSRSBXX_response_data_zdy,getXGMNSRSBXX_response_data_zdy,getYJSK_response_data_zdy,getJKSXX_response_data_zdy,getWSZXX_response_data_zdy,getCWKJZDBAXX_response_data_zdy,getZLBSCJXX_response_data_zdy,getQYZCFZXX_N_response_data_zdy,getYBQYZCFZXX_response_data_zdy,getXQYZCFZXX_response_data_zdy,getQYLRXX_N_response_data_zdy,getYBQYLRXX_response_data_zdy,getXQYLRXX_response_data_zdy,getQYXJLLXX_N_response_data_zdy,getYBQYXJLLXX_response_data_zdy,getXQYXJLLXX_response_data_zdy,getWFXWDJXX_response_data_zdy,getJCAJXX_response_data_zdy,getQSXX_response_data_zdy,getXQYLRNBXX_response_data_zdy# 声明 zkg 和 sz_kyxkg 为全局变量
    if request.method == 'POST':
        # 更新 zj_zkg 的值
        if 'zj_zkg' in request.form:
            zj_zkg = request.form['zj_zkg']
            zhejiang.bianliang("sz_kyxkg", zj_zkg)
        if 'getNSRJCXX' in request.form:
            getNSRJCXX = str(request.form['getNSRJCXX'])
            zhejiang.bianliang("getNSRJCXX", getNSRJCXX)
            getNSRJCXX_response_data_zdy = request.form['getNSRJCXX_custom_response']
            zhejiang.bianliang("getNSRJCXX_response_data_zdy", getNSRJCXX_response_data_zdy)
        if 'getNSRZGXX' in request.form:
            getNSRZGXX = str(request.form['getNSRZGXX'])
            zhejiang.bianliang("getNSRZGXX", getNSRZGXX)
            getNSRZGXX_response_data_zdy = request.form['getNSRZGXX_custom_response']
            zhejiang.bianliang("getNSRZGXX_response_data_zdy", getNSRZGXX_response_data_zdy)
        if 'getBGXX' in request.form:
            getBGXX = str(request.form['getBGXX'])
            zhejiang.bianliang("getBGXX", getBGXX)
            getBGXX_response_data_zdy = request.form['getBGXX_custom_response']
            zhejiang.bianliang("getBGXX_response_data_zdy", getBGXX_response_data_zdy)
        if 'getTZFXX' in request.form:
            getTZFXX = str(request.form['getTZFXX'])
            zhejiang.bianliang("getTZFXX", getTZFXX)
            getTZFXX_response_data_zdy = request.form['getTZFXX_custom_response']
            zhejiang.bianliang("getTZFXX_response_data_zdy", getTZFXX_response_data_zdy)
        if 'getZZJGXX' in request.form:
            getZZJGXX = str(request.form['getZZJGXX'])
            zhejiang.bianliang("getZZJGXX", getZZJGXX)
            getZZJGXX_response_data_zdy = request.form['getZZJGXX_custom_response']
            zhejiang.bianliang("getZZJGXX_response_data_zdy", getZZJGXX_response_data_zdy)
        if 'getFZJGXX' in request.form:
            getFZJGXX = str(request.form['getFZJGXX'])
            zhejiang.bianliang("getFZJGXX", getFZJGXX)
            getFZJGXX_response_data_zdy = request.form['getFZJGXX_custom_response']
            zhejiang.bianliang("getFZJGXX_response_data_zdy", getFZJGXX_response_data_zdy)
        if 'getQYXYJB' in request.form:
            getQYXYJB = str(request.form['getQYXYJB'])
            zhejiang.bianliang("getQYXYJB", getQYXYJB)
            getQYXYJB_response_data_zdy = request.form['getQYXYJB_custom_response']
            zhejiang.bianliang("getQYXYJB_response_data_zdy", getQYXYJB_response_data_zdy)
        if 'getSBXX' in request.form:
            getSBXX = str(request.form['getSBXX'])
            zhejiang.bianliang("getSBXX", getSBXX)
            getSBXX_response_data_zdy = request.form['getSBXX_custom_response']
            zhejiang.bianliang("getSBXX_response_data_zdy", getSBXX_response_data_zdy)
        if 'getYBNSRSBXX' in request.form:
            getYBNSRSBXX = str(request.form['getYBNSRSBXX'])
            zhejiang.bianliang("getYBNSRSBXX", getYBNSRSBXX)
            getYBNSRSBXX_response_data_zdy = request.form['getYBNSRSBXX_custom_response']
            zhejiang.bianliang("getYBNSRSBXX_response_data_zdy", getYBNSRSBXX_response_data_zdy)
        if 'getXGMNSRSBXX' in request.form:
            getXGMNSRSBXX = str(request.form['getXGMNSRSBXX'])
            zhejiang.bianliang("getXGMNSRSBXX", getXGMNSRSBXX)
            getXGMNSRSBXX_response_data_zdy = request.form['getXGMNSRSBXX_custom_response']
            zhejiang.bianliang("getXGMNSRSBXX_response_data_zdy", getXGMNSRSBXX_response_data_zdy)
        if 'getYJSK' in request.form:
            getYJSK = str(request.form['getYJSK'])
            zhejiang.bianliang("getYJSK", getYJSK)
            getYJSK_response_data_zdy = request.form['getYJSK_custom_response']
            zhejiang.bianliang("getYJSK_response_data_zdy", getYJSK_response_data_zdy)
        if 'getJKSXX' in request.form:
            getJKSXX = str(request.form['getJKSXX'])
            zhejiang.bianliang("getJKSXX", getJKSXX)
            getJKSXX_response_data_zdy = request.form['getJKSXX_custom_response']
            zhejiang.bianliang("getJKSXX_response_data_zdy", getJKSXX_response_data_zdy)
        if 'getBGXX' in request.form:
            getWSZXX = str(request.form['getWSZXX'])
            zhejiang.bianliang("getWSZXX", getWSZXX)
            getWSZXX_response_data_zdy = request.form['getWSZXX_custom_response']
            zhejiang.bianliang("getWSZXX_response_data_zdy", getWSZXX_response_data_zdy)
        if 'getCWKJZDBAXX' in request.form:
            getCWKJZDBAXX = str(request.form['getCWKJZDBAXX'])
            zhejiang.bianliang("getCWKJZDBAXX", getCWKJZDBAXX)
            getCWKJZDBAXX_response_data_zdy = request.form['getCWKJZDBAXX_custom_response']
            zhejiang.bianliang("getCWKJZDBAXX_response_data_zdy", getCWKJZDBAXX_response_data_zdy)
        if 'getZLBSCJXX' in request.form:
            getZLBSCJXX = str(request.form['getZLBSCJXX'])
            zhejiang.bianliang("getZLBSCJXX", getZLBSCJXX)
            getZLBSCJXX_response_data_zdy = request.form['getZLBSCJXX_custom_response']
            zhejiang.bianliang("getZLBSCJXX_response_data_zdy", getZLBSCJXX_response_data_zdy)
        if 'getQYZCFZXX_N' in request.form:
            getQYZCFZXX_N = str(request.form['getQYZCFZXX_N'])
            zhejiang.bianliang("getQYZCFZXX_N", getQYZCFZXX_N)
            getQYZCFZXX_N_response_data_zdy = request.form['getQYZCFZXX_N_custom_response']
            zhejiang.bianliang("getQYZCFZXX_N_response_data_zdy", getQYZCFZXX_N_response_data_zdy)
        if 'getYBQYZCFZXX' in request.form:
            getYBQYZCFZXX = str(request.form['getYBQYZCFZXX'])
            zhejiang.bianliang("getYBQYZCFZXX", getYBQYZCFZXX)
            getYBQYZCFZXX_response_data_zdy = request.form['getYBQYZCFZXX_custom_response']
            zhejiang.bianliang("getYBQYZCFZXX_response_data_zdy", getYBQYZCFZXX_response_data_zdy)
        if 'getXQYZCFZXX' in request.form:
            getXQYZCFZXX = str(request.form['getXQYZCFZXX'])
            zhejiang.bianliang("getXQYZCFZXX", getXQYZCFZXX)
            getXQYZCFZXX_response_data_zdy = request.form['getXQYZCFZXX_custom_response']
            zhejiang.bianliang("getXQYZCFZXX_response_data_zdy", getXQYZCFZXX_response_data_zdy)
        if 'getQYLRXX_N' in request.form:
            getQYLRXX_N = str(request.form['getQYLRXX_N'])
            zhejiang.bianliang("getQYLRXX_N", getQYLRXX_N)
            getQYLRXX_N_response_data_zdy = request.form['getQYLRXX_N_custom_response']
            zhejiang.bianliang("getQYLRXX_N_response_data_zdy", getQYLRXX_N_response_data_zdy)
        if 'getXQYLRXX' in request.form:
            getXQYLRXX = str(request.form['getXQYLRXX'])
            zhejiang.bianliang("getXQYLRXX", getXQYLRXX)
            getXQYLRXX_response_data_zdy = request.form['getXQYLRXX_custom_response']
            zhejiang.bianliang("getXQYLRXX_response_data_zdy", getXQYLRXX_response_data_zdy)
        if 'getXQYLRNBXX' in request.form:
            getXQYLRNBXX = str(request.form['getXQYLRNBXX'])
            zhejiang.bianliang("getXQYLRNBXX", getXQYLRNBXX)
            getXQYLRNBXX_response_data_zdy = request.form['getXQYLRNBXX_custom_response']
            zhejiang.bianliang("getXQYLRNBXX_response_data_zdy", getXQYLRNBXX_response_data_zdy)
        if 'getQYXJLLXX_N' in request.form:
            getQYXJLLXX_N = str(request.form['getQYXJLLXX_N'])
            zhejiang.bianliang("getQYXJLLXX_N", getQYXJLLXX_N)
            getQYXJLLXX_N_response_data_zdy = request.form['getQYXJLLXX_N_custom_response']
            zhejiang.bianliang("getQYXJLLXX_N_response_data_zdy", getQYXJLLXX_N_response_data_zdy)
        if 'getYBQYXJLLXX' in request.form:
            getYBQYXJLLXX = str(request.form['getYBQYXJLLXX'])
            zhejiang.bianliang("getYBQYXJLLXX", getYBQYXJLLXX)
            getYBQYXJLLXX_response_data_zdy = request.form['getYBQYXJLLXX_custom_response']
            zhejiang.bianliang("getYBQYXJLLXX_response_data_zdy", getYBQYXJLLXX_response_data_zdy)
        if 'getXQYXJLLXX' in request.form:
            getXQYXJLLXX = str(request.form['getXQYXJLLXX'])
            zhejiang.bianliang("getXQYXJLLXX", getXQYXJLLXX)
            getXQYXJLLXX_response_data_zdy = request.form['getXQYXJLLXX_custom_response']
            zhejiang.bianliang("getXQYXJLLXX_response_data_zdy", getXQYXJLLXX_response_data_zdy)
        if 'getWFXWDJXX' in request.form:
            getWFXWDJXX = str(request.form['getWFXWDJXX'])
            zhejiang.bianliang("getWFXWDJXX", getWFXWDJXX)
            getWFXWDJXX_response_data_zdy = request.form['getWFXWDJXX_custom_response']
            zhejiang.bianliang("getWFXWDJXX_response_data_zdy", getWFXWDJXX_response_data_zdy)
        if 'getJCAJXX' in request.form:
            getJCAJXX = str(request.form['getJCAJXX'])
            zhejiang.bianliang("getJCAJXX", getJCAJXX)
            getJCAJXX_response_data_zdy = request.form['getJCAJXX_custom_response']
            zhejiang.bianliang("getJCAJXX_response_data_zdy", getJCAJXX_response_data_zdy)
        if 'getQSXX' in request.form:
            getQSXX = str(request.form['getQSXX'])
            zhejiang.bianliang("getQSXX", getQSXX)
            getQSXX_response_data_zdy = request.form['getQSXX_custom_response']
            zhejiang.bianliang("getQSXX_response_data_zdy", getQSXX_response_data_zdy)
        if 'getYBQYLRXX' in request.form:
            getYBQYLRXX = str(request.form['getYBQYLRXX'])
            zhejiang.bianliang("getYBQYLRXX", getYBQYLRXX)
            getYBQYLRXX_response_data_zdy = request.form['getYBQYLRXX_custom_response']
            zhejiang.bianliang("getYBQYLRXX_response_data_zdy", getYBQYLRXX_response_data_zdy)

    return render_template('zhejiang.html', zj_zkg=zj_zkg,getNSRJCXX=getNSRJCXX,getNSRZGXX=getNSRZGXX,getBGXX=getBGXX,getTZFXX=getTZFXX,getZZJGXX=getZZJGXX,getFZJGXX=getFZJGXX,getQYXYJB=getQYXYJB,getSBXX=getSBXX,getYBNSRSBXX=getYBNSRSBXX,getXGMNSRSBXX=getXGMNSRSBXX,getYJSK=getYJSK,getJKSXX=getJKSXX,getWSZXX=getWSZXX,getCWKJZDBAXX=getCWKJZDBAXX,getZLBSCJXX=getZLBSCJXX,getQYZCFZXX_N=getQYZCFZXX_N,getYBQYZCFZXX=getYBQYZCFZXX,getXQYZCFZXX=getXQYZCFZXX,getXQYLRXX=getXQYLRXX,getXQYLRNBXX=getXQYLRNBXX,getQYXJLLXX_N=getQYXJLLXX_N,getYBQYXJLLXX=getYBQYXJLLXX,getXQYXJLLXX=getXQYXJLLXX,getWFXWDJXX=getWFXWDJXX,getJCAJXX=getJCAJXX,getQSXX=getQSXX,getYBQYLRXX=getYBQYLRXX,getQYLRXX_N=getQYLRXX_N)


def get_kg(var_name):
    value = getattr(zhejiang, var_name)
    return value
