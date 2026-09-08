from flask import jsonify, request, send_file
import json
from datetime import datetime
import logging
import os
import pandas as pd
import traceback
from werkzeug.utils import secure_filename

from config.logging_config import setup_logging
from config.runtime_paths import BUGS_FILE, UPLOADS_DIR

# 在程序最开始配置日志
setup_logging(
    log_level=logging.DEBUG,
    log_dir="logs",
    console_output=True,
    file_output=True
)

logger = logging.getLogger(__name__)

# 数据存储文件
DATA_FILE = os.fspath(BUGS_FILE)

# Excel文件上传配置
ALLOWED_EXTENSIONS = {'xlsx', 'xls'}
UPLOAD_FOLDER = os.fspath(UPLOADS_DIR)

# 确保上传文件夹存在
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    """检查文件扩展名是否允许"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def load_bugs():
    logger.info("获取BUG列表-开始处理")
    try:
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            response = json.load(f)
            logger.info("获取BUG列表-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("获取BUG列表-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def save_bugs(bugs):
    logger.info("保存BUG-开始处理")
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            respons = json.dump(bugs, f, ensure_ascii=False, indent=2)
            logger.info("保存BUG-处理完成！响应内容如下：%s", respons)
    except Exception as e:
        logger.error("保存BUG-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def get_stats():
    logger.info("获取BUG统计-开始处理")
    try:
        bugs = load_bugs()
        # 计算统计数据
        total_bugs = len(bugs)
        today = datetime.now().strftime('%Y-%m-%d')
        today_bugs = len([b for b in bugs if b['feedbackDate'] == today])
        pending_bugs = len([b for b in bugs if b['status'] != '关闭'])
        response = jsonify({
            'totalBugs': total_bugs,
            'todayBugs': today_bugs,
            'pendingBugs': pending_bugs
        })
        logger.info("获取BUG统计-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("获取BUG统计-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def get_buglist():
    logger.info("查询BUG-开始处理")
    try:
        bugs = load_bugs()

        # 支持简单查询
        query = request.args.get('q')
        if query:
            query = query.lower()
            bugs = [b for b in bugs if
                    query in b['title'].lower() or
                    query in b['handler'].lower()]
        response = jsonify(bugs)
        logger.info("查询BUG-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("查询BUG-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def add_bug():
    """添加新BUG"""
    logger.info("新增BUG-开始处理")
    try:
        data = request.json
        requirement_id_raw = data.get('requirementId')
        requirement_title = str(data.get('requirementTitle') or '').strip()

        if requirement_id_raw in (None, '') or not requirement_title:
            return jsonify({'success': False, 'error': '请先关联需求'}), 400

        try:
            requirement_id = int(requirement_id_raw)
        except (TypeError, ValueError):
            return jsonify({'success': False, 'error': '关联需求无效'}), 400

        bugs = load_bugs()
        logger.debug("新建BUG")
        # 生成新ID
        if bugs:
            # 确保所有id都是整数
            bugs_with_valid_id = [b for b in bugs if isinstance(b.get('id'), int)]
            new_id = max([b['id'] for b in bugs_with_valid_id]) + 1 if bugs_with_valid_id else 1
        else:
            new_id = 1

        # 创建新BUG
        new_bug = {
            'id': new_id,
            'module': data.get('module', ''),
            'title': data['title'],
            'status': data['status'],
            'expectedResult': data['expectedResult'],
            'feedbackDate': data['feedbackDate'],
            'handler': data.get('handler', ''),
            'operationSteps': data['operationSteps'],
            'requirementId': requirement_id,
            'requirementTitle': requirement_title,
            'images': data.get('images', [])
        }

        bugs.append(new_bug)
        save_bugs(bugs)

        response = jsonify({'success': True, 'id': new_id})
        logger.info("新增BUG-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("新增BUG-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def update_bug(bug_id):
    """更新BUG信息"""
    logger.info("更新BUG-开始处理")
    try:
        data = request.json
        requirement_id_raw = data.get('requirementId')
        requirement_title = str(data.get('requirementTitle') or '').strip()

        if requirement_id_raw in (None, '') or not requirement_title:
            return jsonify({'success': False, 'error': '请先关联需求'}), 400

        try:
            requirement_id = int(requirement_id_raw)
        except (TypeError, ValueError):
            return jsonify({'success': False, 'error': '关联需求无效'}), 400

        bugs = load_bugs()
        # 查找要更新的BUG
        for bug in bugs:
            if bug['id'] == bug_id:
                bug['module'] = data['module']  # 新增
                bug['title'] = data['title']
                bug['status'] = data['status']
                bug['expectedResult'] = data['expectedResult']
                bug['feedbackDate'] = data['feedbackDate']
                bug['handler'] = data['handler']
                bug['operationSteps'] = data['operationSteps']
                bug['requirementId'] = requirement_id
                bug['requirementTitle'] = requirement_title
                break

        save_bugs(bugs)
        response = jsonify({'success': True})
        logger.info("更新BUG-处理完成！响应报文如下：%s", response)
        return response
    except Exception as e:
        logger.error("更新BUG-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


# ============ 新增的导入Excel功能 ============

def import_excel():
    """导入Excel文件"""
    logger.info("导入Excel-开始处理")
    try:
        # 检查是否有文件
        if 'file' not in request.files:
            logger.error("导入Excel-没有文件")
            return jsonify({'success': False, 'error': '没有文件'}), 400

        file = request.files['file']

        # 检查文件名
        if file.filename == '':
            logger.error("导入Excel-没有选择文件")
            return jsonify({'success': False, 'error': '没有选择文件'}), 400

        # 检查文件类型
        if not allowed_file(file.filename):
            logger.error("导入Excel-不支持的文件类型: %s", file.filename)
            return jsonify({'success': False, 'error': '只支持.xlsx和.xls格式'}), 400

        # 保存上传的文件
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        logger.info("导入Excel-文件已保存到: %s", filepath)

        # 读取Excel文件
        try:
            # 读取所有工作表
            excel_data = pd.read_excel(filepath, sheet_name=None)
            logger.info("导入Excel-检测到工作表: %s", list(excel_data.keys()))

            # 加载现有的BUG数据
            existing_bugs = load_bugs()
            if existing_bugs == "程序出错了！":
                existing_bugs = []

            # 准备结果统计
            results = {
                'total_sheets': len(excel_data),
                'total_records': 0,
                'success_count': 0,
                'failed_count': 0,
                'failed_records': []
            }

            # 验证状态值
            valid_statuses = ['待确认', '修复中', '验证中', '关闭']

            # 遍历所有工作表
            for sheet_name, df in excel_data.items():
                logger.info("导入Excel-处理工作表: %s, 记录数: %d", sheet_name, len(df))

                # 确保列名匹配（处理可能的列名差异）
                column_mapping = {
                    '所属模块': 'module',  # 新增
                    '标题': 'title',
                    '状态': 'status',
                    '操作步骤': 'operationSteps',
                    '预期结果': 'expectedResult',
                    '反馈时间': 'feedbackDate',
                    '处理人': 'handler'
                }

                # 重命名列
                df = df.rename(columns={k: column_mapping[k] for k in column_mapping if k in df.columns})

                # 检查必需的列是否存在
                required_columns = ['module', 'title', 'status', 'operationSteps', 'expectedResult', 'feedbackDate', 'handler']
                missing_columns = [col for col in required_columns if col not in df.columns]

                if missing_columns:
                    logger.warning("导入Excel-工作表%s缺少列: %s", sheet_name, missing_columns)
                    continue

                # 处理每一行数据
                for index, row in df.iterrows():
                    results['total_records'] += 1

                    try:
                        # 跳过空行
                        if pd.isna(row['title']) or pd.isna(row['status']):
                            results['failed_count'] += 1
                            results['failed_records'].append({
                                'sheet': sheet_name,
                                'row': index + 2,  # +2是因为Excel行号从1开始，且标题行是第一行
                                'error': '标题或状态为空'
                            })
                            continue

                        # 验证状态值
                        status = str(row['status']).strip()
                        if status not in valid_statuses:
                            results['failed_count'] += 1
                            results['failed_records'].append({
                                'sheet': sheet_name,
                                'row': index + 2,
                                'error': f'状态值无效: {status}，有效值为: {", ".join(valid_statuses)}'
                            })
                            continue

                        # 处理反馈时间
                        feedback_date = row['feedbackDate']
                        if pd.isna(feedback_date):
                            results['failed_count'] += 1
                            results['failed_records'].append({
                                'sheet': sheet_name,
                                'row': index + 2,
                                'error': '反馈时间为空'
                            })
                            continue

                        # 转换日期格式
                        if isinstance(feedback_date, pd.Timestamp):
                            feedback_date = feedback_date.strftime('%Y-%m-%d')
                        else:
                            try:
                                feedback_date = str(feedback_date).strip()
                                # 尝试解析日期
                                if len(feedback_date) == 10 and feedback_date[4] == '-' and feedback_date[7] == '-':
                                    # 已经是YYYY-MM-DD格式
                                    pass
                                else:
                                    # 尝试转换
                                    feedback_date = pd.to_datetime(feedback_date).strftime('%Y-%m-%d')
                            except:
                                results['failed_count'] += 1
                                results['failed_records'].append({
                                    'sheet': sheet_name,
                                    'row': index + 2,
                                    'error': f'反馈时间格式无效: {feedback_date}'
                                })
                                continue

                        # 生成新ID
                        if existing_bugs and len(existing_bugs) > 0:
                            bugs_with_valid_id = [b for b in existing_bugs if isinstance(b.get('id'), int)]
                            if bugs_with_valid_id:
                                new_id = max([b['id'] for b in bugs_with_valid_id]) + 1
                            else:
                                new_id = 1
                        else:
                            new_id = 1

                        # 创建新BUG对象
                        new_bug = {
                            'id': new_id,
                            'module': str(row['module']).strip(),  # 新增
                            'title': str(row['title']).strip(),
                            'status': status,
                            'operationSteps': str(row['operationSteps']).strip() if not pd.isna(
                                row['operationSteps']) else '',
                            'expectedResult': str(row['expectedResult']).strip() if not pd.isna(
                                row['expectedResult']) else '',
                            'feedbackDate': feedback_date,
                            'handler': str(row['handler']).strip() if not pd.isna(row['handler']) else '',
                            'images': []  # Excel导入不支持图片
                        }

                        # 添加到现有BUG列表
                        existing_bugs.append(new_bug)
                        results['success_count'] += 1

                        logger.debug("导入Excel-成功导入记录: %s", new_bug['title'])

                    except Exception as e:
                        logger.error("导入Excel-处理行%d失败: %s", index + 2, str(e))
                        results['failed_count'] += 1
                        results['failed_records'].append({
                            'sheet': sheet_name,
                            'row': index + 2,
                            'error': str(e)
                        })
                        continue

            # 保存所有BUG数据
            save_bugs(existing_bugs)

            # 清理上传的文件
            if os.path.exists(filepath):
                os.remove(filepath)
                logger.info("导入Excel-已清理临时文件: %s", filepath)

            logger.info("导入Excel-导入完成，结果: %s", results)

            return jsonify({
                'success': True,
                **results
            })

        except Exception as e:
            logger.error("导入Excel-读取Excel文件失败: %s", str(e))
            logger.error(traceback.format_exc())

            # 清理上传的文件
            if os.path.exists(filepath):
                os.remove(filepath)

            return jsonify({'success': False, 'error': f'读取Excel文件失败: {str(e)}'}), 500

    except Exception as e:
        logger.error("导入Excel-捕获异常: %s", str(e))
        logger.error(traceback.format_exc())
        return jsonify({'success': False, 'error': str(e)}), 500
