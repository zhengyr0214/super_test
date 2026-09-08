import json
import os
import uuid
from datetime import datetime
from pathlib import Path
import re
from urllib.parse import quote

from flask import request, jsonify, send_file
import logging
from config.logging_config import setup_logging
from config.runtime_paths import (
    VERSIONS_FILE,
    REQUIREMENTS_FILE,
    NAOTU_DIR,
    PLAN_FILE,
    RENYUAN_FILE,
    BUGS_FILE,
    TEST_REPORTS_DIR,
    TEST_TOOL_DATA_DIR,
)

try:
    from docx import Document
except Exception:
    Document = None

# 在程序最开始配置日志
setup_logging(
    log_level=logging.DEBUG,
    log_dir="logs",
    console_output=True,
    file_output=True
)

logger = logging.getLogger(__name__)

versions = os.fspath(VERSIONS_FILE)
requirementsfile = os.fspath(REQUIREMENTS_FILE)
anli = os.fspath(NAOTU_DIR)
plan_txt = os.fspath(PLAN_FILE)
userfile = os.fspath(RENYUAN_FILE)
bugs_file = os.fspath(BUGS_FILE)
reports_dir = os.fspath(TEST_REPORTS_DIR)

os.makedirs(reports_dir, exist_ok=True)


def post_testjihua_banben():
    try:
        with open(versions, 'r', encoding='utf-8') as file:
            # 加载JSON数据
            order_data = json.load(file)

        # 处理数据：将title改为name，并构建list结构
        processed_list = []
        for item in order_data:
            if "title" in item:
                # 创建新对象，将title改为name
                new_item = {
                    "name": item["title"],
                    "id": item.get("id", "")
                }
                processed_list.append(new_item)

        # 构建最终响应 - 注意字段名改为 list
        response_data = {
            "success": True,
            "list": processed_list  # 这里改为 list
        }

        # 打印调用日志
        print("versions，响应报文：", response_data)

        return jsonify(response_data)

    except Exception as e:
        print(f"处理版本数据时出错: {str(e)}")
        return jsonify({"success": False, "message": f"处理失败: {str(e)}"})


def post_testjihua_xuqiu():
    try:
        with open(requirementsfile, 'r', encoding='utf-8') as file:
            # 加载JSON数据
            order_data = json.load(file)

        # 处理数据：将title改为name，并构建list结构
        processed_list = []
        for item in order_data:
            if "title" in item:
                # 创建新对象，将title改为name
                new_item = {
                    "name": item["title"],
                    "id": item.get("id", "")
                }
                processed_list.append(new_item)

        # 构建最终响应
        response_data = {
            "success": True,
            "list": processed_list  # 使用 list 字段
        }

        # 打印调用日志
        print("xuqiu_data，响应报文：", response_data)

        return jsonify(response_data)

    except Exception as e:
        print(f"处理需求数据时出错: {str(e)}")
        return jsonify({"success": False, "message": f"处理失败: {str(e)}"})


def get_files_in_directory(directory):
    # 创建一个列表来存储所有文件的路径
    file_list = []

    # 遍历指定目录及其所有子目录
    for root, dirs, files in os.walk(directory):
        for file in files:
            # 获取文件的完整路径
            file_path = os.path.join(root, file)
            file_list.append(file_path)

    return file_list


def generate_response(directory):
    # 获取所有文件
    files = get_files_in_directory(directory)

    # 构建响应报文
    response = {
        "success": True,
        "list": [],
        "message": "操作成功"
    }

    # 用于跟踪已处理的文件名（去除后缀后）
    processed_names = set()

    # 为每个文件生成唯一的 id 并赋值 name
    for file in files:
        # 获取文件名（带后缀）
        file_name = os.path.basename(file)

        # 去除文件后缀（如 .xmind、.xlsx 等）
        # 使用 os.path.splitext 分离文件名和扩展名
        base_name, extension = os.path.splitext(file_name)

        # 检查去除后缀后的文件名是否已经处理过
        if base_name in processed_names:
            # 如果已经处理过，跳过此文件
            continue

        # 如果没有处理过，添加到已处理集合中
        processed_names.add(base_name)

        # 生成唯一的 id
        file_id = str(uuid.uuid4())

        # 添加到响应报文的 list 中，使用去除后缀的文件名
        response["list"].append({
            "id": file_id,
            "name": base_name
        })

    return response


def post_testjihua_anli():
    logger.info("测试计划案例统计-开始处理")
    try:
        # 生成响应报文
        get_anli = generate_response(anli)
        # 打印响应报文
        response = json.dumps(get_anli, ensure_ascii=False, indent=4)
        logger.info("测试计划案例统计-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("测试计划案例统计-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def post_testjihua_renyuan():
    logger.info("测试计划人员统计-开始处理")
    try:
        with open(userfile, 'r', encoding='utf-8') as file:
            file_content = file.read().strip()  # 先读取为字符串

        order_data = json.loads(file_content)
        # 确保 order_data 是列表
        if isinstance(order_data, str):
            # 如果还是字符串，尝试再次解析
            order_data = json.loads(order_data)

        # 如果 order_data 是字典且包含数据字段
        if isinstance(order_data, dict):
            # 尝试从常见字段中提取数据
            if "data" in order_data:
                order_data = order_data["data"]
            elif "list" in order_data:
                order_data = order_data["list"]
            elif "mock_data" in order_data:
                order_data = order_data["mock_data"]

        # 确保 order_data 是列表
        if not isinstance(order_data, list):
            return jsonify({"success": False, "message": "数据格式不正确"})

        processed_list = []
        for item in order_data:
            if isinstance(item, dict):
                # 人员数据可能使用不同的字段名
                name_field = item.get("username") or item.get("name") or item.get("title") or "未知"
                new_item = {
                    "name": name_field,
                    "id": item.get("id", "")
                }
                processed_list.append(new_item)

        response = jsonify({
            "success": True,
            "list": processed_list
        })
        logger.info("测试计划人员统计-处理完成！响应内容如下：%s", response)
        return response
    except Exception as e:
        logger.error("测试计划人员统计-捕获异常！异常原因为：%s", e)
        return "程序出错了！"


def get_planlist():
    logger.info("获取测试计划列表-开始处理")
    try:
        with open(plan_txt, 'r', encoding='utf-8') as file:
            order_data = json.load(file)

            # 如果order_data是一个字典且有list字段，则使用该list
            if isinstance(order_data, dict) and 'list' in order_data:
                order_data = order_data['list']

            # 确保order_data是列表
            if not isinstance(order_data, list):
                order_data = []

            plan_list_data = {"success": True, "data": {"list": order_data}}
            response = json.dumps(plan_list_data)
            logger.info("获取测试计划列表-处理完成！响应内容如下：%s", response)
            return response
    except Exception as e:
        logger.error("获取测试计划列表-捕获异常！异常原因为：%s", e)
        return jsonify({"success": False, "message": str(e)})


def add_plan():
    logger.info("新增测试计划-开始处理")
    try:
        get_reques = request.get_json()
        if not isinstance(get_reques, dict):
            logger.error("请求数据格式错误，不是字典：%s", get_reques)
            return jsonify({"success": False, "message": "请求数据格式错误"})

        # 确保有ID
        if not get_reques.get('id'):
            get_reques['id'] = str(uuid.uuid4())

        # 读取现有计划
        try:
            with open(plan_txt, 'r', encoding='utf-8') as file:
                order_data = json.load(file)
                # 如果order_data是字典且有list字段，则使用该list
                if isinstance(order_data, dict) and 'list' in order_data:
                    order_data = order_data['list']
                # 确保order_data是列表
                if not isinstance(order_data, list):
                    order_data = []
        except (FileNotFoundError, json.JSONDecodeError):
            order_data = []

        # 添加新计划
        order_data.append(get_reques)

        # 写回文件，直接存储列表
        with open(plan_txt, 'w', encoding='utf-8') as file:
            json.dump(order_data, file, ensure_ascii=False, indent=4)

        response = {"success": True, "data": "ok"}
        logger.info("新增测试计划-处理完成！响应内容如下：%s", response)
        return jsonify(response)
    except Exception as e:
        logger.error("新增测试计划-捕获异常！异常原因为：%s", e)
        return jsonify({"success": False, "message": str(e)})


def update_plan():
    logger.info("更新测试计划-开始处理")
    try:
        get_reques = request.get_json()
        if not isinstance(get_reques, dict):
            logger.error("请求数据格式错误，不是字典：%s", get_reques)
            return jsonify({"success": False, "message": "请求数据格式错误"})

        if not get_reques.get('id'):
            return jsonify({"success": False, "message": "计划ID不能为空"})

        # 读取现有计划
        with open(plan_txt, 'r', encoding='utf-8') as file:
            order_data = json.load(file)
            # 如果order_data是字典且有list字段，则使用该list
            if isinstance(order_data, dict) and 'list' in order_data:
                order_data = order_data['list']
            # 确保order_data是列表
            if not isinstance(order_data, list):
                order_data = []

        # 查找并更新计划
        updated = False
        for i, plan in enumerate(order_data):
            if plan.get('id') == get_reques['id']:
                order_data[i] = get_reques
                updated = True
                break

        if not updated:
            return jsonify({"success": False, "message": "未找到对应的测试计划"})

        # 写回文件，直接存储列表
        with open(plan_txt, 'w', encoding='utf-8') as file:
            json.dump(order_data, file, ensure_ascii=False, indent=4)

        response = {"success": True, "data": "ok"}
        logger.info("更新测试计划-处理完成！响应内容如下：%s", response)
        return jsonify(response)
    except Exception as e:
        logger.error("更新测试计划-捕获异常！异常原因为：%s", e)
        return jsonify({"success": False, "message": str(e)})


def delete_plan():
    logger.info("删除测试计划-开始处理")
    try:
        get_reques = request.get_json(silent=True)
        if not isinstance(get_reques, dict):
            get_reques = request.form.to_dict() if request.form else {}
        if not isinstance(get_reques, dict):
            logger.error("请求数据格式错误，不是字典：%s", get_reques)
            return jsonify({"success": False, "message": "请求数据格式错误"})

        plan_id = get_reques.get('id')
        if not plan_id:
            return jsonify({"success": False, "message": "计划ID不能为空"})

        delete_options = _parse_plan_delete_options(get_reques)

        # 读取现有计划
        with open(plan_txt, 'r', encoding='utf-8') as file:
            order_data = json.load(file)
            # 如果order_data是字典且有list字段，则使用该list
            if isinstance(order_data, dict) and 'list' in order_data:
                order_data = order_data['list']
            # 确保order_data是列表
            if not isinstance(order_data, list):
                order_data = []

        target_plan = None
        for plan in order_data:
            if str(plan.get('id')) == str(plan_id):
                target_plan = plan
                break

        if target_plan is None:
            return jsonify({"success": False, "message": "未找到对应的测试计划"})

        # 过滤掉要删除的计划
        order_data = [plan for plan in order_data if str(plan.get('id')) != str(plan_id)]

        # 写回文件，直接存储列表
        with open(plan_txt, 'w', encoding='utf-8') as file:
            json.dump(order_data, file, ensure_ascii=False, indent=4)

        deleted_detail = {
            'version': False,
            'requirement': False,
            'case': False,
        }

        if delete_options['deleteVersion']:
            deleted_detail['version'] = _delete_linked_version(target_plan)
        if delete_options['deleteRequirement']:
            deleted_detail['requirement'] = _delete_linked_requirement(target_plan)
        if delete_options['deleteCase']:
            deleted_detail['case'] = _delete_linked_case(target_plan)

        response = {
            "success": True,
            "data": {
                "status": "ok",
                "deleted": deleted_detail,
                "deleteOptions": delete_options,
            }
        }
        logger.info("删除测试计划-处理完成！响应内容如下：%s", response)
        return jsonify(response)
    except Exception as e:
        logger.error("删除测试计划-捕获异常！异常原因为：%s", e)
        return jsonify({"success": False, "message": str(e)})


def _to_bool(value, default=True):
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in ('1', 'true', 'yes', 'on', 'y'):
        return True
    if text in ('0', 'false', 'no', 'off', 'n'):
        return False
    return default


def _parse_plan_delete_options(payload):
    payload = payload if isinstance(payload, dict) else {}
    return {
        'deleteVersion': _to_bool(payload.get('deleteVersion'), True),
        'deleteRequirement': _to_bool(payload.get('deleteRequirement'), True),
        'deleteCase': _to_bool(payload.get('deleteCase'), True),
    }


def _delete_linked_version(plan):
    if not isinstance(plan, dict):
        return False

    version_title = str(plan.get('version') or '').strip()
    if not version_title:
        return False

    version_list = _read_json_list(versions)
    if not isinstance(version_list, list) or not version_list:
        return False

    target_index = -1
    for index, item in enumerate(version_list):
        if str((item or {}).get('title') or '').strip() == version_title:
            target_index = index
            break

    if target_index < 0:
        return False

    version_list.pop(target_index)
    _write_json_list(versions, version_list)
    return True


def _delete_linked_requirement(plan):
    if not isinstance(plan, dict):
        return False

    demand_title = str(plan.get('demand') or '').strip()
    demand_id = plan.get('demandId')
    if not demand_title and demand_id in (None, ''):
        return False

    requirement_list = _read_json_list(requirementsfile)
    if not isinstance(requirement_list, list) or not requirement_list:
        return False

    target_index = -1
    for index, item in enumerate(requirement_list):
        match_by_id = False
        if demand_id not in (None, ''):
            try:
                match_by_id = int((item or {}).get('id')) == int(demand_id)
            except Exception:
                match_by_id = False
        match_by_title = demand_title and str((item or {}).get('title') or '').strip() == demand_title
        if match_by_id or match_by_title:
            target_index = index
            break

    if target_index < 0:
        return False

    requirement_list.pop(target_index)
    _write_json_list(requirementsfile, requirement_list)
    return True


def _extract_case_names(plan):
    if not isinstance(plan, dict):
        return []

    raw_case = str(plan.get('case') or '').strip()
    if not raw_case:
        return []

    parts = re.split(r'[\n\r,，、;；]+', raw_case)
    names = []
    seen = set()
    for part in parts:
        name = str(part or '').strip()
        if not name or name in seen:
            continue
        seen.add(name)
        names.append(name)

    if not names and raw_case:
        return [raw_case]
    return names


def _delete_linked_case(plan):
    case_names = _extract_case_names(plan)
    if not case_names:
        return False

    case_name_set = set(case_names)
    case_norm_set = set(_normalize_project_key(name) for name in case_names if str(name).strip())

    deleted_any = False
    base_dir = Path(NAOTU_DIR)
    if base_dir.exists():
        for file_path in base_dir.rglob('*'):
            if not file_path.is_file():
                continue
            if file_path.suffix.lower() not in ('.xmind', '.xlsx', '.json'):
                continue

            stem_text = str(file_path.stem or '').strip()
            stem_norm = _normalize_project_key(stem_text)
            if stem_text not in case_name_set and stem_norm not in case_norm_set:
                continue

            try:
                file_path.unlink()
                deleted_any = True
            except Exception:
                pass

    data_dir = _resolve_xmind_data_dir()
    if data_dir:
        try:
            from services import xmind as xmind_service
            projects = xmind_service.load_projects()
            if not isinstance(projects, list):
                projects = []

            kept_projects = []
            removed_ids = []

            for project in projects:
                should_remove = False
                for field in ('name', 'filename', 'original_filename', 'repo_case_path'):
                    field_value = str((project or {}).get(field) or '').strip()
                    if not field_value:
                        continue
                    if field_value in case_name_set:
                        should_remove = True
                        break
                    if _normalize_project_key(field_value) in case_norm_set:
                        should_remove = True
                        break

                if should_remove:
                    project_id = str((project or {}).get('id') or '').strip()
                    if project_id:
                        removed_ids.append(project_id)
                else:
                    kept_projects.append(project)

            if removed_ids:
                if xmind_service.save_projects(kept_projects):
                    projects_dir = data_dir / 'projects'
                    for project_id in removed_ids:
                        project_file = projects_dir / '{}.json'.format(project_id)
                        if project_file.exists():
                            try:
                                project_file.unlink()
                            except Exception:
                                pass
                    deleted_any = True
        except Exception:
            pass

    return deleted_any


def _read_json_list(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
            if isinstance(data, dict) and 'list' in data:
                data = data['list']
            return data if isinstance(data, list) else []
    except Exception:
        return []


def _write_json_list(file_path, data_list):
    with open(file_path, 'w', encoding='utf-8') as file:
        json.dump(data_list, file, ensure_ascii=False, indent=4)


def _find_plan_by_id(plan_id):
    plans = _read_json_list(plan_txt)
    for index, item in enumerate(plans):
        if str(item.get('id')) == str(plan_id):
            return plans, index, item
    return plans, -1, None


def _find_requirement_by_plan(plan):
    requirements = _read_json_list(requirementsfile)
    demand_id = plan.get('demandId')
    demand_title = str(plan.get('demand') or '').strip()

    requirement = None
    if demand_id not in (None, ''):
        try:
            demand_id = int(demand_id)
            requirement = next((r for r in requirements if int(r.get('id', -1)) == demand_id), None)
        except Exception:
            requirement = None

    if requirement is None and demand_title:
        requirement = next((r for r in requirements if str(r.get('title') or '').strip() == demand_title), None)

    return requirements, requirement


def _collect_related_bugs(requirement):
    bugs = _read_json_list(bugs_file)
    if not requirement:
        return {
            'all': [],
            'unclosed': [],
            'closed': []
        }

    requirement_id = requirement.get('id')
    requirement_title = str(requirement.get('title') or '').strip()

    related = []
    for bug in bugs:
        bug_req_id = bug.get('requirementId')
        bug_req_title = str(bug.get('requirementTitle') or '').strip()
        match_by_id = False
        if requirement_id is not None and bug_req_id not in (None, ''):
            try:
                match_by_id = int(bug_req_id) == int(requirement_id)
            except Exception:
                match_by_id = False
        match_by_title = requirement_title and bug_req_title == requirement_title
        if match_by_id or match_by_title:
            related.append(bug)

    closed = [b for b in related if str(b.get('status') or '').strip() == '关闭']
    unclosed = [b for b in related if str(b.get('status') or '').strip() != '关闭']

    return {
        'all': related,
        'unclosed': unclosed,
        'closed': closed
    }


def _resolve_xmind_data_dir():
    candidate = TEST_TOOL_DATA_DIR
    if candidate.exists() and (candidate / 'projects.json').exists():
        return candidate
    return None


def _split_execution_text(value):
    raw = str(value or '').replace('\r\n', '\n')
    parts = re.split(r'[\n;；]+', raw)
    cleaned = []
    for part in parts:
        line = re.sub(r'^\s*\d+[\.、\)]\s*', '', str(part or '').strip())
        if line:
            cleaned.append(line)
    return cleaned or ['无']


def _normalize_header_key(value):
    text = str(value or '').strip().lower()
    text = re.sub(r'\s+', '', text)
    return text


def _extract_cases_from_xlsx(repo_file_path):
    try:
        from openpyxl import load_workbook
    except Exception:
        return []

    try:
        workbook = load_workbook(repo_file_path, read_only=True, data_only=True)
        worksheet = workbook.active
        rows = list(worksheet.iter_rows(values_only=True))
    except Exception:
        return []

    if not rows:
        return []

    header_row = None
    header_index = -1
    for index, row in enumerate(rows):
        values = [str(cell or '').strip() for cell in (row or [])]
        if any(values):
            header_row = values
            header_index = index
            break

    if header_row is None:
        return []

    header_map = {}
    for idx, header in enumerate(header_row):
        key = _normalize_header_key(header)
        if key and key not in header_map:
            header_map[key] = idx

    def find_value(row_values, candidates):
        for candidate in candidates:
            idx = header_map.get(_normalize_header_key(candidate))
            if idx is None:
                continue
            if idx >= len(row_values):
                continue
            return str(row_values[idx] or '').strip()
        return ''

    parsed_cases = []
    for row in rows[header_index + 1:]:
        row_values = list(row or [])
        title = find_value(row_values, ['用例标题', '案例标题', '用例名称', '测试用例', '标题'])
        steps = find_value(row_values, ['测试步骤', '操作步骤', '步骤'])
        expected = find_value(row_values, ['预期结果', '预期'])
        precondition = find_value(row_values, ['前置条件', '前提条件'])
        priority = find_value(row_values, ['优先级'])

        if not any([title, steps, expected, precondition]):
            continue

        parsed_cases.append({
            'title': title or '未命名用例',
            'steps': steps,
            'expected': expected,
            'precondition': precondition,
            'priority': priority or '中',
        })

    return parsed_cases


def _extract_cases_from_json(repo_file_path):
    try:
        raw = json.loads(Path(repo_file_path).read_text(encoding='utf-8') or '{}')
    except Exception:
        return []

    candidates = []
    if isinstance(raw, dict):
        cases = raw.get('cases')
        if isinstance(cases, list):
            candidates = cases
    elif isinstance(raw, list):
        candidates = raw

    parsed_cases = []
    for item in candidates:
        if not isinstance(item, dict):
            continue
        parsed_cases.append({
            'title': str(item.get('title') or item.get('name') or '').strip() or '未命名用例',
            'steps': str(item.get('steps') or item.get('step') or '').strip(),
            'expected': str(item.get('expected') or item.get('expected_result') or '').strip(),
            'precondition': str(item.get('precondition') or item.get('preconditions') or '').strip(),
            'priority': str(item.get('priority') or '中').strip() or '中',
        })

    return parsed_cases


def _build_execution_project_from_cases(project_name, cases, source_tag, repo_case_path):
    now_iso = datetime.now().isoformat()
    name = str(project_name or '').strip() or '测试案例'

    module_node = {
        'id': 'MOD_SYNC_{}'.format(uuid.uuid4().hex[:12]),
        'type': 'module',
        'name': '测试场景',
        'full_path': '{} > 测试场景'.format(name),
        'description': '',
        'children': [],
        'expanded': True,
        'depth': 1,
    }

    for idx, case_item in enumerate(cases or [], 1):
        if not isinstance(case_item, dict):
            continue
        title = str(case_item.get('title') or '').strip() or '测试案例{}'.format(idx)
        precondition = _split_execution_text(case_item.get('precondition'))
        steps = _split_execution_text(case_item.get('steps'))
        expected_results = _split_execution_text(case_item.get('expected'))

        module_node['children'].append({
            'id': 'TC_SYNC_{}'.format(uuid.uuid4().hex[:16]),
            'type': 'test_case',
            'title': title,
            'full_path': '{} > 测试场景 > {}'.format(name, title),
            'description': '',
            'preconditions': precondition,
            'steps': steps,
            'expected_results': expected_results,
            'priority': str(case_item.get('priority') or '中').strip() or '中',
            'creator': '系统同步',
            'status': 'pending',
            'execution_notes': '',
            'last_executed': None,
            'attachments': [],
            'expanded': True,
            'depth': 2,
        })

    return {
        'name': name,
        'description': '从案例仓库自动同步',
        'modules': [module_node],
        'created_at': now_iso,
        'updated_at': now_iso,
        'filename': '{}.xmind'.format(name),
        'original_filename': '{}.xmind'.format(name),
        'source': source_tag,
        'repo_case_path': repo_case_path,
    }


def _find_repo_case_candidate(project_name):
    base_dir = Path(NAOTU_DIR)
    if not base_dir.exists():
        return None

    target_norm = _normalize_project_key(project_name)
    if not target_norm:
        return None

    priority_map = {'.xmind': 0, '.xlsx': 1, '.json': 2}
    candidates = []

    for path in base_dir.rglob('*'):
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        if suffix not in priority_map:
            continue
        if 'temp' in [part.lower() for part in path.parts]:
            continue

        filename_norm = _normalize_project_key(path.name)
        stem_norm = _normalize_project_key(path.stem)
        if target_norm not in (filename_norm, stem_norm):
            continue

        try:
            modified_ts = path.stat().st_mtime
        except Exception:
            modified_ts = 0

        candidates.append((priority_map[suffix], -modified_ts, path))

    if not candidates:
        return None

    candidates.sort(key=lambda item: (item[0], item[1]))
    return candidates[0][2]


def _sync_execution_project_from_repo_case(project_name, data_dir):
    try:
        from services import xmind as xmind_service
    except Exception:
        return ''

    repo_file = _find_repo_case_candidate(project_name)
    if not repo_file:
        return ''

    try:
        repo_case_path = str(repo_file.relative_to(Path(NAOTU_DIR))).replace('\\', '/')
    except Exception:
        repo_case_path = repo_file.name

    suffix = repo_file.suffix.lower()

    if suffix == '.xmind':
        try:
            project_data = xmind_service.parse_xmind_content(str(repo_file), repo_file.name)
            project_data['name'] = str(project_name or project_data.get('name') or '').strip() or repo_file.stem
            project_data['filename'] = '{}.xmind'.format(project_data['name'])
            project_data['original_filename'] = '{}.xmind'.format(project_data['name'])
            project_data['source'] = 'repo_sync'
            project_data['repo_case_path'] = repo_case_path
        except Exception:
            return ''
    elif suffix == '.xlsx':
        cases = _extract_cases_from_xlsx(repo_file)
        if not cases:
            return ''
        project_data = _build_execution_project_from_cases(project_name, cases, 'repo_sync', repo_case_path)
    elif suffix == '.json':
        cases = _extract_cases_from_json(repo_file)
        if not cases:
            return ''
        project_data = _build_execution_project_from_cases(project_name, cases, 'repo_sync', repo_case_path)
    else:
        return ''

    try:
        projects = xmind_service.load_projects()
        if not isinstance(projects, list):
            projects = []

        existing = None
        for project in projects:
            if not isinstance(project, dict):
                continue
            if str(project.get('repo_case_path') or '').strip() == repo_case_path:
                existing = project
                break

        if existing is None:
            for project in projects:
                if not isinstance(project, dict):
                    continue
                source_tag = str(project.get('source') or '').strip()
                project_name_text = str(project.get('name') or '').strip()
                if source_tag in ('agent', 'online_cases', 'repo_sync') and project_name_text == str(project_name or '').strip():
                    existing = project
                    break

        now_iso = datetime.now().isoformat()
        if existing is not None:
            project_id = str(existing.get('id') or '').strip() or xmind_service.generate_project_id()
            project_data['id'] = project_id
            project_data['updated_at'] = now_iso
            if not project_data.get('created_at'):
                project_data['created_at'] = str(existing.get('created_at') or now_iso)

            if not xmind_service.save_project(project_id, project_data):
                return ''

            existing['id'] = project_id
            existing['name'] = project_data.get('name') or str(project_name or '')
            existing['description'] = project_data.get('description', '')
            existing['updated_at'] = project_data.get('updated_at') or now_iso
            existing['created_at'] = existing.get('created_at') or project_data.get('created_at') or now_iso
            existing['filename'] = project_data.get('filename') or '{}.xmind'.format(existing['name'])
            existing['original_filename'] = project_data.get('original_filename') or existing['filename']
            existing['source'] = 'repo_sync'
            existing['repo_case_path'] = repo_case_path
        else:
            project_id = xmind_service.generate_project_id()
            project_data['id'] = project_id
            project_data['created_at'] = project_data.get('created_at') or now_iso
            project_data['updated_at'] = project_data.get('updated_at') or now_iso

            if not xmind_service.save_project(project_id, project_data):
                return ''

            projects.append({
                'id': project_id,
                'name': project_data.get('name') or str(project_name or ''),
                'description': project_data.get('description', ''),
                'created_at': project_data.get('created_at') or now_iso,
                'updated_at': project_data.get('updated_at') or now_iso,
                'original_filename': project_data.get('original_filename') or project_data.get('filename') or '{}.xmind'.format(project_data.get('name') or project_name),
                'filename': project_data.get('filename') or '{}.xmind'.format(project_data.get('name') or project_name),
                'source': 'repo_sync',
                'repo_case_path': repo_case_path,
            })

        if not xmind_service.save_projects(projects):
            return ''

        return str(project_id)
    except Exception:
        return ''


def _normalize_project_key(value):
    text = str(value or '').strip()
    if not text:
        return ''
    text = text.replace('\\', '/')
    text = text.split('/')[-1]
    text = re.sub(r'\.(xmind|xlsx|json)$', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\s+', '', text)
    return text.lower()


def _parse_project_datetime(value):
    raw = str(value or '').strip()
    if not raw:
        return datetime.min

    normalized = raw.replace('Z', '+00:00').replace('/', '-').replace('T', ' ')
    for fmt in ('%Y-%m-%d %H:%M:%S.%f', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M'):
        try:
            return datetime.strptime(normalized, fmt)
        except Exception:
            pass

    try:
        return datetime.fromisoformat(raw.replace('Z', '+00:00'))
    except Exception:
        return datetime.min


def _project_match_meta(project, target_name):
    target_norm = _normalize_project_key(target_name)
    if not target_norm:
        return {
            'score': 0,
            'mode': 'none'
        }

    fields = ('name', 'original_filename', 'filename', 'repo_xmind_path')
    best_score = 0
    best_mode = 'none'

    for field in fields:
        value = str((project or {}).get(field) or '').strip()
        if not value:
            continue

        candidate_norm = _normalize_project_key(value)
        if not candidate_norm:
            continue

        if candidate_norm == target_norm:
            return {
                'score': 100,
                'mode': f'exact:{field}'
            }

        if candidate_norm in target_norm or target_norm in candidate_norm:
            shorter = min(len(candidate_norm), len(target_norm))
            longer = max(len(candidate_norm), len(target_norm)) or 1
            ratio = shorter / longer

            # 避免将“测试案例”这类过短关键词误识别为目标项目
            if shorter >= 8 and ratio >= 0.72:
                score = int(70 + ratio * 20)
                if score > best_score:
                    best_score = score
                    best_mode = f'fuzzy:{field}'

    return {
        'score': best_score,
        'mode': best_mode
    }


def _load_execution_by_project_name(project_name):
    project_name = str(project_name or '').strip()
    empty_result = {
        'project': None,
        'summary': {'total': 0, 'passed': 0, 'failed': 0, 'pending': 0, 'all_passed': False},
        'cases': []
    }
    if not project_name:
        return empty_result

    data_dir = _resolve_xmind_data_dir()
    if not data_dir:
        return empty_result

    projects_file = data_dir / 'projects.json'
    projects_dir = data_dir / 'projects'

    try:
        projects = json.loads(projects_file.read_text(encoding='utf-8') or '[]')
    except Exception:
        projects = []

    matched = []

    def collect_matches(items):
        local_matches = []
        for project in items:
            match_meta = _project_match_meta(project, project_name)
            if match_meta['score'] <= 0:
                continue
            project_copy = dict(project or {})
            project_copy['_match_score'] = match_meta['score']
            project_copy['_match_mode'] = match_meta['mode']
            local_matches.append(project_copy)
        return local_matches

    matched = collect_matches(projects)

    if not matched:
        synced_project_id = _sync_execution_project_from_repo_case(project_name, data_dir)
        if synced_project_id:
            try:
                projects = json.loads(projects_file.read_text(encoding='utf-8') or '[]')
            except Exception:
                projects = []
            matched = collect_matches(projects)

    if not matched:
        return empty_result

    # 优先高置信匹配（精确匹配），其次中置信模糊匹配；同分按更新时间倒序
    matched.sort(
        key=lambda item: (
            int(item.get('_match_score') or 0),
            _parse_project_datetime(item.get('updated_at')),
            _parse_project_datetime(item.get('created_at')),
        ),
        reverse=True,
    )

    project_meta = matched[0]
    match_score = int(project_meta.get('_match_score') or 0)
    match_mode = str(project_meta.get('_match_mode') or 'none')
    match_confidence = 'high' if match_score >= 100 else ('medium' if match_score >= 80 else 'low')

    project_id = project_meta.get('id')
    project_file = projects_dir / f"{project_id}.json"
    if not project_file.exists():
        return empty_result

    try:
        project_data = json.loads(project_file.read_text(encoding='utf-8') or '{}')
    except Exception:
        project_data = {}

    cases = []

    def walk(nodes, path_stack):
        for node in nodes or []:
            title = str(node.get('title') or node.get('name') or '').strip()
            node_type = str(node.get('type') or '')
            next_stack = path_stack + ([title] if title else [])
            if node_type == 'test_case':
                status = str(node.get('status') or 'pending').strip() or 'pending'
                cases.append({
                    'id': node.get('id'),
                    'title': title or '未命名用例',
                    'status': status,
                    'execution_notes': str(node.get('execution_notes') or '').strip(),
                    'path': ' / '.join(path_stack)
                })
            if node.get('children'):
                walk(node.get('children'), next_stack)

    walk(project_data.get('modules', []), [])

    total = len(cases)
    passed = len([c for c in cases if c['status'] == 'pass'])
    failed = len([c for c in cases if c['status'] == 'fail'])
    pending = len([c for c in cases if c['status'] == 'pending'])

    return {
        'project': {
            'id': project_id,
            'name': str(project_meta.get('name') or project_name),
            'source': str(project_meta.get('source') or ''),
            'repo_xmind_path': str(project_meta.get('repo_xmind_path') or ''),
            'filename': str(project_meta.get('filename') or ''),
            'original_filename': str(project_meta.get('original_filename') or ''),
            'updated_at': str(project_meta.get('updated_at') or ''),
            'created_at': str(project_meta.get('created_at') or ''),
            'match_mode': match_mode,
            'match_score': match_score,
            'match_confidence': match_confidence,
        },
        'summary': {
            'total': total,
            'passed': passed,
            'failed': failed,
            'pending': pending,
            'all_passed': total > 0 and failed == 0 and pending == 0
        },
        'cases': cases
    }


def _build_completion_snapshot(plan):
    requirements, requirement = _find_requirement_by_plan(plan)
    bug_info = _collect_related_bugs(requirement)
    execution = _load_execution_by_project_name(plan.get('case'))

    requirement_id = requirement.get('id') if requirement else None
    requirement_title = str((requirement or {}).get('title') or plan.get('demand') or '').strip()

    bug_jump_url = '/bug.html'
    if requirement_title:
        bug_jump_url = '/bug.html?q={}'.format(quote(requirement_title))

    case_name = str(plan.get('case') or '').strip()
    case_jump_url = '/xmind.html'
    case_project = (execution or {}).get('project') or {}
    case_project_id = str(case_project.get('id') or '').strip()
    case_project_match_confidence = str(case_project.get('match_confidence') or '').strip().lower()
    case_project_id_reliable = bool(case_project_id and case_project_match_confidence == 'high')
    if case_name:
        if case_project_id_reliable:
            case_jump_url = '/xmind.html?project_id={}&project={}'.format(quote(case_project_id), quote(case_name))
        else:
            case_jump_url = '/xmind.html?project={}'.format(quote(case_name))
    elif case_project_id_reliable:
        case_jump_url = '/xmind.html?project_id={}'.format(quote(case_project_id))

    requirement_url_title = quote(requirement_title) if requirement_title else ''

    return {
        'requirement': {
            'id': requirement_id,
            'title': requirement_title,
            'status': requirement.get('status') if requirement else None,
            'exists': requirement is not None
        },
        'bugs': {
            'total': len(bug_info['all']),
            'unclosedCount': len(bug_info['unclosed']),
            'closedCount': len(bug_info['closed']),
            'unclosed': bug_info['unclosed']
        },
        'execution': {
            'project': execution['project'],
            'summary': execution['summary'],
            'cases': execution['cases']
        },
        'jumpUrls': {
            'bug': bug_jump_url,
            'case': case_jump_url,
            'requirement': '/xuqiu.html?requirementId={}&requirement={}'.format(requirement_id, requirement_url_title) if requirement_id else '/xuqiu.html?requirement={}'.format(requirement_url_title)
        }
    }


def validate_plan_completion():
    logger.info("测试计划完成前校验-开始处理")
    try:
        payload = request.get_json() or {}
        plan_id = payload.get('planId')
        if not plan_id:
            return jsonify({'success': False, 'message': '计划ID不能为空'})

        _, _, plan = _find_plan_by_id(plan_id)
        if not plan:
            return jsonify({'success': False, 'message': '未找到对应测试计划'})

        snapshot = _build_completion_snapshot(plan)

        if not snapshot['requirement']['exists']:
            return jsonify({'success': False, 'message': '关联需求不存在，请先修正测试计划后再完成'})

        return jsonify({
            'success': True,
            'data': snapshot
        })
    except Exception as e:
        logger.error("测试计划完成前校验-捕获异常！异常原因为：%s", e)
        return jsonify({'success': False, 'message': str(e)})


def _sanitize_filename(name):
    text = str(name or '').strip() or '测试计划'
    text = re.sub(r'[\\/:*?"<>|\r\n]+', '_', text)
    return text[:80]


def _build_test_conclusion(snapshot):
    execution = snapshot['execution']['summary']
    bugs_unclosed = snapshot['bugs']['unclosedCount']
    if bugs_unclosed > 0:
        return '存在未关闭BUG，暂不满足上线条件。'
    if execution['failed'] == 0 and execution['pending'] == 0:
        return '全部测试用例执行通过，建议进入上线准备。'
    if execution['failed'] > 0:
        return '存在失败用例，建议复核后再上线。'
    return '存在未执行用例，建议补充执行后上线。'


def _generate_plan_report_docx(plan, snapshot, report_path):
    if Document is None:
        raise RuntimeError('缺少python-docx依赖，无法导出Word报告')

    document = Document()
    document.add_heading('测试报告', level=1)
    document.add_paragraph('计划名称：{}'.format(plan.get('planName') or ''))

    now_text = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    execution = snapshot['execution']['summary']

    document.add_paragraph('测试需求：{}'.format(snapshot['requirement']['title'] or plan.get('demand') or ''))
    document.add_paragraph('测试人：{}'.format(plan.get('user') or plan.get('creator') or ''))
    document.add_paragraph('测试时间：{}'.format(now_text))
    document.add_paragraph('上线版本：{}'.format(plan.get('version') or ''))

    document.add_heading('案例执行情况', level=2)
    document.add_paragraph('总数：{}，通过：{}，失败：{}，未执行：{}'.format(
        execution['total'], execution['passed'], execution['failed'], execution['pending']
    ))

    case_table = document.add_table(rows=1, cols=5)
    case_header = case_table.rows[0].cells
    case_header[0].text = '序号'
    case_header[1].text = '用例标题'
    case_header[2].text = '状态'
    case_header[3].text = '执行备注'
    case_header[4].text = '路径'

    status_map = {'pass': '通过', 'fail': '失败', 'pending': '未执行'}
    for index, case in enumerate(snapshot['execution']['cases'], start=1):
        row_cells = case_table.add_row().cells
        row_cells[0].text = str(index)
        row_cells[1].text = str(case.get('title') or '')
        row_cells[2].text = status_map.get(case.get('status'), str(case.get('status') or ''))
        row_cells[3].text = str(case.get('execution_notes') or '')
        row_cells[4].text = str(case.get('path') or '')

    document.add_heading('BUG情况', level=2)
    document.add_paragraph('关联BUG总数：{}，未关闭：{}，已关闭：{}'.format(
        snapshot['bugs']['total'], snapshot['bugs']['unclosedCount'], snapshot['bugs']['closedCount']
    ))

    bug_rows = snapshot['bugs']['unclosed']
    if bug_rows:
        bug_table = document.add_table(rows=1, cols=5)
        bug_header = bug_table.rows[0].cells
        bug_header[0].text = '序号'
        bug_header[1].text = 'BUG标题'
        bug_header[2].text = '状态'
        bug_header[3].text = '处理人'
        bug_header[4].text = '反馈时间'
        for index, bug in enumerate(bug_rows, start=1):
            row_cells = bug_table.add_row().cells
            row_cells[0].text = str(index)
            row_cells[1].text = str(bug.get('title') or '')
            row_cells[2].text = str(bug.get('status') or '')
            row_cells[3].text = str(bug.get('handler') or '')
            row_cells[4].text = str(bug.get('feedbackDate') or '')
    else:
        document.add_paragraph('无未关闭BUG。')

    document.add_heading('测试结论', level=2)
    document.add_paragraph(_build_test_conclusion(snapshot))

    document.save(report_path)


def complete_plan_with_actions():
    logger.info("测试计划完成动作-开始处理")
    try:
        payload = request.get_json() or {}
        plan_id = payload.get('planId')
        force_continue = bool(payload.get('forceContinue', False))

        if not plan_id:
            return jsonify({'success': False, 'message': '计划ID不能为空'})

        plans, plan_index, plan = _find_plan_by_id(plan_id)
        if not plan:
            return jsonify({'success': False, 'message': '未找到对应测试计划'})

        snapshot = _build_completion_snapshot(plan)
        if not snapshot['requirement']['exists']:
            return jsonify({'success': False, 'message': '关联需求不存在，请先修正测试计划后再完成'})

        if snapshot['bugs']['unclosedCount'] > 0:
            return jsonify({
                'success': False,
                'code': 'BLOCKED_BY_BUG',
                'message': '关联需求下存在未关闭BUG，请处理后再完成。',
                'data': snapshot
            })

        execution = snapshot['execution']['summary']
        if execution['pending'] > 0:
            return jsonify({
                'success': False,
                'code': 'BLOCKED_BY_PENDING',
                'message': '存在未执行用例，需全部执行后才能完成。',
                'data': snapshot
            })

        if execution['failed'] > 0 and not force_continue:
            return jsonify({
                'success': False,
                'code': 'NEED_CONFIRM',
                'message': '存在失败用例，请确认是否继续完成。',
                'data': snapshot
            })

        requirement_id = snapshot['requirement']['id']
        if requirement_id is not None:
            requirements = _read_json_list(requirementsfile)
            for req in requirements:
                if int(req.get('id', -1)) == int(requirement_id):
                    req['status'] = 4  # 上线准备
                    break
            _write_json_list(requirementsfile, requirements)

        now = datetime.now()
        now_text = now.strftime('%Y-%m-%d %H:%M:%S')
        safe_name = _sanitize_filename(plan.get('planName') or plan.get('id'))
        report_filename = '{}_{}.docx'.format(safe_name, now.strftime('%Y%m%d%H%M%S'))
        report_path = os.path.join(reports_dir, report_filename)

        _generate_plan_report_docx(plan, snapshot, report_path)

        plans[plan_index]['testCompleteTag'] = '测试完成'
        plans[plan_index]['testCompleteAt'] = now_text
        plans[plan_index]['testReportFile'] = report_filename
        plans[plan_index]['testConclusion'] = _build_test_conclusion(snapshot)
        _write_json_list(plan_txt, plans)

        updated_plan = plans[plan_index]
        return jsonify({
            'success': True,
            'message': '测试计划已完成，已更新需求状态并生成测试报告。',
            'data': {
                'plan': updated_plan,
                'requirement': {
                    'id': requirement_id,
                    'title': snapshot['requirement']['title'],
                    'status': 4
                },
                'report': {
                    'filename': report_filename,
                    'downloadUrl': '/api/plan/report/download?planId={}'.format(updated_plan.get('id'))
                },
                'snapshot': snapshot
            }
        })
    except Exception as e:
        logger.error("测试计划完成动作-捕获异常！异常原因为：%s", e)
        return jsonify({'success': False, 'message': str(e)})


def download_plan_report():
    logger.info("下载测试计划报告-开始处理")
    try:
        plan_id = request.args.get('planId')
        if not plan_id:
            return jsonify({'success': False, 'message': '计划ID不能为空'})

        _, _, plan = _find_plan_by_id(plan_id)
        if not plan:
            return jsonify({'success': False, 'message': '未找到对应测试计划'})

        report_filename = str(plan.get('testReportFile') or '').strip()
        if not report_filename:
            return jsonify({'success': False, 'message': '当前计划暂无测试报告'})

        report_path = os.path.join(reports_dir, report_filename)
        if not os.path.exists(report_path):
            return jsonify({'success': False, 'message': '测试报告文件不存在'})

        return send_file(
            report_path,
            as_attachment=True,
            download_name=report_filename,
            mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        )
    except Exception as e:
        logger.error("下载测试计划报告-捕获异常！异常原因为：%s", e)
        return jsonify({'success': False, 'message': str(e)})
