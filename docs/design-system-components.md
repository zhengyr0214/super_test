# 测试管理系统设计规范组件清单（V1）

更新时间：2026-07-28

## 1. 顶部标题文案规范

### 1.1 命名规则
- 一级页面标题统一采用 `模块名` 或 `模块名 + 业务对象`，不使用临时词（如“登记列表”“文件上传”单独作为主标题）。
- 标题长度建议 4-12 个汉字。
- 文档页统一后缀“中心”或“管理”，例如：`Wiki 文档中心`。

### 1.2 标准标题映射（已落地）
- `bug.html` → `BUG 管理`
- `bank.html` → `银行登记`
- `banben.html` → `版本管理`
- `xuqiu.html` → `需求管理`
- `testjihua.html` → `测试计划`
- `xmind.html` → `测试案例执行`
- `anlihebing.html` → `测试案例仓库`
- `anlilist.html` → `测试案例列表`
- `anliup.html` → `测试案例上传`
- `wiki.html` → `Wiki 文档中心`
- `robot.html` → `自动化测试`
- `sendkafka.html` → `测试工具`
- `phone.html` → `多窗口测试`

说明：标题由统一脚本按 URL 自动标准化，并同步 `document.title`。

## 2. 按钮规范

### 2.1 统一基础类
- 基础类：`.sys-btn`
- 尺寸类：`.sys-btn-sm`

### 2.2 语义变体
- 主按钮：`.sys-btn-primary`
- 次按钮：`.sys-btn-secondary`
- 危险按钮：`.sys-btn-danger`
- 成功按钮：`.sys-btn-success`

### 2.3 使用原则
- 每个操作区最多 1 个主按钮。
- 破坏性操作必须使用危险按钮。
- 取消/返回统一使用次按钮。
- 工具栏按钮优先使用小尺寸按钮。

### 2.4 兼容策略（已落地）
现有按钮（如 `.btn-primary` / `.execute-btn` / `.add-btn` / `.delete-btn` 等）由脚本自动归类并附加 `sys-btn` 语义类，无需逐页改造。

## 3. 表格工具栏规范

### 3.1 统一结构
- 容器：`.sys-table-toolbar`
- 左侧区：`.sys-toolbar-left`
- 右侧区：`.sys-toolbar-right`

### 3.2 布局规则
- 左侧承载：标题、筛选、搜索输入。
- 右侧承载：新增、导入、导出、批量操作按钮。
- 移动端自动折行并改为纵向布局。

### 3.3 表格规范
- 表格统一类：`.sys-table`
- 统一边框、圆角、表头底色、hover 行效果。

### 3.4 兼容策略（已落地）
脚本会自动识别常见工具栏容器（如 `.list-header` / `.toolbar` / `.search-filter` / `.action-bar`）并转为规范结构。

## 4. 代码落地点

- 样式：`src/static/css/unified-system.css`
- 行为：`src/static/js/unified-system.js`
- 自动注入：`src/app.py`

## 5. 后续建议（V2）

- 引入“空态/加载态/错误态”统一组件。
- 引入“批量操作条”规范（选中后浮出）。
- 为表单增加统一字段栅格（2列/3列自适应）。
- 增加“页面级副标题 + 面包屑”规范。
