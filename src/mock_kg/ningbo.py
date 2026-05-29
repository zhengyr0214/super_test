# -*- coding: utf-8 -*-
from flask import Flask, request, render_template, jsonify, after_this_request

def ningbo_sw():
    global nb_zkg,qysqxxQuery,nsrjcxxQuery,nsrxxkzQuery,pzjgxxQuery,bgdjmxQuery,tzfxxQuery,fzjgxxQuery,sbxxQuery,ybnsrQuery,xgmnsrQuery,zlbscjbQuery,qyzcfzbQuery,qylrbQuery,ybqyzcfzbQuery,ybqylrbQuery,xqyzcfzbQuery,xqylrbQuery,xqylrbnbQuery,qyzsxxQuery,xydjQuery,qyqsxxQuery,qywfwzQuery,gtscjynssbQuery,ajxxQuery,qysqxxQuery_response_data_zdy,nsrjcxxQuery_response_data_zdy,nsrxxkzQuery_response_data_zdy,pzjgxxQuery_response_data_zdy,bgdjmxQuery_response_data_zdy,tzfxxQuery_response_data_zdy,fzjgxxQuery_response_data_zdy,sbxxQuery_response_data_zdy,ybnsrQuery_response_data_zdy,xgmnsrQuery_response_data_zdy,zlbscjbQuery_response_data_zdy,qyzcfzbQuery_response_data_zdy,qylrbQuery_response_data_zdy,ybqyzcfzbQuery_response_data_zdy,ybqylrbQuery_response_data_zdy,xqyzcfzbQuery_response_data_zdy,xqylrbnbQuery_response_data_zdy,qyzsxxQuery_response_data_zdy,xydjQuery_response_data_zdy,qyqsxxQuery_response_data_zdy,qywfwzQuery_response_data_zdy,gtscjynssbQuery_response_data_zdy,ajxxQuery_response_data_zdy# 声明 nb_zkg 为全局变量
    if request.method == 'POST':
        # 更新 nb_zkg 的值
        if 'nb_zkg' in request.form:
            nb_zkg = request.form['nb_zkg']
        if 'qysqxxQuery' in request.form:
            qysqxxQuery = str(request.form['qysqxxQuery'])
            qysqxxQuery_response_data_zdy = request.form['qysqxxQuery_custom_response']
        if 'nsrjcxxQuery' in request.form:
            nsrjcxxQuery = str(request.form['nsrjcxxQuery'])
            nsrjcxxQuery_response_data_zdy = request.form['nsrjcxxQuery_custom_response']
        if 'nsrxxkzQuery' in request.form:
            nsrxxkzQuery = str(request.form['nsrxxkzQuery'])
            nsrxxkzQuery_response_data_zdy = request.form['nsrxxkzQuery_custom_response']
        if 'pzjgxxQuery' in request.form:
            pzjgxxQuery = str(request.form['pzjgxxQuery'])
            pzjgxxQuery_response_data_zdy = request.form['pzjgxxQuery_custom_response']
        if 'bgdjmxQuery' in request.form:
            bgdjmxQuery = str(request.form['bgdjmxQuery'])
            bgdjmxQuery_response_data_zdy = request.form['bgdjmxQuery_custom_response']
        if 'tzfxxQuery' in request.form:
            tzfxxQuery = str(request.form['tzfxxQuery'])
            tzfxxQuery_response_data_zdy = request.form['tzfxxQuery_custom_response']
        if 'fzjgxxQuery' in request.form:
            fzjgxxQuery = str(request.form['fzjgxxQuery'])
            fzjgxxQuery_response_data_zdy = request.form['fzjgxxQuery_custom_response']
        if 'sbxxQuery' in request.form:
            sbxxQuery = str(request.form['sbxxQuery'])
            sbxxQuery_response_data_zdy = request.form['sbxxQuery_custom_response']
        if 'ybnsrQuery' in request.form:
            ybnsrQuery = str(request.form['ybnsrQuery'])
            ybnsrQuery_response_data_zdy = request.form['ybnsrQuery_custom_response']
        if 'xgmnsrQuery' in request.form:
            xgmnsrQuery = str(request.form['xgmnsrQuery'])
            xgmnsrQuery_response_data_zdy = request.form['xgmnsrQuery_custom_response']
        if 'zlbscjbQuery' in request.form:
            zlbscjbQuery = str(request.form['zlbscjbQuery'])
            zlbscjbQuery_response_data_zdy = request.form['zlbscjbQuery_custom_response']
        if 'qyzcfzbQuery' in request.form:
            qyzcfzbQuery = str(request.form['qyzcfzbQuery'])
            qyzcfzbQuery_response_data_zdy = request.form['qyzcfzbQuery_custom_response']
        if 'qylrbQuery' in request.form:
            qylrbQuery = str(request.form['qylrbQuery'])
            qylrbQuery_response_data_zdy = request.form['qylrbQuery_custom_response']
        if 'ybqyzcfzbQuery' in request.form:
            ybqyzcfzbQuery = str(request.form['ybqyzcfzbQuery'])
            ybqyzcfzbQuery_response_data_zdy = request.form['ybqyzcfzbQuery_custom_response']
        if 'ybqylrbQuery' in request.form:
            ybqylrbQuery = str(request.form['ybqylrbQuery'])
            ybqylrbQuery_response_data_zdy = request.form['ybqylrbQuery_custom_response']
        if 'xqyzcfzbQuery' in request.form:
            xqyzcfzbQuery = str(request.form['xqyzcfzbQuery'])
            xqyzcfzbQuery_response_data_zdy = request.form['xqyzcfzbQuery_custom_response']
        if 'xqylrbnbQuery' in request.form:
            xqylrbnbQuery = str(request.form['xqylrbnbQuery'])
            xqylrbnbQuery_response_data_zdy = request.form['xqylrbnbQuery_custom_response']
        if 'qyzsxxQuery' in request.form:
            qyzsxxQuery = str(request.form['qyzsxxQuery'])
            qyzsxxQuery_response_data_zdy = request.form['qyzsxxQuery_custom_response']
        if 'xydjQuery' in request.form:
            xydjQuery = str(request.form['xydjQuery'])
            xydjQuery_response_data_zdy = request.form['xydjQuery_custom_response']
        if 'qyqsxxQuery' in request.form:
            qyqsxxQuery = str(request.form['qyqsxxQuery'])
            qyqsxxQuery_response_data_zdy = request.form['qyqsxxQuery_custom_response']
        if 'qywfwzQuery' in request.form:
            qywfwzQuery = str(request.form['qywfwzQuery'])
            qywfwzQuery_response_data_zdy = request.form['qywfwzQuery_custom_response']
        if 'gtscjynssbQuery' in request.form:
            gtscjynssbQuery = str(request.form['gtscjynssbQuery'])
            gtscjynssbQuery_response_data_zdy = request.form['gtscjynssbQuery_custom_response']
        if 'ajxxQuery' in request.form:
            ajxxQuery = str(request.form['ajxxQuery'])
            ajxxQuery_response_data_zdy = request.form['ajxxQuery_custom_response']

    return render_template('ningbo.html', nb_zkg=nb_zkg,qysqxxQuery=qysqxxQuery,nsrjcxxQuery=nsrjcxxQuery,nsrxxkzQuery=nsrxxkzQuery,pzjgxxQuery=pzjgxxQuery,bgdjmxQuery=bgdjmxQuery,tzfxxQuery=tzfxxQuery,fzjgxxQuery=fzjgxxQuery,sbxxQuery=sbxxQuery,ybnsrQuery=ybnsrQuery,xgmnsrQuery=xgmnsrQuery,zlbscjbQuery=zlbscjbQuery,qyzcfzbQuery=qyzcfzbQuery,qylrbQuery=qylrbQuery,ybqyzcfzbQuery=ybqyzcfzbQuery,ybqylrbQuery=ybqylrbQuery,xqyzcfzbQuery=xqyzcfzbQuery,xqylrbQuery=xqylrbQuery,xqylrbnbQuery=xqylrbnbQuery,qyzsxxQuery=qyzsxxQuery,xydjQuery=xydjQuery,qyqsxxQuery=qyqsxxQuery,qywfwzQuery=qywfwzQuery,gtscjynssbQuery=gtscjynssbQuery,ajxxQuery=ajxxQuery)
