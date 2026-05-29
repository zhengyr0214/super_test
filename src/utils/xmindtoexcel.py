import openpyxl
from xmindparser import xmind_to_dict


def xmind_to_excel(xmind_file, excel_file):
    # 解析XMind文件
    xmind_content = xmind_to_dict(xmind_file)
    print(f"调用xmind_to_excel方法，传入xmind_file：%s",xmind_file,"传入excel_file：%s",excel_file)

    # 创建Excel工作簿
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "测试用例"

    # 设置表头
    headers = ["标题", "前置条件", "操作步骤", "预期结果"]
    for col, header in enumerate(headers, 1):
        ws.cell(row=1, column=col, value=header)

    # 用于存储测试用例数据的列表
    test_cases = []

    # 递归处理XMind内容
    def process_topics(topics, parent_titles=None):
        if parent_titles is None:
            parent_titles = []

        for topic in topics:
            title = topic.get("title", "")
            current_titles = parent_titles + [title]

            # 检查是否有子主题
            if "topics" in topic:
                # 检查子主题中是否有特殊字段
                has_special_fields = any(
                    child.get("title") in ["前置条件", "操作步骤", "预期结果"]
                    for child in topic["topics"]
                )

                if has_special_fields:
                    # 这是一个测试用例节点
                    preconditions = ""
                    steps = ""
                    expected = ""

                    for child in topic["topics"]:
                        child_title = child.get("title", "")
                        child_content = ""

                        # 获取子节点的内容
                        if "topics" in child:
                            child_content = "\n".join([
                                grandchild.get("title", "")
                                for grandchild in child["topics"]
                            ])

                        if child_title == "前置条件":
                            preconditions = child_content
                        elif child_title == "操作步骤":
                            steps = child_content
                        elif child_title == "预期结果":
                            expected = child_content

                    # 生成标题（排除特殊字段）
                    case_title = "-".join([
                        t for t in current_titles
                        if t not in ["前置条件", "操作步骤", "预期结果"]
                    ])

                    # 添加到测试用例列表
                    test_cases.append({
                        "title": case_title,
                        "preconditions": preconditions,
                        "steps": steps,
                        "expected": expected
                    })
                else:
                    # 继续处理子主题
                    process_topics(topic["topics"], current_titles)

    # 开始处理XMind内容
    if xmind_content and isinstance(xmind_content, list) and len(xmind_content) > 0:
        sheet = xmind_content[0]
        if "topic" in sheet and "topics" in sheet["topic"]:
            process_topics(sheet["topic"]["topics"])

    # 将测试用例写入Excel
    for row_idx, test_case in enumerate(test_cases, 2):
        ws.cell(row=row_idx, column=1, value=test_case["title"])
        ws.cell(row=row_idx, column=2, value=test_case["preconditions"])
        ws.cell(row=row_idx, column=3, value=test_case["steps"])
        ws.cell(row=row_idx, column=4, value=test_case["expected"])

    # 调整列宽
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width

    # 保存Excel文件
    wb.save(excel_file)
    print(f"转换完成，结果已保存到 {excel_file}")