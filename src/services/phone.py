from flask import Flask, request, jsonify, render_template, send_file
from flask_cors import CORS
import json
import os
from datetime import datetime
import logging
import traceback



logger = logging.getLogger(__name__)

# 原有的窗口列表文件路径
http_list = "/home/tdops/python/super_test_new/src/file/phone/list.txt"

# 新增：文件夹数据结构文件路径
FOLDER_DATA_FILE = "/home/tdops/python/super_test_new/src/file/phone/folders.json"


def init_folder_data():
    """初始化文件夹数据结构"""
    logger.info("初始化文件夹数据结构")
    try:
        if not os.path.exists(FOLDER_DATA_FILE):
            default_data = {
                "folders": [],
                "windows": []  # 不在文件夹中的窗口
            }

            # 尝试迁移现有的窗口数据
            try:
                if os.path.exists(http_list):
                    with open(http_list, 'r', encoding='utf-8') as file:
                        old_windows = json.load(file)

                    logger.info(f"迁移 {len(old_windows)} 个旧窗口数据")

                    # 将旧数据转为新格式
                    for window in old_windows:
                        # 兼容不同格式的ID
                        window_id = window.get('id')
                        if window_id is None:
                            window_id = window.get('_id')
                            if window_id is None:
                                # 生成新ID
                                window_id = len(default_data["windows"]) + 1

                        new_window = {
                            "id": int(window_id) if isinstance(window_id, (int, float)) else window_id,
                            "title": window.get("title", "未命名窗口"),
                            "url": window.get("url", ""),
                            "ratio": window.get("ratio", "19.5:9"),
                            "folderId": None  # 不在任何文件夹中
                        }
                        default_data["windows"].append(new_window)

                    logger.info("旧数据迁移完成")

                    # 备份旧文件
                    backup_file = http_list + ".backup"
                    with open(backup_file, 'w', encoding='utf-8') as backup:
                        json.dump(old_windows, backup, ensure_ascii=False, indent=4)
                    logger.info(f"旧数据已备份到: {backup_file}")

            except Exception as e:
                logger.error(f"迁移旧数据失败: {e}")
                logger.error(traceback.format_exc())

            # 写入新文件
            with open(FOLDER_DATA_FILE, 'w', encoding='utf-8') as file:
                json.dump(default_data, file, ensure_ascii=False, indent=4)

            logger.info(f"创建新的文件夹数据结构文件: {FOLDER_DATA_FILE}")

        return True
    except Exception as e:
        logger.error(f"初始化文件夹数据结构失败: {e}")
        logger.error(traceback.format_exc())
        return False


def get_folder_data():
    """获取完整的文件夹数据"""
    logger.info("获取文件夹数据-开始处理")
    try:
        # 确保数据文件存在
        init_folder_data()

        with open(FOLDER_DATA_FILE, 'r', encoding='utf-8') as file:
            data = json.load(file)

        logger.info(
            f"获取文件夹数据-处理完成，共有 {len(data.get('folders', []))} 个文件夹和 {len(data.get('windows', []))} 个窗口")
        return jsonify(data)
    except Exception as e:
        logger.error(f"获取文件夹数据-捕获异常！异常原因为：{e}")
        logger.error(traceback.format_exc())
        return jsonify({"error": str(e), "success": False}), 500


def add_folder():
    """新增文件夹"""
    logger.info("新增文件夹-开始处理")
    try:
        data = request.get_json()
        logger.info(f"接收到的文件夹数据: {data}")

        folder_name = data.get("name")
        parent_id = data.get("parentId")  # None表示一级目录

        if not folder_name or not folder_name.strip():
            logger.warning("新增文件夹-文件夹名称不能为空")
            return jsonify({"success": False, "message": "文件夹名称不能为空"}), 400

        # 确保数据文件存在
        init_folder_data()

        with open(FOLDER_DATA_FILE, 'r', encoding='utf-8') as file:
            folder_data = json.load(file)

        # 生成新的文件夹ID
        new_id = 1
        if folder_data["folders"]:
            folder_ids = [f.get("id", 0) for f in folder_data["folders"] if isinstance(f.get("id"), (int, float))]
            if folder_ids:
                max_id = max(folder_ids)
                new_id = int(max_id) + 1

        # 验证parentId是否存在
        if parent_id:
            parent_exists = any(f["id"] == parent_id for f in folder_data["folders"])
            if not parent_exists:
                logger.warning(f"新增文件夹-父文件夹不存在: {parent_id}")
                return jsonify({"success": False, "message": "父文件夹不存在"}), 400

        new_folder = {
            "id": new_id,
            "name": folder_name.strip(),
            "parentId": parent_id if parent_id else None,
            "createdAt": datetime.now().isoformat()
        }

        folder_data["folders"].append(new_folder)

        with open(FOLDER_DATA_FILE, 'w', encoding='utf-8') as file:
            json.dump(folder_data, file, ensure_ascii=False, indent=4)

        logger.info(f"新增文件夹-处理完成！新文件夹ID: {new_id}, 名称: {folder_name}")
        return jsonify({"id": new_id, "success": True})

    except Exception as e:
        logger.error(f"新增文件夹-捕获异常！异常原因为：{e}")
        logger.error(traceback.format_exc())
        return jsonify({"error": str(e), "success": False}), 500


def update_folder():
    """更新文件夹"""
    logger.info("更新文件夹-开始处理")
    try:
        data = request.get_json()
        logger.info(f"接收到的更新文件夹数据: {data}")

        folder_id = data.get("id")
        folder_name = data.get("name")

        if not folder_id or not folder_name or not folder_name.strip():
            logger.warning("更新文件夹-参数不能为空")
            return jsonify({"success": False, "message": "参数不能为空"}), 400

        # 确保数据文件存在
        init_folder_data()

        with open(FOLDER_DATA_FILE, 'r', encoding='utf-8') as file:
            folder_data = json.load(file)

        # 查找要更新的文件夹
        folder_found = False
        for folder in folder_data["folders"]:
            if folder["id"] == folder_id:
                folder["name"] = folder_name.strip()
                folder_found = True
                logger.info(f"更新文件夹-找到并更新文件夹ID: {folder_id}")
                break

        if not folder_found:
            logger.warning(f"更新文件夹-未找到ID为{folder_id}的文件夹")
            return jsonify({"success": False, "message": "文件夹不存在"}), 404

        with open(FOLDER_DATA_FILE, 'w', encoding='utf-8') as file:
            json.dump(folder_data, file, ensure_ascii=False, indent=4)

        logger.info(f"更新文件夹-处理完成！文件夹ID: {folder_id}")
        return jsonify({"success": True})

    except Exception as e:
        logger.error(f"更新文件夹-捕获异常！异常原因为：{e}")
        logger.error(traceback.format_exc())
        return jsonify({"error": str(e), "success": False}), 500


def delete_folder(folder_id):
    """删除文件夹"""
    logger.info(f"删除文件夹-开始处理，文件夹ID: {folder_id}")
    try:
        # 确保数据文件存在
        init_folder_data()

        with open(FOLDER_DATA_FILE, 'r', encoding='utf-8') as file:
            folder_data = json.load(file)

        # 检查文件夹是否存在
        folder_exists = any(f["id"] == folder_id for f in folder_data["folders"])
        if not folder_exists:
            logger.warning(f"删除文件夹-未找到ID为{folder_id}的文件夹")
            return jsonify({"success": False, "message": "文件夹不存在"}), 404

        # 检查是否有子文件夹
        has_children = any(f.get("parentId") == folder_id for f in folder_data["folders"])
        if has_children:
            logger.warning(f"删除文件夹-文件夹ID:{folder_id}有子文件夹，无法删除")
            return jsonify({"success": False, "message": "请先删除子文件夹"}), 400

        # 将该文件夹下的窗口移动到根目录（folderId设为None）
        moved_count = 0
        for window in folder_data["windows"]:
            if window.get("folderId") == folder_id:
                window["folderId"] = None
                moved_count += 1

        logger.info(f"删除文件夹-将{moved_count}个窗口移动到根目录")

        # 删除文件夹
        original_count = len(folder_data["folders"])
        folder_data["folders"] = [f for f in folder_data["folders"] if f["id"] != folder_id]

        if len(folder_data["folders"]) == original_count:
            logger.warning(f"删除文件夹-未删除任何文件夹")
            return jsonify({"success": False, "message": "文件夹删除失败"}), 500

        with open(FOLDER_DATA_FILE, 'w', encoding='utf-8') as file:
            json.dump(folder_data, file, ensure_ascii=False, indent=4)

        logger.info(f"删除文件夹-处理完成！删除文件夹ID: {folder_id}")
        return jsonify({"success": True})

    except Exception as e:
        logger.error(f"删除文件夹-捕获异常！异常原因为：{e}")
        logger.error(traceback.format_exc())
        return jsonify({"error": str(e), "success": False}), 500


# 修改现有的窗口操作函数以支持文件夹功能
def get_httplist():
    """获取窗口列表（兼容旧接口，返回新数据结构）"""
    logger.info("获取http列表项目-开始处理")
    try:
        # 现在返回完整的数据结构
        init_folder_data()

        with open(FOLDER_DATA_FILE, 'r', encoding='utf-8') as file:
            data = json.load(file)

        logger.info(f"获取http列表项目-处理完成！共有 {len(data.get('windows', []))} 个窗口")
        return jsonify(data)
    except Exception as e:
        logger.error(f"获取http列表项目-捕获异常！异常原因为：{e}")
        logger.error(traceback.format_exc())
        return jsonify({"error": str(e), "success": False}), 500


def add_http():
    """新增http窗口"""
    logger.info("新增http窗口-开始处理")
    try:
        data = request.get_json()
        logger.info(f"接收到的窗口数据: {data}")

        # 读取完整的数据结构
        init_folder_data()
        with open(FOLDER_DATA_FILE, 'r', encoding='utf-8') as file:
            folder_data = json.load(file)

        # 生成新的窗口ID
        new_id = 1
        all_windows = folder_data["windows"]
        if all_windows:
            # 提取所有窗口ID
            window_ids = []
            for w in all_windows:
                wid = w.get('id')
                if wid is not None:
                    # 尝试转换为整数
                    try:
                        if isinstance(wid, str):
                            # 尝试从字符串转换
                            if wid.isdigit():
                                window_ids.append(int(wid))
                            else:
                                # 对于非数字ID，我们使用当前最大数字ID+1
                                continue
                        else:
                            window_ids.append(int(wid))
                    except (ValueError, TypeError):
                        # 如果转换失败，跳过这个ID
                        continue

            if window_ids:
                max_id = max(window_ids)
                new_id = max_id + 1

        # 获取folderId（可能为None表示不在文件夹中）
        folder_id = data.get("folderId")

        # 验证folderId是否存在
        if folder_id is not None:
            # 检查folder_id是否为有效数字
            try:
                if isinstance(folder_id, str):
                    folder_id = int(folder_id)

                folder_exists = any(f["id"] == folder_id for f in folder_data["folders"])
                if not folder_exists:
                    logger.warning(f"新增http窗口-指定的文件夹不存在: {folder_id}")
                    folder_id = None
            except (ValueError, TypeError):
                logger.warning(f"新增http窗口-文件夹ID格式无效: {folder_id}")
                folder_id = None

        # 添加新的窗口数据
        new_window = {
            "id": new_id,
            "title": data.get("title", "未命名窗口"),
            "url": data.get("url", ""),
            "ratio": data.get("ratio", "19.5:9"),
            "folderId": folder_id
        }
        folder_data["windows"].append(new_window)

        # 写入文件
        with open(FOLDER_DATA_FILE, 'w', encoding='utf-8') as file:
            json.dump(folder_data, file, ensure_ascii=False, indent=4)

        response = jsonify({
            "id": new_id,
            "success": True
        })
        logger.info(f"新增http窗口-处理完成！新窗口ID: {new_id}, 标题: {data.get('title')}")
        return response

    except Exception as e:
        logger.error(f"新增http窗口-捕获异常！异常原因为：{e}")
        logger.error(traceback.format_exc())
        return jsonify({"error": str(e), "success": False}), 500


def dele_http(window_id):
    """删除http窗口"""
    logger.info(f"删除http窗口-开始处理，窗口ID: {window_id}")
    try:
        # 读取完整的数据结构
        init_folder_data()
        with open(FOLDER_DATA_FILE, 'r', encoding='utf-8') as file:
            folder_data = json.load(file)

        # 尝试将window_id转换为整数（如果它是数字字符串）
        try:
            if isinstance(window_id, str) and window_id.isdigit():
                window_id_int = int(window_id)
            else:
                window_id_int = window_id
        except (ValueError, TypeError):
            window_id_int = window_id

        # 查找要删除的窗口
        original_count = len(folder_data["windows"])
        folder_data["windows"] = [w for w in folder_data["windows"]
                                  if not (str(w.get('id', '')) == str(window_id) or
                                          str(w.get('_id', '')) == str(window_id) or
                                          w.get('id') == window_id_int)]

        # 检查是否真的删除了
        if len(folder_data["windows"]) == original_count:
            logger.warning(f"未找到ID为{window_id}的窗口")
            return jsonify({"success": False, "message": "窗口不存在"}), 404

        # 写入文件
        with open(FOLDER_DATA_FILE, 'w', encoding='utf-8') as file:
            json.dump(folder_data, file, ensure_ascii=False, indent=4)

        logger.info(f"删除http窗口-处理完成！删除窗口ID: {window_id}")
        return jsonify({"success": True, "message": "删除成功"})

    except Exception as e:
        logger.error(f"删除http窗口-捕获异常！异常原因为：{e}")
        logger.error(traceback.format_exc())
        return jsonify({"error": str(e), "success": False}), 500


def update_http():
    """更新http窗口"""
    logger.info(f"更新http窗口-开始处理")
    try:
        data = request.get_json()
        logger.info(f"接收到的更新窗口数据: {data}")

        # 获取要更新的窗口ID
        window_id = data.get("id")
        if not window_id:
            logger.warning("更新http窗口-未提供窗口ID")
            return jsonify({"success": False, "message": "窗口ID不能为空"}), 400

        # 尝试将window_id转换为整数（如果它是数字字符串）
        try:
            if isinstance(window_id, str) and window_id.isdigit():
                window_id_int = int(window_id)
            else:
                window_id_int = window_id
        except (ValueError, TypeError):
            window_id_int = window_id

        # 读取完整的数据结构
        init_folder_data()
        with open(FOLDER_DATA_FILE, 'r', encoding='utf-8') as file:
            folder_data = json.load(file)

        # 查找要更新的窗口
        window_found = False
        for window in folder_data["windows"]:
            # 检查ID是否匹配（支持id和_id字段，以及不同类型）
            window_match = False
            wid = window.get('id')

            # 检查多种可能的ID匹配方式
            if (str(wid) == str(window_id) or
                    str(window.get('_id', '')) == str(window_id) or
                    wid == window_id_int):
                window_match = True

            if window_match:
                # 更新窗口字段
                if 'title' in data:
                    window['title'] = data['title']
                if 'url' in data:
                    window['url'] = data['url']
                if 'ratio' in data:
                    window['ratio'] = data['ratio']
                if 'folderId' in data:
                    folder_id = data['folderId']
                    # 验证folderId是否存在
                    if folder_id is not None:
                        try:
                            if isinstance(folder_id, str) and folder_id.isdigit():
                                folder_id = int(folder_id)

                            folder_exists = any(f["id"] == folder_id for f in folder_data["folders"])
                            if not folder_exists:
                                logger.warning(f"更新http窗口-指定的文件夹不存在: {folder_id}")
                                folder_id = None
                        except (ValueError, TypeError):
                            logger.warning(f"更新http窗口-文件夹ID格式无效: {folder_id}")
                            folder_id = None

                    window['folderId'] = folder_id

                window_found = True
                logger.info(f"更新http窗口-找到并更新窗口ID: {window_id}")
                break

        if not window_found:
            logger.warning(f"更新http窗口-未找到ID为{window_id}的窗口")
            return jsonify({"success": False, "message": "窗口不存在"}), 404

        # 写入文件
        with open(FOLDER_DATA_FILE, 'w', encoding='utf-8') as file:
            json.dump(folder_data, file, ensure_ascii=False, indent=4)

        logger.info(f"更新http窗口-处理完成！更新窗口ID: {window_id}")
        return jsonify({"success": True, "message": "更新成功"})

    except Exception as e:
        logger.error(f"更新http窗口-捕获异常！异常原因为：{e}")
        logger.error(traceback.format_exc())
        return jsonify({"error": str(e), "success": False}), 500


def move_window():
    """移动窗口到文件夹"""
    logger.info("移动窗口到文件夹-开始处理")
    try:
        data = request.get_json()
        logger.info(f"接收到的移动窗口数据: {data}")

        window_id = data.get("windowId")
        folder_id = data.get("folderId")  # 可以为None

        if not window_id:
            logger.warning("移动窗口到文件夹-窗口ID不能为空")
            return jsonify({"success": False, "message": "窗口ID不能为空"}), 400

        # 尝试转换ID类型
        try:
            if isinstance(window_id, str) and window_id.isdigit():
                window_id_int = int(window_id)
            else:
                window_id_int = window_id
        except (ValueError, TypeError):
            window_id_int = window_id

        # 确保数据文件存在
        init_folder_data()
        with open(FOLDER_DATA_FILE, 'r', encoding='utf-8') as file:
            folder_data = json.load(file)

        # 验证窗口是否存在
        window_exists = False
        for window in folder_data["windows"]:
            wid = window.get('id')
            if (str(wid) == str(window_id) or
                    str(window.get('_id', '')) == str(window_id) or
                    wid == window_id_int):
                window_exists = True
                break

        if not window_exists:
            logger.warning(f"移动窗口到文件夹-未找到ID为{window_id}的窗口")
            return jsonify({"success": False, "message": "窗口不存在"}), 404

        # 验证文件夹是否存在（如果指定了folderId）
        if folder_id is not None:
            try:
                if isinstance(folder_id, str) and folder_id.isdigit():
                    folder_id_int = int(folder_id)
                else:
                    folder_id_int = folder_id

                folder_exists = any(f["id"] == folder_id_int for f in folder_data["folders"])
                if not folder_exists:
                    logger.warning(f"移动窗口到文件夹-文件夹不存在: {folder_id}")
                    return jsonify({"success": False, "message": "文件夹不存在"}), 404
            except (ValueError, TypeError):
                logger.warning(f"移动窗口到文件夹-文件夹ID格式无效: {folder_id}")
                return jsonify({"success": False, "message": "文件夹ID格式无效"}), 400

        # 更新窗口的folderId
        for window in folder_data["windows"]:
            wid = window.get('id')
            if (str(wid) == str(window_id) or
                    str(window.get('_id', '')) == str(window_id) or
                    wid == window_id_int):
                # 转换folder_id为正确的类型
                if folder_id is not None:
                    try:
                        if isinstance(folder_id, str) and folder_id.isdigit():
                            window["folderId"] = int(folder_id)
                        else:
                            window["folderId"] = folder_id
                    except (ValueError, TypeError):
                        window["folderId"] = None
                else:
                    window["folderId"] = None

                logger.info(f"移动窗口到文件夹-更新窗口ID: {window_id}, 文件夹ID: {folder_id}")
                break

        with open(FOLDER_DATA_FILE, 'w', encoding='utf-8') as file:
            json.dump(folder_data, file, ensure_ascii=False, indent=4)

        logger.info(f"移动窗口到文件夹-处理完成！窗口ID: {window_id}, 文件夹ID: {folder_id}")
        return jsonify({"success": True})

    except Exception as e:
        logger.error(f"移动窗口到文件夹-捕获异常！异常原因为：{e}")
        logger.error(traceback.format_exc())
        return jsonify({"error": str(e), "success": False}), 500


# 兼容性函数：保持原有的list.txt文件同步（可选）
def sync_to_old_format():
    """将新格式的数据同步回旧的list.txt文件（保持兼容性）"""
    try:
        if not os.path.exists(FOLDER_DATA_FILE):
            return False

        with open(FOLDER_DATA_FILE, 'r', encoding='utf-8') as file:
            folder_data = json.load(file)

        # 只提取窗口数据（不包含folderId）
        old_format_windows = []
        for window in folder_data.get("windows", []):
            old_window = {
                "id": window.get("id"),
                "title": window.get("title", ""),
                "url": window.get("url", ""),
                "ratio": window.get("ratio", "19.5:9")
            }
            old_format_windows.append(old_window)

        # 写入旧格式文件
        with open(http_list, 'w', encoding='utf-8') as file:
            json.dump(old_format_windows, file, ensure_ascii=False, indent=4)

        logger.info(f"已同步 {len(old_format_windows)} 个窗口到旧格式文件")
        return True
    except Exception as e:
        logger.error(f"同步到旧格式失败: {e}")
        return False


