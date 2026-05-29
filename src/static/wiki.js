// 在全局作用域中定义 tooltip 变量
const tooltip = document.getElementById('cellTooltip');

// 标签页切换
document.querySelectorAll('.tab').forEach(tab => {
    tab.addEventListener('click', function() {
        // 移除所有标签的active类
        document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
        // 为当前标签添加active类
        this.classList.add('active');

        // 隐藏所有内容
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.remove('active');
        });

        // 显示当前标签对应的内容
        const tabId = this.getAttribute('data-tab');
        document.getElementById(tabId).classList.add('active');

        // 如果切换到wiki标签，默认点击第一个文档
        if (tabId === 'wiki') {
            setTimeout(() => {
                const firstDocument = document.querySelector('.wiki-document-item');
                if (firstDocument) {
                    firstDocument.click();
                }
            }, 100);
        }
    });
});

// 表格操作
document.getElementById('addRowBtn').addEventListener('click', function() {
    const table = document.getElementById('projectTable').getElementsByTagName('tbody')[0];
    const newRow = table.insertRow();

    newRow.innerHTML = `
        <td><input type="checkbox"></td>
        <td contenteditable="true"></td>
        <td contenteditable="true"></td>
        <td contenteditable="true"></td>
        <td contenteditable="true"></td>
        <td contenteditable="true"></td>
        <td contenteditable="true"></td>
        <td contenteditable="true"></td>
        <td contenteditable="true"></td>
        <td contenteditable="true"></td>
        <td contenteditable="true"></td>
        <td contenteditable="true"></td>
        <td contenteditable="true"></td>
        <td>
            <div class="progress-bar">
                <div class="progress" style="width: 0%;"></div>
            </div>
        </td>
    `;
    // 初始化新行的可编辑单元格
    initializeEditableCells();
});

document.getElementById('saveTableBtn').addEventListener('click', function() {
    const table = document.getElementById('projectTable');
    const rows = table.getElementsByTagName('tbody')[0].getElementsByTagName('tr');

    const projects = [];
    for (let i = 0; i < rows.length; i++) {
        const cells = rows[i].getElementsByTagName('td');
        const progressElement = cells[7].querySelector('.progress');

        // 检查进度条元素是否存在
        const progressWidth = progressElement ? parseInt(progressElement.style.width) || 0 : 0;

        const project = {
            name: cells[1].innerText,
            client: cells[2].innerText,
            startDate: cells[3].innerText,
            sfbh: cells[4].innerText,
            endDate: cells[5].innerText,
            status: cells[6].innerText,
            responsible: cells[7].innerText,
            progress: cells[8].innerText,
            rpaqd: cells[9].innerText,
            appid: cells[10].innerText,
            cpmy: cells[11].innerText,
            pzsj: cells[12].innerText
        };
        projects.push(project);
    }

    fetch('/add_list', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ projects }),
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert('表格数据已保存！');
            fetchProjects();
        } else {
            alert('保存失败！');
        }
    });
});

// 分页相关变量
let currentPage = 1;
const itemsPerPage = 10;
let totalPages = 1;
let allProjects = [];

// 获取项目表格数据
// 获取项目表格数据并处理分页
function fetchProjects() {
    fetch('/get_list')
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok');
            }
            return response.json();
        })
        .then(data => {
            console.log('Received data:', data);
            if (data.success) {
                let projects = data.projects;
                if (typeof projects === 'string') {
                    try {
                        projects = JSON.parse(projects);
                        console.log('Parsed projects from string:', projects);
                    } catch (e) {
                        console.error('Failed to parse projects string:', e);
                        throw e;
                    }
                }

                allProjects = projects;
                totalPages = Math.ceil(allProjects.length / itemsPerPage);
                currentPage = 1;

                renderProjects(currentPage);
                updatePaginationControls();
            } else {
                console.error('Failed to fetch projects:', data);
                alert('获取项目列表失败！');
            }
        })
        .catch(error => {
            console.error('Error fetching projects:', error);
            alert('获取项目列表失败，请稍后再试。');
        });
}



// 渲染指定页的项目
function renderProjects(page) {
    const tableBody = document.getElementById('projectTable').getElementsByTagName('tbody')[0];
    tableBody.innerHTML = '';

    const startIndex = (page - 1) * itemsPerPage;
    const endIndex = Math.min(startIndex + itemsPerPage, allProjects.length);

    for (let i = startIndex; i < endIndex; i++) {
        const project = allProjects[i];
        const row = tableBody.insertRow();
        row.innerHTML = `
            <td><input type="checkbox"></td>
            <td data-full-text="${project.name}">${project.name}</td>
            <td data-full-text="${project.client}">${project.client}</td>
            <td data-full-text="${project.startDate}">${project.startDate}</td>
            <td data-full-text="${project.sfbh}">${project.sfbh}</td>
            <td data-full-text="${project.endDate}">${project.endDate}</td>
            <td data-full-text="${project.status}">${project.status}</td>
            <td data-full-text="${project.responsible}">${project.responsible}</td>
            <td data-full-text="${project.progress}">${project.progress}</td>
            <td data-full-text="${project.rpaqd}">${project.rpaqd}</td>
            <td data-full-text="${project.appid}">${project.appid}</td>
            <td data-full-text="${project.cpmy}">${project.cpmy}</td>
            <td data-full-text="${project.pzsj}">${project.pzsj}</td>
        `;
        /// 为每个单元格添加鼠标悬停事件监听器
        const cells = row.querySelectorAll('td:not(:first-child)'); // 排除第一个单元格（复选框）
        cells.forEach(cell => {
            cell.addEventListener('mouseenter', function() {
                const fullText = this.getAttribute('data-full-text');
                tooltip.textContent = fullText;
                tooltip.style.left = `${this.getBoundingClientRect().left}px`;
                tooltip.style.top = `${this.getBoundingClientRect().bottom + 5}px`;
                tooltip.style.display = 'block';
            });

            cell.addEventListener('mouseleave', function() {
                tooltip.style.display = 'none';
            });
        });
    }

    // 更新页码信息
    document.getElementById('currentPageInfo').textContent = `第 ${page} 页，共 ${totalPages} 页`;
}

// 确保所有内容可编辑的单元格都已正确初始化
function initializeEditableCells() {
    document.querySelectorAll('#projectTable td[contenteditable="true"]').forEach(cell => {
        // 强制更新单元格内容，以确保其正确显示
        cell.textContent = cell.textContent;
    });
}





// 更新翻页控件状态
function updatePaginationControls() {
    document.getElementById('prevPageBtn').disabled = currentPage <= 1;
    document.getElementById('nextPageBtn').disabled = currentPage >= totalPages;

    // 隐藏或显示翻页控件
    const paginationContainer = document.querySelector('.pagination-container');
    paginationContainer.style.display = totalPages > 1 ? 'block' : 'none';
}

// 上一页按钮点击事件
document.getElementById('prevPageBtn').addEventListener('click', function() {
    if (currentPage > 1) {
        currentPage--;
        renderProjects(currentPage);
        updatePaginationControls();
    }
});

// 下一页按钮点击事件
document.getElementById('nextPageBtn').addEventListener('click', function() {
    if (currentPage < totalPages) {
        currentPage++;
        renderProjects(currentPage);
        updatePaginationControls();
    }
});

// 页面加载时获取项目表格数据
window.addEventListener('load', fetchProjects);

// 获取文档列表
function fetchDocuments() {
    fetch('/get_documents', { // 假设这是获取文档列表的接口
        method: 'GET'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            const documentsList = document.querySelector('.wiki-documents-list');
            documentsList.innerHTML = ''; // 清空列表

            data.documents.forEach(doc => {
                const documentItem = document.createElement('div');
                documentItem.className = 'wiki-document-item';
                documentItem.dataset.id = doc.id; // 存储文档 ID
                documentItem.innerHTML = `
                    <div class="wiki-document-title">${doc.title}</div>
                    <div class="wiki-document-date">最后编辑: ${new Date(doc.lastEdited).toISOString().split('T')[0]}</div>
                `;

                documentItem.addEventListener('click', function() {
                    // 切换活跃文档
                    document.querySelectorAll('.wiki-document-item').forEach(item => item.classList.remove('active'));
                    this.classList.add('active');

                    // 更新编辑器内容
                    const editor = document.querySelector('.wiki-editor');
                    editor.innerHTML = doc.content;
                    editor.contentEditable = 'false'; // 默认为阅读模式

                    // 更新编辑器标题
                    document.querySelector('.wiki-editor-title').textContent = doc.title;
                    document.querySelector('.wiki-editor-title').contentEditable = 'false'; // 默认为阅读模式

                    // 隐藏工具栏
                    document.querySelector('.wiki-editor-toolbar').style.display = 'none';
                });

                documentsList.appendChild(documentItem);
            });
        } else {
            alert('获取文档列表失败！');
        }
    })
    .catch(error => {
        console.error('Error fetching documents:', error);
        alert('获取文档列表失败，请稍后再试。');
    });
}

// 页面加载时获取文档列表
window.addEventListener('load', fetchDocuments);

function generateUniqueId() {
    return Date.now().toString(36) + Math.random().toString(36).substr(2); // 生成一个简单的时间戳+随机数ID
}

// 创建新文档
document.getElementById('newDocBtn').addEventListener('click', function() {
    const currentDate = new Date().toISOString(); // 定义currentDate并赋值为当前日期的ISO格式
    const docId = generateUniqueId(); // 生成新文档的 ID
    fetch('/add_word', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            id: docId, // 添加id字段
            title: '新文档',
            content: '<h1>新文档</h1><p>这里是新文档的内容，您可以在这里开始编辑...</p>',
            lastEdited: currentDate
        }),
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // 添加新文档到文档列表
            const documentsList = document.querySelector('.wiki-documents-list');
            const newDocument = document.createElement('div');
            newDocument.className = 'wiki-document-item active';
            newDocument.dataset.id = data.document.id; // 存储文档 ID
            newDocument.innerHTML = `
                <div class="wiki-document-title">${data.document.title}</div>
                <div class="wiki-document-date">最后编辑: ${new Date(data.document.lastEdited).toISOString().split('T')[0]}</div>
            `;

            // 更新编辑器内容
            const editor = document.querySelector('.wiki-editor');
            editor.innerHTML = data.document.content;
            editor.contentEditable = 'true'; // 进入编辑模式

            // 显示工具栏
            document.querySelector('.wiki-editor-toolbar').style.display = 'flex';

            // 更新编辑器标题
            const editorTitle = document.querySelector('.wiki-editor-title');
            editorTitle.textContent = data.document.title;
            editorTitle.contentEditable = 'true'; // 进入编辑模式


            // 添加点击事件
            newDocument.addEventListener('click', function() {
                // 切换活跃文档
                document.querySelectorAll('.wiki-document-item').forEach(item => item.classList.remove('active'));
                this.classList.add('active');

                // 更新编辑器内容
                editor.innerHTML = data.document.content;
                editor.contentEditable = 'true'; // 进入编辑模式

            });

            // 添加到文档列表
            documentsList.appendChild(newDocument);
            // 如果有其他文档，移除它们的 active 类
            document.querySelectorAll('.wiki-document-item').forEach(item => {
                if (item !== newDocument) {
                    item.classList.remove('active');
                }
            });
        }
    });
});

// 编辑模式切换按钮
let isEditMode = false; // 新增一个变量来跟踪编辑模式状态
document.getElementById('editModeBtn').addEventListener('click', function() {
    const editor = document.querySelector('.wiki-editor');
    const toolbar = document.querySelector('.wiki-editor-toolbar');
    const editorTitle = document.querySelector('.wiki-editor-title');

    if (!isEditMode) { // 进入编辑模式
        editor.contentEditable = 'true';
        editorTitle.contentEditable = 'true';
        toolbar.style.display = 'flex';
        this.innerHTML = '<i class="fas fa-eye"></i> 阅读';
        isEditMode = true;
    } else { // 退出编辑模式
        editor.contentEditable = 'false';
        editorTitle.contentEditable = 'false';
        toolbar.style.display = 'none';
        this.innerHTML = '<i class="fas fa-edit"></i> 编辑';
        isEditMode = false;
    }
});

document.getElementById('saveDocBtn').addEventListener('click', function() {
    const title = document.querySelector('.wiki-editor-title').textContent;
    const content = document.querySelector('.wiki-editor').innerHTML;

    // 假设当前活跃文档的ID是1，实际应用中需要根据实际情况获取
    const activeItem = document.querySelector('.wiki-document-item.active');
    if (!activeItem) {
        alert('请先选择一个文档');
        return;
    }
    const documentId = activeItem.dataset.id; // 从 dataset 中获取文档 ID
    const currentDate = new Date().toISOString(); // 定义 currentDate 并赋值为当前日期的 ISO 格式

    // 判断是修改还是新增文档
    let url, method;
    if (documentId) { // 如果有文档 ID，则是修改操作
        url = `/api/document/${documentId}`;
        method = 'PUT';
    } else { // 没有文档 ID，则是新增操作
        url = '/add_word';
        method = 'POST';
        documentId = generateUniqueId(); // 生成新文档的 ID
    }


    fetch(url, {
        method: method,
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            id: documentId, // 传递文档 ID
            title: title,
            content: content,
            lastEdited: currentDate
        }),
    })

    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert('文档已保存！');
            // 更新文档列表中的标题和日期
            activeItem.querySelector('.wiki-document-title').textContent = title;
            activeItem.querySelector('.wiki-document-date').textContent = `最后编辑: ${new Date().toISOString().split('T')[0]}`;

            // 保存后自动进入阅读模式
            document.querySelector('.wiki-editor').contentEditable = 'false';
            document.querySelector('.wiki-editor-title').contentEditable = 'false';
            document.querySelector('.wiki-editor-toolbar').style.display = 'none';
            document.getElementById('editModeBtn').innerHTML = '<i class="fas fa-edit"></i> 编辑';
            isEditMode = false;

            // 自动获取最新的文档列表并刷新页面
            fetchDocuments(); // 这行代码会获取并更新文档列表
        } else {
            alert('保存失败！');
        }
    });
});

// 文档列表点击事件
function bindDocumentClickEvent(documentItem) {
    documentItem.addEventListener('click', function() {
        // 移除所有active类
        document.querySelectorAll('.wiki-document-item').forEach(item => {
            item.classList.remove('active');
        });

        // 为当前文档添加active类
        this.classList.add('active');

        // 更新编辑器标题
        const title = this.querySelector('.wiki-document-title').textContent;
        document.querySelector('.wiki-editor-title').textContent = title;
        document.querySelector('.wiki-editor-title').contentEditable = 'false'; // 默认为阅读模式

        // 获取选中文本并隐藏工具栏
        const editor = document.querySelector('.wiki-editor');
        editor.contentEditable = 'false'; // 默认为阅读模式
        document.querySelector('.wiki-editor-toolbar').style.display = 'none';
        isEditMode = false; // 退出编辑模式
        document.getElementById('editModeBtn').innerHTML = '<i class="fas fa-edit"></i> 编辑'; // 更新按钮文本
    });
}

// 为所有现有文档绑定点击事件
document.querySelectorAll('.wiki-document-item').forEach(item => {
    bindDocumentClickEvent(item);
});

// 工具栏功能
document.querySelectorAll('.wiki-editor-toolbar button').forEach(button => {
    button.addEventListener('click', function() {
        const editor = document.querySelector('.wiki-editor');
        if (!editor.contentEditable || editor.contentEditable !== 'true') return;

        const command = this.getAttribute('data-command');
        if (!command) return;

        const value = this.getAttribute('data-value') || null;

        // 执行富文本命令
        document.execCommand(command, false, value);

        // 切换活动状态
        this.classList.toggle('active');
    });
});

// 为工具栏按钮添加 data-command 和 data-value 属性
document.querySelectorAll('.wiki-editor-toolbar button').forEach(button => {
    const iconClass = button.querySelector('i').classList[1];
    switch(iconClass) {
        case 'fa-bold':
            button.setAttribute('data-command', 'bold');
            break;
        case 'fa-italic':
            button.setAttribute('data-command', 'italic');
            break;
        case 'fa-underline':
            button.setAttribute('data-command', 'underline');
            break;
        case 'fa-list-ul':
            button.setAttribute('data-command', 'insertUnorderedList');
            break;
        case 'fa-list-ol':
            button.setAttribute('data-command', 'insertOrderedList');
            break;
        case 'fa-align-left':
            button.setAttribute('data-command', 'justifyLeft');
            break;
        case 'fa-align-center':
            button.setAttribute('data-command', 'justifyCenter');
            break;
        case 'fa-align-right':
            button.setAttribute('data-command', 'justifyRight');
            break;
        case 'fa-align-justify':
            button.setAttribute('data-command', 'justifyFull');
            break;
        case 'fa-heading':
            button.setAttribute('data-command', 'formatBlock');
            button.setAttribute('data-value', '<h2>');
            break;
        case 'fa-link':
            button.setAttribute('data-command', 'createLink');
            break;
        case 'fa-image':
            button.setAttribute('data-command', 'insertImage');
            break;
    }
});

// 监听编辑器的选中事件
document.querySelector('.wiki-editor').addEventListener('mouseup', function() {
    const selection = window.getSelection();
    const toolbar = document.querySelector('.wiki-editor-toolbar');

    // 获取编辑器的可编辑状态
    const isEditable = document.querySelector('.wiki-editor').contentEditable === 'true';

    if (isEditable) {
        toolbar.style.display = 'flex';
    } else {
        toolbar.style.display = 'none';
    }
});

// 表格复选框操作
document.addEventListener('change', function(e) {
    if (e.target.tagName === 'INPUT' && e.target.type === 'checkbox') {
        const isChecked = e.target.checked;

        // 获取删除按钮
        const deleteButton = document.querySelector('.table-actions .btn-default:nth-child(1)');

        // 这里可以添加批量操作逻辑
        if (isChecked) {
            // 显示删除按钮
            if (deleteButton) deleteButton.style.display = 'block';
        } else {
            // 检查是否还有其他选中的复选框
            const checkedBoxes = document.querySelectorAll('input[type="checkbox"]:checked');
            if (checkedBoxes.length === 0 && deleteButton) {
                deleteButton.style.display = 'none';
            }
        }
    }
});

// 为删除按钮添加点击事件监听器
document.addEventListener('DOMContentLoaded', function() {
    // 确保DOM完全加载
    setTimeout(function() {
        // 获取批量删除按钮
        const deleteButton = document.querySelector('.wiki-actions .btn-default:nth-child(2)');
        // 检查是否成功获取按钮
        if (deleteButton) {
            deleteButton.addEventListener('click', function() {
                console.log('批量删除按钮被点击');

                const table = document.getElementById('projectTable');
                const tbody = table.getElementsByTagName('tbody')[0];
                const rows = tbody.getElementsByTagName('tr');

                let rowDeleted = false; // 标记是否有行被删除

                for (let i = rows.length - 1; i >= 0; i--) {
                    const row = rows[i];
                    const checkbox = row.getElementsByTagName('input')[0];
                    if (checkbox && checkbox.checked) {
                        tbody.deleteRow(i);
                        rowDeleted = true;
                    }
                }

                if (rowDeleted) {
                    console.log('成功删除选中的行');
                    alert('成功删除选中的行');
                } else {
                    console.log('未选中任何行进行删除');
                    alert('请至少选中一行进行删除');
                }
            });
        } else {
            console.error('无法找到批量删除按钮');
        }
    }, 100); // 延迟执行以确保DOM完全加载
});
// 从后端获取数据
function fetchData() {
    // 替换为你的实际接口URL
    const url = '/get_count';

    return fetch(url)
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok');
            }
            return response.json();
        })
        .catch(error => {
            console.error('获取数据失败:', error);
            throw error;
        });
}

// 更新统计数据
function updateStats() {
    fetchData().then(data => {
        document.getElementById('bug-count').textContent = data.bugCount !== undefined ? data.bugCount : '获取失败';
        document.getElementById('case-count').textContent = data.caseCount !== undefined ? data.caseCount : '获取失败';
        document.getElementById('release-count').textContent = data.releaseCount !== undefined ? data.releaseCount : '获取失败';
    }).catch(error => {
        document.getElementById('bug-count').textContent = '获取失败';
        document.getElementById('case-count').textContent = '获取失败';
        document.getElementById('release-count').textContent = '获取失败';
    });
}

// 页面加载完成后执行
document.addEventListener('DOMContentLoaded', () => {
    updateStats();
});