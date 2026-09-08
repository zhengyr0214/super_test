# ===== 数据文件管理 API =====
import os as _os, json as _json
from flask import Flask, session,request,jsonify,send_file
from config.runtime_paths import MOCK_TEXT_DIR as MOCK_TEXT_DIR_PATH, NSRMC_MAP_FILE as NSRMC_MAP_FILE_PATH

MOCK_TEXT_DIR = _os.fspath(MOCK_TEXT_DIR_PATH)
NSRMC_MAP_FILE = _os.fspath(NSRMC_MAP_FILE_PATH)

def api_data_file_upload():
    try:
        tax_id = request.form.get('tax_id', '').strip()
        file_type = request.form.get('type', 'fp').strip()
        uploaded = request.files.get('file')
        if not tax_id or not uploaded:
            return jsonify({'success': False, 'error': '缺少参数'})
        if not uploaded.filename.endswith('.json'):
            return jsonify({'success': False, 'error': '仅支持JSON文件'})
        filename = 'rpa_{}_{}.json'.format(file_type, tax_id)
        filepath = _os.path.join(MOCK_TEXT_DIR, filename)
        uploaded.save(filepath)
        return jsonify({'success': True, 'filename': filename})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

def api_data_file_list():
    files = []
    if _os.path.exists(MOCK_TEXT_DIR):
        for f in sorted(_os.listdir(MOCK_TEXT_DIR)):
            if f.endswith('.json'):
                fp = _os.path.join(MOCK_TEXT_DIR, f)
                size = _os.path.getsize(fp)
                size_str = '{}B'.format(size) if size < 1024 else '{}KB'.format(size // 1024)
                tax_id = ''
                file_type = ''
                parts = f.replace('.json', '').split('_')
                if len(parts) >= 4:
                    file_type = parts[1]
                    tax_id = '_'.join(parts[2:])
                files.append({'name': f, 'size': size_str, 'tax_id': tax_id, 'file_type': file_type})
    return jsonify({'files': files})

def api_data_file_preview():
    filename = request.args.get('file', '')
    filepath = _os.path.join(MOCK_TEXT_DIR, filename)
    if not _os.path.exists(filepath):
        return jsonify({'success': False, 'error': '文件不存在'})
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read(50000)
    if len(content) >= 50000:
        content += '\n\n... (文件过大，仅展示前 50KB)'
    return jsonify({'success': True, 'content': content})

def api_data_file_download():
    filename = request.args.get('file', '')
    filepath = _os.path.join(MOCK_TEXT_DIR, filename)
    if not _os.path.exists(filepath):
        return jsonify({'success': False, 'error': '文件不存在'})
    return send_file(filepath, as_attachment=True, download_name=filename)

def api_data_file_delete():
    filename = request.args.get('file', '')
    filepath = _os.path.join(MOCK_TEXT_DIR, filename)
    if _os.path.exists(filepath):
        _os.remove(filepath)
    return jsonify({'success': True})

def api_data_file_map():
    try:
        if request.method == 'GET':
            data = {}
            if _os.path.exists(NSRMC_MAP_FILE):
                with open(NSRMC_MAP_FILE, 'r', encoding='utf-8') as f:
                    data = _json.load(f)
            return jsonify({'data': data})

        if request.method == 'DELETE':
            tax_id = request.args.get('tax_id', '')
            data = {}
            if _os.path.exists(NSRMC_MAP_FILE):
                with open(NSRMC_MAP_FILE, 'r', encoding='utf-8') as f:
                    data = _json.load(f)
            if tax_id in data:
                del data[tax_id]
                with open(NSRMC_MAP_FILE, 'w', encoding='utf-8') as f:
                    _json.dump(data, f, ensure_ascii=False, indent=2)
            return jsonify({'success': True})

        body = request.get_json()
        tax_id = body.get('tax_id', '').strip()
        company = body.get('company', '').strip()
        if not tax_id or not company:
            return jsonify({'success': False, 'error': '缺少参数'})

        data = {}
        if _os.path.exists(NSRMC_MAP_FILE):
            with open(NSRMC_MAP_FILE, 'r', encoding='utf-8') as f:
                data = _json.load(f)

        data[tax_id] = company
        with open(NSRMC_MAP_FILE, 'w', encoding='utf-8') as f:
            _json.dump(data, f, ensure_ascii=False, indent=2)
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})