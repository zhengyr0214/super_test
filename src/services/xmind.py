#!/usr/bin/env python3
"""
测试用例执行工具后端 - 完整修复版
"""
import random
import os
import json
import uuid
import mimetypes
from datetime import datetime
from pathlib import Path
from werkzeug.utils import secure_filename

from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
import xmindparser
import subprocess
import sys

packages = ['flask', 'flask-cors', 'xmindparser', 'pillow']
subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + packages)

from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
import xmindparser

app = Flask(__name__)
CORS(app)

BASE_DIR = Path(__file__).parent.absolute()
DATA_DIR = BASE_DIR / "/home/tdops/python/super_test_new/src/test_tool_data"
PROJECTS_DIR = DATA_DIR / "projects"
ATTACHMENTS_DIR = DATA_DIR / "attachments"

for directory in [DATA_DIR, PROJECTS_DIR, ATTACHMENTS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

PROJECTS_FILE = DATA_DIR / "projects.json"


# 初始化项目文件
def init_projects_file():
    """初始化项目文件，确保它是有效的JSON"""
    if not PROJECTS_FILE.exists():
        with open(PROJECTS_FILE, 'w', encoding='utf-8') as f:
            json.dump([], f, ensure_ascii=False, indent=2)
        print(f"已创建项目文件: {PROJECTS_FILE}")
    else:
        # 检查文件内容是否有效
        try:
            with open(PROJECTS_FILE, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if not content:
                    # 文件为空，初始化为空数组
                    with open(PROJECTS_FILE, 'w', encoding='utf-8') as f:
                        json.dump([], f, ensure_ascii=False, indent=2)
                    print(f"已修复空的项目文件: {PROJECTS_FILE}")
                else:
                    # 尝试解析JSON
                    json.loads(content)
        except json.JSONDecodeError:
            # JSON格式错误，重新初始化
            print(f"项目文件格式错误，重新初始化: {PROJECTS_FILE}")
            with open(PROJECTS_FILE, 'w', encoding='utf-8') as f:
                json.dump([], f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"检查项目文件时出错: {e}")
            # 重新初始化
            with open(PROJECTS_FILE, 'w', encoding='utf-8') as f:
                json.dump([], f, ensure_ascii=False, indent=2)


# 在启动时初始化
init_projects_file()


def load_projects():
    """安全地加载项目列表"""
    try:
        if PROJECTS_FILE.exists():
            with open(PROJECTS_FILE, 'r', encoding='utf-8') as f:
                content = f.read().strip()
                if content:
                    return json.loads(content)
        return []
    except Exception as e:
        print(f"加载项目列表失败: {e}")
        # 返回空列表，并尝试修复文件
        init_projects_file()
        return []


def save_projects(projects):
    """保存项目列表"""
    try:
        with open(PROJECTS_FILE, 'w', encoding='utf-8') as f:
            json.dump(projects, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"保存项目列表失败: {e}")
        return False


def load_project(project_id):
    """安全地加载项目数据"""
    try:
        project_file = PROJECTS_DIR / f"{project_id}.json"
        if project_file.exists():
            with open(project_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    except Exception as e:
        print(f"加载项目数据失败 {project_id}: {e}")
        return None


def save_project(project_id, project_data):
    """保存项目数据"""
    try:
        project_file = PROJECTS_DIR / f"{project_id}.json"
        with open(project_file, 'w', encoding='utf-8') as f:
            json.dump(project_data, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        print(f"保存项目数据失败 {project_id}: {e}")
        return False


def generate_id():
    """生成唯一ID - 使用时间戳格式"""
    # 格式: YYYYMMDDHHMMSSmmm_RRRR
    # YYYYMMDDHHMMSS: 年月日时分秒
    # mmm: 毫秒
    # RRRR: 4位随机数
    now = datetime.now()
    timestamp = now.strftime("%Y%m%d%H%M%S")
    milliseconds = f"{now.microsecond // 1000:03d}"  # 3位毫秒
    random_num = f"{random.randint(1000, 9999)}"  # 4位随机数

    return f"{timestamp}{milliseconds}_{random_num}"


def generate_project_id():
    """生成项目ID - 使用更易读的时间戳格式"""
    # 格式: PROJECT_YYYY-MM-DD_HHMMSS
    now = datetime.now()
    date_part = now.strftime("%Y-%m-%d")
    time_part = now.strftime("%H%M%S")
    random_num = f"{random.randint(100, 999)}"  # 3位随机数

    return f"PROJECT_{date_part}_{time_part}_{random_num}"


def parse_xmind_content(content, filename):
    """
    解析XMind内容 - 完整的多级结构解析
    """
    try:
        parsed = xmindparser.xmind_to_dict(str(content))

        if not parsed:
            return {
                "name": os.path.splitext(filename)[0],
                "description": "",
                "modules": [],
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
                "filename": filename
            }

        sheet = parsed[0] if isinstance(parsed, list) else parsed
        root_topic = sheet.get('topic', {})
        project_name = root_topic.get('title', os.path.splitext(filename)[0])

        print(f"开始解析XMind文件: {filename}")
        print(f"项目名称: {project_name}")
        print(f"根节点子节点数量: {len(root_topic.get('topics', []))}")

        def traverse_and_build(topic, parent_path="", depth=0):
            """遍历XMind节点并构建树形结构"""
            if not topic:
                return None

            title = topic.get('title', '').strip()
            if not title:
                return None

            current_path = f"{parent_path} > {title}" if parent_path else title
            subtopics = topic.get('topics', [])

            # 检查是否是测试用例
            is_test_case = False
            preconditions = []
            steps = []
            expected_results = []

            # 检查子节点中是否有明确的测试用例结构
            has_test_structure = False
            for subtopic in subtopics:
                subtopic_title = subtopic.get('title', '').lower().strip()
                # 如果子节点明确是测试用例组成部分，则父节点很可能是测试用例
                if any(keyword in subtopic_title for keyword in
                       ['前置条件',  '操作步骤', '预期结果']):
                    has_test_structure = True
                    break

            # 如果有测试用例结构，进一步解析
            if has_test_structure:
                is_test_case = True
                for subtopic in subtopics:
                    subtopic_title = subtopic.get('title', '').lower().strip()

                    if '前置' in subtopic_title or '条件' in subtopic_title:
                        cond_children = subtopic.get('topics', [])
                        for child in cond_children:
                            cond_title = child.get('title', '').strip()
                            if cond_title and cond_title.lower() not in ['无', '空', 'none']:
                                preconditions.append(cond_title)

                        # 如果没有前置条件子节点，使用备注或默认值
                        if not preconditions:
                            notes = subtopic.get('notes', '')
                            if isinstance(notes, dict):
                                notes = notes.get('plain', {}).get('content', '')
                            if notes:
                                preconditions.append(notes)
                            else:
                                preconditions.append("无")


                    elif '步骤' in subtopic_title or '操作' in subtopic_title:
                        step_children = subtopic.get('topics', [])
                        for child in step_children:
                            step_title = child.get('title', '').strip()
                            if step_title:
                                # 直接使用原始文本，不添加额外序号
                                # XMind中的文本已经包含序号，如"1.查看日志及表"
                                steps.append(step_title)

                        # 如果没有步骤子节点，使用备注
                        if not steps:
                            notes = subtopic.get('notes', '')
                            if isinstance(notes, dict):
                                notes = notes.get('plain', {}).get('content', '')
                            if notes:
                                # 备注也不添加额外序号
                                steps.append(notes)

                    elif '预期' in subtopic_title or '结果' in subtopic_title:
                        result_children = subtopic.get('topics', [])
                        for child in result_children:
                            result_title = child.get('title', '').strip()
                            if result_title:
                                expected_results.append(result_title)

                        # 如果没有预期结果子节点，使用备注
                        if not expected_results:
                            notes = subtopic.get('notes', '')
                            if isinstance(notes, dict):
                                notes = notes.get('plain', {}).get('content', '')
                            if notes:
                                expected_results.append(notes)

            # 处理备注
            notes = topic.get('notes', '')
            if isinstance(notes, dict):
                notes = notes.get('plain', {}).get('content', '')

            # 处理标签
            labels = topic.get('labels', [])
            priority = "中"
            creator = "未知"

            for label in labels:
                label_str = str(label).lower()
                if '高' in label_str or 'high' in label_str:
                    priority = "高"
                elif '低' in label_str or 'low' in label_str:
                    priority = "低"

            if is_test_case:
                # 测试用例节点
                node_id = generate_test_case_id()
                return {
                    "id": node_id,
                    "type": "test_case",
                    "title": title,
                    "full_path": current_path,
                    "description": str(notes),
                    "preconditions": preconditions if preconditions else ["无"],
                    "steps": steps if steps else ["请补充操作步骤"],
                    "expected_results": expected_results if expected_results else ["请补充预期结果"],
                    "priority": priority,
                    "creator": creator,
                    "status": "pending",
                    "execution_notes": "",
                    "last_executed": None,
                    "attachments": [],
                    "expanded": True,
                    "depth": depth
                }
            else:
                # 模块节点
                node_id = generate_id()
                children = []

                # 递归处理所有子节点
                for subtopic in subtopics:
                    child_node = traverse_and_build(subtopic, current_path, depth + 1)
                    if child_node:
                        # 如果子节点被解析为测试用例但缺少必要字段，确保它是有效的测试用例
                        if child_node.get("type") == "test_case":
                            # 确保必要的测试用例字段存在
                            if not child_node.get("preconditions"):
                                child_node["preconditions"] = ["无"]
                            if not child_node.get("steps"):
                                child_node["steps"] = ["1. 请补充操作步骤"]
                            if not child_node.get("expected_results"):
                                child_node["expected_results"] = ["请补充预期结果"]

                        children.append(child_node)

                # 如果没有子节点，创建空的children数组
                if not children:
                    children = []

                return {
                    "id": node_id,
                    "type": "module",
                    "name": title,
                    "full_path": current_path,
                    "description": str(notes),
                    "children": children,
                    "expanded": True,
                    "depth": depth
                }

        # 构建树形结构
        modules = []
        root_children = root_topic.get('topics', [])

        print(f"\n开始解析根节点的 {len(root_children)} 个子节点...")
        for child in root_children:
            node = traverse_and_build(child, project_name, 0)
            if node:
                modules.append(node)

        # 如果没有解析出任何内容，返回空结构
        if not modules:
            modules = [{
                "id": generate_id(),
                "type": "module",
                "name": "默认模块",
                "full_path": project_name + " > 默认模块",
                "description": "",
                "children": [],
                "expanded": True,
                "depth": 0
            }]

        # 统计测试用例数量
        def count_test_cases(nodes):
            count = 0
            for node in nodes:
                if node.get("type") == "test_case":
                    count += 1
                if "children" in node:
                    count += count_test_cases(node["children"])
            return count

        test_case_count = count_test_cases(modules)
        print(f"解析完成: {len(modules)}个模块, {test_case_count}个测试用例")

        return {
            "name": project_name,
            "description": "",
            "modules": modules,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "filename": filename
        }

    except Exception as e:
        print(f"解析XMind文件失败: {e}")
        import traceback
        traceback.print_exc()
        return {
            "name": os.path.splitext(filename)[0],
            "description": "",
            "modules": [],
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "filename": filename
        }


def find_test_case(project_data, test_case_id):
    """在项目数据中查找测试用例"""

    def search_in_nodes(nodes):
        for node in nodes:
            if node.get("id") == test_case_id:
                return node
            if "children" in node:
                result = search_in_nodes(node["children"])
                if result:
                    return result
        return None

    return search_in_nodes(project_data.get("modules", []))


def find_project_by_test_case(test_case_id):
    """通过测试用例ID查找所属项目"""
    projects = load_projects()
    print(f"查找测试用例: {test_case_id}")  # 添加日志

    for project in projects:
        project_id = project["id"]
        print(f"检查项目: {project_id}")  # 添加日志

        project_data = load_project(project_id)
        if project_data:
            # 使用辅助函数查找测试用例
            test_case = find_test_case(project_data, test_case_id)
            if test_case:
                print(f"在项目 {project_id} 中找到测试用例 {test_case_id}")  # 添加日志
                return project_id, project_data
            else:
                # 打印项目中的所有测试用例ID用于调试
                all_test_cases = []

                def collect_test_case_ids(nodes):
                    for node in nodes:
                        if node.get("type") == "test_case":
                            all_test_cases.append(node.get("id", "无ID"))
                        if "children" in node:
                            collect_test_case_ids(node["children"])

                collect_test_case_ids(project_data.get("modules", []))
                print(f"项目 {project_id} 中的测试用例IDs: {all_test_cases}")  # 调试信息

    print(f"在所有项目中都未找到测试用例: {test_case_id}")  # 添加日志
    return None, None


def update_test_case(project_data, test_case_id, updates):
    """更新测试用例"""

    def update_in_nodes(nodes):
        for node in nodes:
            if node.get("id") == test_case_id:
                node.update(updates)
                return True
            if "children" in node:
                if update_in_nodes(node["children"]):
                    return True
        return False

    updated = update_in_nodes(project_data.get("modules", []))
    if updated:
        project_data["updated_at"] = datetime.now().isoformat()
    return updated


# API路由
def health_check():
    return jsonify({
        "success": True,
        "message": "服务正常运行",
        "timestamp": datetime.now().isoformat()
    })


def upload_xmind():
    try:
        if 'file' not in request.files:
            return jsonify({"success": False, "message": "没有上传文件"}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({"success": False, "message": "文件名不能为空"}), 400

        if not file.filename.lower().endswith('.xmind'):
            return jsonify({"success": False, "message": "只支持.xmind格式文件"}), 400

        # 使用原始文件名
        original_filename = file.filename

        # ============ 新增：检查文件名是否重复 ============
        projects = load_projects()

        # 检查项目列表中是否已存在相同文件名的项目
        duplicate_exists = False
        for project in projects:
            project_filename = project.get('filename') or project.get('original_filename')
            if project_filename and project_filename == original_filename:
                duplicate_exists = True
                break

        # 也可以检查当前目录是否已存在相同文件名的临时文件（可选）
        # 但主要检查项目列表即可，因为已上传的项目都会在列表中

        if duplicate_exists:
            return jsonify({
                "success": False,
                "message": f"文件名称 '{original_filename}' 已存在，请修改文件名称后重新上传"
            }), 400
        # ============ 新增结束 ============

        # 为临时文件生成随机名称
        temp_file = DATA_DIR / f"temp_{generate_id()}.xmind"
        file.save(temp_file)

        # 解析XMind文件
        project_data = parse_xmind_content(str(temp_file), original_filename)

        # 使用新的项目ID格式
        project_id = generate_project_id()
        project_data["id"] = project_id
        project_data["original_filename"] = original_filename
        project_data["filename"] = original_filename

        if not save_project(project_id, project_data):
            return jsonify({"success": False, "message": "保存项目数据失败"}), 500

        # 更新项目列表
        projects = load_projects()
        projects.append({
            "id": project_id,
            "name": project_data["name"],
            "description": project_data.get("description", ""),
            "created_at": project_data["created_at"],
            "updated_at": project_data["updated_at"],
            "original_filename": original_filename,
            "filename": original_filename
        })

        if not save_projects(projects):
            return jsonify({"success": False, "message": "保存项目列表失败"}), 500

        # 计算测试用例数量
        def count_test_cases(nodes):
            count = 0
            for node in nodes:
                if node.get("type") == "test_case":
                    count += 1
                if "children" in node:
                    count += count_test_cases(node["children"])
            return count

        test_case_count = count_test_cases(project_data.get("modules", []))

        if temp_file.exists():
            temp_file.unlink()

        return jsonify({
            "success": True,
            "message": "XMind文件上传成功",
            "project_id": project_id,
            "project_name": project_data["name"],
            "test_cases_count": test_case_count,
            "filename": original_filename
        })

    except Exception as e:
        print(f"上传XMind文件失败: {e}")
        return jsonify({"success": False, "message": f"上传失败: {str(e)}"}), 500


def generate_test_case_id():
    """生成测试用例ID - 使用时间戳格式"""
    now = datetime.now()
    timestamp = now.strftime("%Y%m%d%H%M%S")
    milliseconds = f"{now.microsecond // 1000:03d}"
    random_num = f"{random.randint(1000, 9999)}"

    return f"TC_{timestamp}{milliseconds}_{random_num}"


def generate_attachment_id():
    """生成附件ID - 使用时间戳格式"""
    now = datetime.now()
    timestamp = now.strftime("%Y%m%d%H%M%S")
    milliseconds = f"{now.microsecond // 1000:03d}"
    random_num = f"{random.randint(1000, 9999)}"

    return f"ATT_{timestamp}{milliseconds}_{random_num}"

def get_projects():
    try:
        projects = load_projects()

        # 为每个项目添加统计信息
        for project in projects:
            project_data = load_project(project["id"])
            if project_data:
                # 统计测试用例状态
                def count_stats(nodes):
                    total = 0
                    passed = 0
                    failed = 0
                    for node in nodes:
                        if node.get("type") == "test_case":
                            total += 1
                            status = node.get("status", "pending")
                            if status == "pass":
                                passed += 1
                            elif status == "fail":
                                failed += 1
                        if "children" in node:
                            t, p, f = count_stats(node["children"])
                            total += t
                            passed += p
                            failed += f
                    return total, passed, failed

                total, passed, failed = count_stats(project_data.get("modules", []))
                project["stats"] = {
                    "total": total,
                    "passed": passed,
                    "failed": failed,
                    "pending": total - passed - failed
                }

        return jsonify({
            "success": True,
            "data": projects,
            "count": len(projects)
        })
    except Exception as e:
        print(f"获取项目列表失败: {e}")
        return jsonify({"success": False, "message": "获取项目列表失败"}), 500


def get_project(project_id):
    try:
        project_data = load_project(project_id)
        if not project_data:
            return jsonify({"success": False, "message": "项目不存在"}), 404

        return jsonify({
            "success": True,
            "data": project_data
        })
    except Exception as e:
        print(f"获取项目详情失败: {e}")
        return jsonify({"success": False, "message": "获取项目详情失败"}), 500


def get_project_stats(project_id):
    try:
        project_data = load_project(project_id)
        if not project_data:
            return jsonify({"success": False, "message": "项目不存在"}), 404

        def count_stats(nodes):
            total = 0
            passed = 0
            failed = 0
            for node in nodes:
                if node.get("type") == "test_case":
                    total += 1
                    status = node.get("status", "pending")
                    if status == "pass":
                        passed += 1
                    elif status == "fail":
                        failed += 1
                if "children" in node:
                    t, p, f = count_stats(node["children"])
                    total += t
                    passed += p
                    failed += f
            return total, passed, failed

        total, passed, failed = count_stats(project_data.get("modules", []))
        pending = total - passed - failed
        progress = int((passed + failed) / total * 100) if total > 0 else 0

        return jsonify({
            "success": True,
            "data": {
                "total": total,
                "passed": passed,
                "failed": failed,
                "pending": pending,
                "progress": progress
            }
        })
    except Exception as e:
        print(f"获取项目统计失败: {e}")
        return jsonify({"success": False, "message": "获取项目统计失败"}), 500


def get_test_case(test_case_id):
    try:
        project_id, project_data = find_project_by_test_case(test_case_id)

        if not project_data:
            return jsonify({"success": False, "message": "测试用例不存在"}), 404

        test_case = find_test_case(project_data, test_case_id)
        if not test_case:
            return jsonify({"success": False, "message": "测试用例不存在"}), 404

        # 确保测试用例有结构化字段
        if "preconditions" not in test_case:
            test_case["preconditions"] = []
        if "steps" not in test_case:
            test_case["steps"] = []
        if "expected_results" not in test_case:
            test_case["expected_results"] = []

        return jsonify({
            "success": True,
            "data": test_case,
            "project_id": project_id
        })

    except Exception as e:
        print(f"获取测试用例详情失败: {e}")
        return jsonify({"success": False, "message": "获取测试用例详情失败"}), 500


def update_test_case_status(test_case_id):
    try:
        print(f"收到更新测试用例状态请求: {test_case_id}")  # 添加日志
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "message": "请求数据为空"}), 400

        status = data.get('status')
        execution_notes = data.get('execution_notes', '')

        print(f"状态: {status}, 备注: {execution_notes}")  # 添加日志

        if status not in ['pending', 'pass', 'fail']:
            return jsonify({"success": False, "message": "状态值无效"}), 400

        project_id, project_data = find_project_by_test_case(test_case_id)

        if not project_data:
            print(f"未找到项目数据 for 测试用例: {test_case_id}")  # 添加日志
            return jsonify({"success": False, "message": "测试用例不存在"}), 404

        print(f"找到项目: {project_id}")  # 添加日志

        updated = update_test_case(project_data, test_case_id, {
            "status": status,
            "execution_notes": execution_notes,
            "last_executed": datetime.now().isoformat()
        })

        if not updated:
            print(f"更新测试用例失败: {test_case_id}")  # 添加日志
            return jsonify({"success": False, "message": "测试用例不存在"}), 404

        if not save_project(project_id, project_data):
            return jsonify({"success": False, "message": "保存项目数据失败"}), 500

        print(f"测试用例 {test_case_id} 状态更新为 {status}")  # 添加日志
        return jsonify({
            "success": True,
            "message": "测试用例状态更新成功"
        })

    except Exception as e:
        print(f"更新测试用例状态失败: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "message": "更新测试用例状态失败"}), 500


def update_test_case_notes(test_case_id):
    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "message": "请求数据为空"}), 400

        execution_notes = data.get('execution_notes', '')

        project_id, project_data = find_project_by_test_case(test_case_id)

        if not project_data:
            return jsonify({"success": False, "message": "测试用例不存在"}), 404

        updated = update_test_case(project_data, test_case_id, {
            "execution_notes": execution_notes
        })

        if not updated:
            return jsonify({"success": False, "message": "测试用例不存在"}), 404

        if not save_project(project_id, project_data):
            return jsonify({"success": False, "message": "保存项目数据失败"}), 500

        return jsonify({
            "success": True,
            "message": "测试用例备注更新成功"
        })

    except Exception as e:
        print(f"更新测试用例备注失败: {e}")
        return jsonify({"success": False, "message": "更新测试用例备注失败"}), 500


# 以下路由保持不变，但需要添加错误处理
def upload_attachment():
    try:
        if 'file' not in request.files:
            return jsonify({"success": False, "message": "没有上传文件"}), 400

        file = request.files['file']
        test_case_id = request.form.get('test_case_id')

        if not test_case_id:
            return jsonify({"success": False, "message": "缺少测试用例ID"}), 400

        if file.filename == '':
            return jsonify({"success": False, "message": "文件名不能为空"}), 400

        project_id, project_data = find_project_by_test_case(test_case_id)

        if not project_data:
            return jsonify({"success": False, "message": "测试用例不存在"}), 404

        # 创建附件目录
        attachment_dir = ATTACHMENTS_DIR / test_case_id
        attachment_dir.mkdir(exist_ok=True)

        original_filename = file.filename

        # 为文件生成唯一名称，但保留扩展名
        file_ext = os.path.splitext(original_filename)[1]
        unique_filename = f"{generate_id()}{file_ext}"  # 使用新的ID格式
        file_path = attachment_dir / unique_filename

        file.save(file_path)

        # 获取文件信息
        file_size = os.path.getsize(file_path)
        file_type = mimetypes.guess_type(original_filename)[0] or 'application/octet-stream'

        attachment_id = generate_attachment_id()  # 使用新的附件ID格式
        attachment = {
            "id": attachment_id,
            "original_filename": original_filename,
            "filename": unique_filename,
            "file_path": str(file_path.relative_to(DATA_DIR)),
            "file_type": file_type,
            "file_size": file_size,
            "uploaded_at": datetime.now().isoformat()
        }

        # 添加到测试用例
        test_case = find_test_case(project_data, test_case_id)
        if test_case:
            if "attachments" not in test_case:
                test_case["attachments"] = []
            test_case["attachments"].append(attachment)
            project_data["updated_at"] = datetime.now().isoformat()

            if not save_project(project_id, project_data):
                return jsonify({"success": False, "message": "保存项目数据失败"}), 500

            return jsonify({
                "success": True,
                "message": "附件上传成功",
                "attachment_id": attachment_id
            })
        else:
            return jsonify({"success": False, "message": "测试用例不存在"}), 404

    except Exception as e:
        print(f"上传附件失败: {e}")
        return jsonify({"success": False, "message": f"上传附件失败: {str(e)}"}), 500


def get_attachment(attachment_id):
    try:
        projects = load_projects()

        for project in projects:
            project_data = load_project(project["id"])
            if project_data:
                # 查找附件
                def find_attachment_in_nodes(nodes):
                    for node in nodes:
                        if node.get("type") == "test_case" and "attachments" in node:
                            for attachment in node["attachments"]:
                                if attachment.get("id") == attachment_id:
                                    return attachment
                        if "children" in node:
                            result = find_attachment_in_nodes(node["children"])
                            if result:
                                return result
                    return None

                attachment = find_attachment_in_nodes(project_data.get("modules", []))
                if attachment:
                    file_path = DATA_DIR / attachment["file_path"]
                    if file_path.exists():
                        return send_file(
                            file_path,
                            as_attachment=True,
                            download_name=attachment["original_filename"]
                        )

        return jsonify({"success": False, "message": "附件不存在"}), 404

    except Exception as e:
        print(f"获取附件失败: {e}")
        return jsonify({"success": False, "message": "获取附件失败"}), 500


def delete_attachment(attachment_id):
    try:
        projects = load_projects()
        deleted = False

        for project in projects:
            project_data = load_project(project["id"])
            if project_data:
                def delete_in_nodes(nodes):
                    for node in nodes:
                        if node.get("type") == "test_case" and "attachments" in node:
                            for i, attachment in enumerate(node["attachments"]):
                                if attachment.get("id") == attachment_id:
                                    # 删除文件
                                    file_path = DATA_DIR / attachment["file_path"]
                                    if file_path.exists():
                                        if file_path.exists():
                                            file_path.unlink()
                                    # 从列表中移除
                                    node["attachments"].pop(i)
                                    project_data["updated_at"] = datetime.now().isoformat()
                                    return True
                        if "children" in node:
                            if delete_in_nodes(node["children"]):
                                return True
                    return False

                if delete_in_nodes(project_data.get("modules", [])):
                    if save_project(project["id"], project_data):
                        deleted = True
                        break

        if not deleted:
            return jsonify({"success": False, "message": "附件不存在"}), 404

        return jsonify({
            "success": True,
            "message": "附件删除成功"
        })

    except Exception as e:
        print(f"删除附件失败: {e}")
        return jsonify({"success": False, "message": "删除附件失败"}), 500


def export_project(project_id):
    try:
        project_data = load_project(project_id)
        if not project_data:
            return jsonify({"success": False, "message": "项目不存在"}), 404

        # 统计测试用例
        def count_stats(nodes):
            total = 0
            passed = 0
            failed = 0
            for node in nodes:
                if node.get("type") == "test_case":
                    total += 1
                    status = node.get("status", "pending")
                    if status == "pass":
                        passed += 1
                    elif status == "fail":
                        failed += 1
                if "children" in node:
                    t, p, f = count_stats(node["children"])
                    total += t
                    passed += p
                    failed += f
            return total, passed, failed

        total, passed, failed = count_stats(project_data.get("modules", []))
        pending = total - passed - failed

        report = {
            "project": {
                "id": project_data.get("id"),
                "name": project_data.get("name"),
                "description": project_data.get("description", ""),
                "created_at": project_data.get("created_at"),
                "updated_at": project_data.get("updated_at"),
                "filename": project_data.get("filename", "")
            },
            "export_time": datetime.now().isoformat(),
            "summary": {
                "total": total,
                "passed": passed,
                "failed": failed,
                "pending": pending,
                "progress": int((passed + failed) / total * 100) if total > 0 else 0
            },
            "modules": project_data.get("modules", [])
        }

        return jsonify({
            "success": True,
            "data": report
        })

    except Exception as e:
        print(f"导出项目报告失败: {e}")
        return jsonify({"success": False, "message": "导出项目报告失败"}), 500


def delete_project(project_id):
    try:
        projects = load_projects()

        project_index = -1
        for i, project in enumerate(projects):
            if project["id"] == project_id:
                project_index = i
                break

        if project_index == -1:
            return jsonify({"success": False, "message": "项目不存在"}), 404

        # 删除项目文件
        project_file = PROJECTS_DIR / f"{project_id}.json"
        if project_file.exists():
            try:
                project_file.unlink()
            except FileNotFoundError:
                pass  # 文件不存在也没关系

        # 从列表中移除
        projects.pop(project_index)

        if not save_projects(projects):
            return jsonify({"success": False, "message": "保存项目列表失败"}), 500

        return jsonify({
            "success": True,
            "message": "项目删除成功"
        })

    except Exception as e:
        print(f"删除项目失败: {e}")
        return jsonify({"success": False, "message": "删除项目失败"}), 500



def check_execution_completion():
    """
    检查项目所有案例执行完成情况
    根据项目名称查询，如果所有案例都已执行（无论成功或失败）则返回True，否则返回False
    """
    try:
        # 获取项目名称参数
        name = request.args.get('name')

        if not name:
            return jsonify({"success": False, "message": "项目名称不能为空"}), 400

        # 加载所有项目
        projects = load_projects()

        # 查找匹配的项目
        matched_projects = [p for p in projects if p.get('name') == name]

        if not matched_projects:
            return jsonify({"success": False, "message": f"未找到测试案例: {name}"}), 404

        # 如果多个项目同名，取第一个
        project = matched_projects[0]
        project_id = project["id"]

        # 加载项目数据
        project_data = load_project(project_id)

        if not project_data:
            return jsonify({"success": False, "message": f"无法加载项目数据: {name}"}), 500

        # 递归检查所有测试用例执行状态
        def check_nodes_execution(nodes):
            for node in nodes:
                if node.get("type") == "test_case":
                    # 获取测试用例状态
                    status = node.get("status", "pending")
                    # 如果状态是pending（未执行），返回False
                    if status == "pending":
                        return False

                # 如果有子节点，递归检查
                if "children" in node and node["children"]:
                    result = check_nodes_execution(node["children"])
                    if not result:
                        return False

            return True

        # 开始检查
        all_executed = check_nodes_execution(project_data.get("modules", []))

        # 同时统计具体数据
        def count_stats(nodes):
            total = 0
            passed = 0
            failed = 0
            pending = 0

            for node in nodes:
                if node.get("type") == "test_case":
                    total += 1
                    status = node.get("status", "pending")
                    if status == "pass":
                        passed += 1
                    elif status == "fail":
                        failed += 1
                    elif status == "pending":
                        pending += 1

                if "children" in node:
                    t, p, f, pen = count_stats(node["children"])
                    total += t
                    passed += p
                    failed += f
                    pending += pen

            return total, passed, failed, pending

        total, passed, failed, pending = count_stats(project_data.get("modules", []))

        return jsonify({
            "success": True,
            "data": {
                "project_id": project_id,
                "project_name": name,
                "all_executed": all_executed,  # 所有案例是否都已执行
                "execution_summary": {
                    "total": total,
                    "passed": passed,
                    "failed": failed,
                    "pending": pending,
                    "executed_rate": round(((total - pending) / total * 100), 2) if total > 0 else 0
                }
            }
        })

    except Exception as e:
        print(f"检查项目执行完成情况失败: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "message": f"检查执行完成情况失败: {str(e)}"}), 500