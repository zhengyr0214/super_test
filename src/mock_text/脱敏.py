import re
import json


def desensitize_name(text):
    # 匹配中文人名（假设人名由2-4个汉字组成）
    name_pattern = r'(?<![^\u4e00-\u9fa5])[^\u4e00-\u9fa5]{2,4}(?![^\u4e00-\u9fa5])'
    # 替换为保留第一个字，其余用星号脱敏
    return re.sub(name_pattern, lambda x: x.group(0)[0] + "*" * (len(x.group(0)) - 1), text)


def desensitize_company(text):
    # 匹配公司名称的关键字（可以根据实际情况调整）
    company_keywords = ['有限公司', '科技', '集团', '股份', '发展', '实业', '控股']
    for keyword in company_keywords:
        # 查找所有匹配的公司名称位置
        for match in re.finditer(re.escape(keyword), text):
            start = match.start()
            end = match.end()
            # 确定往前6个字符的范围
            desens_start = max(0, start - 6)
            desens_end = start
            # 对范围内的字符进行脱敏
            text = text[:desens_start] + '*' * (desens_end - desens_start) + text[desens_end:]
    return text


def desensitize_file(input_path, output_path):
    try:
        # 读取文件内容
        with open(input_path, 'r', encoding='utf-8') as file:
            content = file.read()

        # 对人名进行脱敏
        content = desensitize_name(content)
        # 对公司名称进行脱敏
        content = desensitize_company(content)

        # 将脱敏后的内容写入新文件
        with open(output_path, 'w', encoding='utf-8') as file:
            file.write(content)

        # 检查是否是正确的 JSON 格式
        if is_valid_json(content):
            print("文件脱敏完成，且内容是正确的 JSON 格式！")
        else:
            print("文件脱敏完成，但内容不是正确的 JSON 格式，请检查！")

    except Exception as e:
        print(f"发生错误: {e}")


def is_valid_json(json_str):
    try:
        json.loads(json_str)
        return True
    except ValueError as e:
        print(f"JSON 格式错误: {e}")
        return False


# 示例 usage
input_file = "rpa_tax.json"  # 输入文件路径
output_file = "rpa_tax_new.json"  # 输出文件路径
desensitize_file(input_file, output_file)