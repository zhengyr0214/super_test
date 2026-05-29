import json


def is_json_file_valid(file_path):
    try:
        # 打开并读取文件内容
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()

        # 尝试解析 JSON 内容
        json.loads(content)
        print("文件是有效的 JSON 格式！")
        return True
    except json.JSONDecodeError as e:
        print(f"文件不是有效的 JSON 格式，错误信息：{e}")
        return False
    except Exception as e:
        print(f"发生错误：{e}")
        return False


if __name__ == "__main__":
    file_path = input("请输入要检查的文件路径：")
    is_json_file_valid(file_path)