(function () {
    if (window.__UNIFIED_SYSTEM_INIT__) {
        return;
    }
    window.__UNIFIED_SYSTEM_INIT__ = true;

    var activeRequestCount = 0;

    var PAGE_TITLE_MAP = {
        'index.html': '测试管理工作台',
        'tongyong.html': '概览看板',
        'qianshou.html': '挡板配置',
        'qianshou-bk.html': '挡板配置',
        'shouzhan.html': '挡板配置（SZ）',
        'ziyan.html': '挡板配置（ZY）',
        'test.html': '挡板配置（SZ）',
        'qlyh.html': '挡板配置（齐鲁）',
        'rpays_zhejiang.html': '挡板配置（RPAYS 浙江）',
        'rpays_jiangsu.html': '挡板配置（RPAYS 江苏）',
        'rpa_qxy.html': '挡板配置（QXY）',
        'ysrpa_auth.html': '挡板配置（银税 RPA）',

        'anli.html': '测试案例管理',
        'anlilist.html': '测试案例列表',
        'anliup.html': '测试案例上传',
        'anlihebing.html': '测试案例仓库',
        'online_cases.html': '在线案例',
        'xmind.html': '测试案例执行',

        'bug.html': 'BUG 管理',
        'bug-bk.html': 'BUG 管理',
        'bank.html': '银行登记',
        'banben.html': '版本管理',
        'xuqiu.html': '需求管理',
        'testjihua.html': '测试计划',

        'robot.html': '自动化测试',
        'phone.html': '多窗口测试',
        'data_file.html': '数据文件管理',
        'sendkafka.html': '测试工具',
        'jiancha.html': '结果检查',

        'wiki.html': 'Wiki 文档中心',
        'ai.html': 'AI 客服',
        'deepseek.html': 'AI 测试案例生成',
        'deepseek-bk.html': 'AI 测试案例生成',
        'deepseek-bid.html': 'AI 测试案例生成',
        'ab_compare_page.html': 'AI 智能比对'
    };

    var PAGE_CONTEXT_MAP = {
        'index.html': 'Unified navigation and workspace shell',
        'xmind.html': 'Execution tracking and result evidence',
        'anlihebing.html': 'Case repository and upload orchestration',
        'bug.html': 'Defect lifecycle and closure management',
        'xuqiu.html': 'Requirement flow and attachment collaboration',
        'testjihua.html': 'Plan orchestration and progress control',
        'wiki.html': 'Knowledge base and documentation collaboration',
        'bank.html': 'Bank project registration and management',
        'banben.html': 'Version management and release tracking',
        'phone.html': 'Multi-window testing and debugging',
        'robot.html': 'Automation scenario execution and log traceability',
        'data_file.html': 'Upload and manage mock data files',
        'sendkafka.html': 'Kafka message testing utilities',
        'jiancha.html': 'Result verification and inspection'
    };

    var PAGE_EMPTY_HINT_MAP = {
        'index.html': 'No records to display yet',
        'xmind.html': 'Select a project to start execution',
        'anlihebing.html': 'No case files yet, upload one to start',
        'bug.html': 'No bug records yet, add or import first',
        'xuqiu.html': 'No requirement cards yet, create one first',
        'testjihua.html': 'No test plans yet, create one first',
        'wiki.html': 'No documents yet, create one first'
    };

    function ready(handler) {
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', handler, { once: true });
        } else {
            handler();
        }
    }

    function getUrlLeaf(input) {
        if (!input) {
            return '';
        }
        try {
            var parsed = new URL(input, window.location.href);
            var parts = (parsed.pathname || '').split('/');
            return (parts[parts.length - 1] || '').toLowerCase();
        } catch (e) {
            return String(input).split('?')[0].split('#')[0].split('/').pop().toLowerCase();
        }
    }
    function isAiModuleSurface() {
        var leaf = getUrlLeaf(window.location.href);
        var path = '';
        var search = '';
        try {
            path = (window.location.pathname || '').toLowerCase();
            search = (window.location.search || '').toLowerCase();
        } catch (e) {}

        if (leaf === 'ai.html' || leaf === 'deepseek.html' || leaf === 'deepseek-bk.html') {
            return true;
        }
        if (path.indexOf('/ab-compare') !== -1) {
            return true;
        }
        if (search.indexOf('embed=1') !== -1 && (leaf === 'ai.html' || leaf === 'deepseek.html' || path.indexOf('/ab-compare') !== -1)) {
            return true;
        }
        return false;
    }

    function applyPageIdentity() {
        if (!document.body) {
            return '';
        }

        var leaf = getUrlLeaf(window.location.href);
        if (!leaf) {
            return '';
        }

        var pageName = leaf.replace(/\.html$/i, '') || 'page';
        document.body.dataset.sysPageLeaf = leaf;
        document.body.classList.add('sys-page-' + pageName);
        return leaf;
    }

    function ensureBusyMask() {
        if (!document.body) {
            return null;
        }
        var mask = document.querySelector('.sys-busy-mask');
        if (mask) {
            return mask;
        }

        mask = document.createElement('div');
        mask.className = 'sys-busy-mask';

        var spinner = document.createElement('span');
        spinner.className = 'sys-busy-spinner';
        spinner.setAttribute('aria-hidden', 'true');

        var textNode = document.createElement('span');
        textNode.className = 'sys-busy-text';
        textNode.textContent = 'Loading...';

        mask.appendChild(spinner);
        mask.appendChild(textNode);
        document.body.appendChild(mask);
        return mask;
    }

    function setBusy(delta) {
        activeRequestCount += delta;
        if (activeRequestCount < 0) {
            activeRequestCount = 0;
        }
        if (!document.body) {
            return;
        }

        var mask = ensureBusyMask();

        if (activeRequestCount > 0) {
            document.body.classList.add('sys-busy');
            if (mask) {
                mask.classList.add('visible');
            }
        } else {
            document.body.classList.remove('sys-busy');
            if (mask) {
                mask.classList.remove('visible');
            }
        }
    }

    function patchFetch() {

        if (!window.fetch || window.__UNIFIED_FETCH_PATCHED__) {
            return;
        }
        window.__UNIFIED_FETCH_PATCHED__ = true;

        var rawFetch = window.fetch.bind(window);
        window.fetch = function () {
            setBusy(1);
            return rawFetch.apply(null, arguments).finally(function () {
                setBusy(-1);
            });
        };
    }

    function patchXhr() {
        if (!window.XMLHttpRequest || window.__UNIFIED_XHR_PATCHED__) {
            return;
        }
        window.__UNIFIED_XHR_PATCHED__ = true;

        var rawOpen = XMLHttpRequest.prototype.open;
        var rawSend = XMLHttpRequest.prototype.send;

        XMLHttpRequest.prototype.open = function () {
            this.__sysTracked = true;
            return rawOpen.apply(this, arguments);
        };

        XMLHttpRequest.prototype.send = function () {
            if (this.__sysTracked) {
                setBusy(1);
                this.addEventListener('loadend', function () {
                    setBusy(-1);
                }, { once: true });
            }
            return rawSend.apply(this, arguments);
        };
    }

    function ensureToastWrap() {
        var wrap = document.querySelector('.sys-toast-wrap');
        if (wrap) {
            return wrap;
        }
        wrap = document.createElement('div');
        wrap.className = 'sys-toast-wrap';
        document.body.appendChild(wrap);
        return wrap;
    }

    function normalizeToastType(type) {
        var text = String(type || 'info').toLowerCase();
        if (/error|fail|danger/.test(text)) {
            return 'error';
        }
        if (/warn|warning|notice/.test(text)) {
            return 'warning';
        }
        if (/success|ok|done|pass/.test(text)) {
            return 'success';
        }
        return 'info';
    }

    function toast(message, type, timeout) {
        if (!document.body) {
            return;
        }
        var wrap = ensureToastWrap();
        var item = document.createElement('div');
        item.className = 'sys-toast ' + normalizeToastType(type);
        item.textContent = message == null ? '' : String(message);
        wrap.appendChild(item);

        var delay = typeof timeout === 'number' ? timeout : 2200;
        setTimeout(function () {
            item.remove();
            if (!wrap.children.length) {
                wrap.remove();
            }
        }, Math.max(1200, delay));
    }

    function ensureConfirmShell() {
        var shell = document.getElementById('sysConfirmShell');
        if (shell) {
            return shell;
        }
        if (!document.body) {
            return null;
        }
        shell = document.createElement('div');
        shell.id = 'sysConfirmShell';
        shell.className = 'sys-confirm-shell';
        shell.innerHTML = '' +
            '<div class="sys-confirm-card" role="dialog" aria-modal="true" aria-labelledby="sysConfirmTitle">' +
            '  <div id="sysConfirmTitle" class="sys-confirm-title">确认操作</div>' +
            '  <div id="sysConfirmContent" class="sys-confirm-content"></div>' +
            '  <div class="sys-confirm-actions">' +
            '    <button type="button" class="sys-btn" data-role="cancel">取消</button>' +
            '    <button type="button" class="sys-btn sys-btn-primary" data-role="ok">确定</button>' +
            '  </div>' +
            '</div>';
        document.body.appendChild(shell);
        return shell;
    }

    function confirmDialog(message, options) {
        var shell = ensureConfirmShell();
        if (!shell) {
            return Promise.resolve(false);
        }
        var opts = options || {};
        var title = shell.querySelector('#sysConfirmTitle');
        var content = shell.querySelector('#sysConfirmContent');
        var okBtn = shell.querySelector('[data-role="ok"]');
        var cancelBtn = shell.querySelector('[data-role="cancel"]');

        if (title) {
            title.textContent = opts.title || '确认操作';
        }
        if (content) {
            content.textContent = message == null ? '' : String(message);
        }
        if (okBtn) {
            okBtn.textContent = opts.okText || '确定';
        }
        if (cancelBtn) {
            cancelBtn.textContent = opts.cancelText || '取消';
        }

        shell.classList.add('open');

        return new Promise(function (resolve) {
            var done = false;

            function close(result) {
                if (done) {
                    return;
                }
                done = true;
                shell.classList.remove('open');
                shell.onclick = null;
                if (okBtn) {
                    okBtn.onclick = null;
                }
                if (cancelBtn) {
                    cancelBtn.onclick = null;
                }
                document.removeEventListener('keydown', onKeydown);
                resolve(!!result);
            }

            function onKeydown(event) {
                if (event && event.key === 'Escape') {
                    close(false);
                }
            }

            if (okBtn) {
                okBtn.onclick = function () { close(true); };
            }
            if (cancelBtn) {
                cancelBtn.onclick = function () { close(false); };
            }
            shell.onclick = function (event) {
                if (event.target === shell) {
                    close(false);
                }
            };

            document.addEventListener('keydown', onKeydown);
        });
    }

    function bridgeLegacyNotifications() {
        if (document.body) {
            document.body.classList.add('sys-toast-bridge');
        }

        if (typeof window.alert === 'function' && !window.alert.__SYS_TOAST_BRIDGED__) {
            var rawAlert = window.alert;
            var patchedAlert = function (message) {
                toast(message, 'info', 2200);
            };
            patchedAlert.__SYS_TOAST_BRIDGED__ = true;
            patchedAlert.__SYS_TOAST_ORIGINAL__ = rawAlert;
            window.alert = patchedAlert;
        }

        ['showMessage', 'showToast', 'showNotification', 'notify'].forEach(function (name) {
            var legacy = window[name];
            if (typeof legacy !== 'function' || legacy.__SYS_TOAST_BRIDGED__) {
                return;
            }
            var patched = function (message, type, timeout) {
                toast(message, type, timeout);
            };
            patched.__SYS_TOAST_BRIDGED__ = true;
            patched.__SYS_TOAST_ORIGINAL__ = legacy;
            window[name] = patched;
        });
    }

    function classifyPageType() {
        if (!document.body) {
            return;
        }

        if (isAiModuleSurface()) {
            document.body.classList.add('sys-ai-surface');
            return;
        }
        var hasSidebarShell = !!(document.querySelector('.sidebar') && document.querySelector('#menuNav'));
        if (hasSidebarShell) {
            document.body.classList.add('sys-shell-page');
            return;
        }

        document.body.classList.add('sys-admin-page');
    }

    function ensureHeader() {
        var header = document.querySelector('body > header, body > .header, header');
        if (!header) {
            header = document.createElement('header');
            var title = document.createElement('h1');
            title.textContent = (document.title || '管理页面').split('|')[0].trim();
            header.appendChild(title);
            document.body.insertBefore(header, document.body.firstChild);
        }

        header.classList.add('sys-page-header');

        var heading = header.querySelector('h1, h2');
        if (!heading) {
            heading = document.createElement('h1');
            heading.textContent = (document.title || '管理页面').split('|')[0].trim();
            header.prepend(heading);
        }

        if (!heading.classList.contains('sys-page-title')) {
            heading.classList.add('sys-page-title');
        }

        if (header.querySelector('.actions')) {
            header.querySelector('.actions').classList.add('sys-page-actions');
        }
        if (header.querySelector('.header-actions')) {
            header.querySelector('.header-actions').classList.add('sys-page-actions');
        }

        return header;
    }

    function ensureMainContainer(header) {
        var main = document.querySelector('body > main, body > .main, body > .content-area, body > .container, main, .main, .content-area, .container');

        if (!main) {
            main = document.createElement('main');
            var nodesToMove = [];
            Array.prototype.forEach.call(document.body.children, function (node) {
                if (node === header) {
                    return;
                }
                var tag = (node.tagName || '').toLowerCase();
                if (tag === 'script' || tag === 'style' || tag === 'link') {
                    return;
                }
                if (node.classList && (node.classList.contains('sys-toast-wrap') || node.classList.contains('sys-fab-top'))) {
                    return;
                }
                nodesToMove.push(node);
            });
            nodesToMove.forEach(function (node) {
                main.appendChild(node);
            });
            document.body.insertBefore(main, document.body.querySelector('script') || null);
        }

        main.classList.add('sys-page-main');
        return main;
    }

    function enhanceSurfaceClasses() {
        var selectors = [
            '.glass-card', '.scene-card', '.plan-list', '.plan-form', '.project-list', '.tree-panel',
            '.test-detail-panel', '.content-panel', '.stats-panel', '.panel', '.card', '.left-panel',
            '.right-panel', '.form-section', '.list-section', '.result-section', '.table-container',
            '.table-card', '.module-card', '.list-header', '.table-wrapper'
        ];

        document.querySelectorAll(selectors.join(',')).forEach(function (el) {
            el.classList.add('sys-surface');
        });
    }

    function normalizeAdminLayout() {
        if (!document.body || !document.body.classList.contains('sys-admin-page')) {
            return;
        }

        var header = ensureHeader();
        ensureMainContainer(header);
        enhanceSurfaceClasses();
    }

    function standardizePageHeading() {
        if (!document.body || !document.body.classList.contains('sys-admin-page')) {
            return;
        }

        var leaf = getUrlLeaf(window.location.href);
        var title = PAGE_TITLE_MAP[leaf];
        if (!title) {
            return;
        }

        var heading = document.querySelector('.sys-page-header h1, .sys-page-header h2, header h1, .header h1');
        if (heading) {
            heading.textContent = title;
            heading.classList.add('sys-page-title');
        }

        document.title = title + ' · 测试管理平台';
    }

    function applyPageContextTag() {
        return;
    }

    function shouldSkipButton(el) {
        if (!el) {
            return true;
        }
        var cls = (el.className || '').toLowerCase();
        if (cls.indexOf('tab-close') >= 0 || cls.indexOf('collapse-btn') >= 0 || cls.indexOf('close-user-info') >= 0 || cls.indexOf('entry-summary') >= 0 || cls.indexOf(' mind-node-') >= 0 || cls.indexOf(' node-action-') >= 0 || cls.indexOf(' tab ') >= 0 || cls.indexOf('tab ') === 0 || cls.indexOf(' tab') === cls.length - 4) {
            return true;
        }
        if (el.closest('.tabs-container') || el.closest('.wiki-editor-toolbar')) {
            return true;
        }
        return false;
    }

    function detectButtonVariant(el) {
        var text = ((el.textContent || '') + ' ' + (el.className || '') + ' ' + (el.id || '')).toLowerCase();
        if (/delete|remove|danger|logout|close|cancel|关闭|删除|移除|退出/.test(text)) {
            if (/cancel|关闭/.test(text)) {
                return 'secondary';
            }
            return 'danger';
        }
        if (/secondary|reset|back|previous|prev|上一页|返回|重置|取消/.test(text)) {
            return 'secondary';
        }
        if (/success/.test(text)) {
            return 'success';
        }
        if (/primary|submit|save|add|new|create|import|export|search|query|execute|go|login|next|confirm|下载|导入|导出|查询|搜索|新增|创建|保存|确定|执行|登录|下一页/.test(text)) {
            return 'primary';
        }
        return 'secondary';
    }

    function setButtonVariant(target, variant, scope) {
        if (!target || !variant) {
            return;
        }

        var root = scope || document;
        var nodes = [];
        if (typeof target === 'string') {
            nodes = root.querySelectorAll(target);
        } else if (target instanceof Element) {
            nodes = [target];
        } else if (target.length) {
            nodes = target;
        }

        Array.prototype.forEach.call(nodes, function (el) {
            if (!el || shouldSkipButton(el)) {
                return;
            }
            el.dataset.sysBtnVariant = variant;
            el.classList.add('sys-btn');
            el.classList.remove('sys-btn-primary', 'sys-btn-secondary', 'sys-btn-danger', 'sys-btn-success');
            el.classList.add('sys-btn-' + variant);
        });
    }

    function normalizeButtons(scope) {
        var root = scope || document;
        var nodes = root.querySelectorAll('button, input[type="button"], input[type="submit"], a.btn, a[class*="btn-"]');

        nodes.forEach(function (el) {
            if (shouldSkipButton(el)) {
                return;
            }
            el.classList.add('sys-btn');

            if (!el.dataset.sysBtnVariant) {
                el.dataset.sysBtnVariant = detectButtonVariant(el);
            }

            el.classList.remove('sys-btn-primary', 'sys-btn-secondary', 'sys-btn-danger', 'sys-btn-success');
            el.classList.add('sys-btn-' + el.dataset.sysBtnVariant);

            if (el.closest('.sys-table-toolbar')) {
                el.classList.add('sys-btn-sm');
            }
        });
    }

    function findToolbarCandidates(context) {
        var selectors = [
            '.list-header', '.table-header', '.table-tools', '.table-toolbar', '.toolbar',
            '.search-filter', '.search-box-wrap', '.action-bar', '.filter-bar', '.operation-bar'
        ];
        return context.querySelectorAll(selectors.join(','));
    }

    function splitToolbarGroups(toolbar) {
        if (!toolbar || toolbar.querySelector('.sys-toolbar-left')) {
            return;
        }

        var left = document.createElement('div');
        left.className = 'sys-toolbar-left';

        var right = document.createElement('div');
        right.className = 'sys-toolbar-right';

        var children = Array.prototype.slice.call(toolbar.children);
        children.forEach(function (child) {
            var text = ((child.className || '') + ' ' + (child.id || '') + ' ' + (child.textContent || '')).toLowerCase();
            var hasButton = !!child.querySelector('button, input[type="button"], input[type="submit"], a.btn, a[class*="btn-"]') || child.tagName === 'BUTTON';
            var isSearch = /search|query|filter|筛选|搜索|查询/.test(text) || !!child.querySelector('input, select');

            if (hasButton && !isSearch) {
                right.appendChild(child);
            } else {
                left.appendChild(child);
            }
        });

        toolbar.appendChild(left);
        toolbar.appendChild(right);
    }

    function normalizeTableToolbars() {
        var tables = document.querySelectorAll('table');
        tables.forEach(function (table) {
            table.classList.add('sys-table');

            var card = table.closest('.glass-card, .panel, .card, .sys-surface, section, .main, .sys-page-main') || document;
            var candidates = findToolbarCandidates(card);

            candidates.forEach(function (toolbar) {
                toolbar.classList.add('sys-table-toolbar');
                splitToolbarGroups(toolbar);
            });

            if (!candidates.length) {
                var prev = table.previousElementSibling;
                if (prev && prev.tagName && /div|section|header/i.test(prev.tagName)) {
                    var hasControls = !!prev.querySelector('input, select, button, a.btn, a[class*="btn-"]');
                    if (hasControls) {
                        prev.classList.add('sys-table-toolbar');
                        splitToolbarGroups(prev);
                    }
                }
            }
        });

        document.querySelectorAll('.table-wrapper, .table-container').forEach(function (frame) {
            frame.classList.add('sys-table-frame');
        });

        normalizeButtons(document);
        normalizeStatusBadges(document);
        ensureDataFeedbackStates();
    }

    function detectStatusVariant(rawText) {
        var text = String(rawText || '').replace(/\s+/g, ' ').trim().toLowerCase();
        if (!text || text.length > 18) {
            return '';
        }

        if (/(\u5df2\u901a\u8fc7|\u901a\u8fc7|\u6210\u529f|\u5b8c\u6210|\u5df2\u5b8c\u6210|\u5df2\u89e3\u51b3|\u5173\u95ed|\u5df2\u4e0a\u7ebf|pass|success|done|resolved|closed)/.test(text)) {
            return 'success';
        }
        if (/(\u5931\u8d25|\u672a\u901a\u8fc7|\u963b\u585e|\u9a73\u56de|\u9519\u8bef|fail|error|reject|blocked)/.test(text)) {
            return 'danger';
        }
        if (/(\u5f85\u5904\u7406|\u5f85\u786e\u8ba4|\u5f85\u6267\u884c|\u8fdb\u884c\u4e2d|\u4fee\u590d\u4e2d|\u9a8c\u8bc1\u4e2d|\u6392\u961f|pending|todo|testing|processing|in\s?progress)/.test(text)) {
            return 'warning';
        }
        if (/(\u8349\u7a3f|\u65b0\u5efa|\u5df2\u521b\u5efa|draft|new)/.test(text)) {
            return 'info';
        }
        return '';
    }

    function applyStatusBadge(element, variant, text) {
        if (!element || !variant) {
            return;
        }

        var targetText = String(text || '').replace(/\s+/g, ' ').trim();
        if (!targetText) {
            return;
        }

        var tagName = (element.tagName || '').toLowerCase();
        var isCell = tagName === 'td' || tagName === 'th';
        var hasFormControl = !!element.querySelector('button, a, input, select, textarea');

        if (isCell && !hasFormControl && !element.querySelector('.sys-status')) {
            if (element.children.length === 0) {
                element.textContent = '';
                var chip = document.createElement('span');
                chip.className = 'sys-status sys-status-' + variant;
                chip.textContent = targetText;
                element.appendChild(chip);
                return;
            }
        }

        element.classList.add('sys-status', 'sys-status-' + variant);
    }

    function normalizeStatusBadges(scope) {
        var root = scope || document;
        var selectors = [
            '[class*="status"]', '[id*="status"]', '.tag', '.badge', '.pill',
            '.meta-value', 'td', 'th', '.card-priority'
        ];

        root.querySelectorAll(selectors.join(',')).forEach(function (el) {
            if (!el || el.closest('.sys-editor-toolbar')) {
                return;
            }

            if (el.closest('.status-actions, .tree-actions, .header-actions, .sys-page-actions, .status-badge')) {
                return;
            }

            // 跳过已有 status-badge 子元素的单元格（如 BUG 列表状态列）
            if (el.querySelector && el.querySelector('.status-badge')) {
                return;
            }

            // BUG 表格自行管理状态显示，跳过所有 td/th
            if (el.closest && el.closest('#bugTable')) {
                return;
            }

            var text = (el.getAttribute('data-status') || el.textContent || '').replace(/\s+/g, ' ').trim();
            if (!text || text.length > 18 || /\d+%/.test(text)) {
                return;
            }

            var variant = detectStatusVariant(text);
            if (!variant) {
                return;
            }

            applyStatusBadge(el, variant, text);
        });
    }

    function getDefaultEmptyHint() {
        var leaf = getUrlLeaf(window.location.href);
        return PAGE_EMPTY_HINT_MAP[leaf] || '\u6682\u65e0\u6570\u636e';
    }

    function ensureTableEmptyStates() {
        var hint = getDefaultEmptyHint();
        document.querySelectorAll('table').forEach(function (table) {
            if (table.classList.contains('sys-skip-empty')) {
                return;
            }
            var tbody = table.querySelector('tbody');
            if (!tbody) {
                return;
            }

            var realRows = Array.prototype.filter.call(tbody.querySelectorAll('tr'), function (row) {
                return !row.classList.contains('sys-empty-row');
            });

            var emptyRow = tbody.querySelector('.sys-empty-row');
            if (realRows.length > 0) {
                if (emptyRow) {
                    emptyRow.remove();
                }
                return;
            }

            if (emptyRow) {
                return;
            }

            var colCount = table.querySelectorAll('thead th').length || (table.rows[0] ? table.rows[0].cells.length : 1) || 1;
            emptyRow = document.createElement('tr');
            emptyRow.className = 'sys-empty-row';

            var cell = document.createElement('td');
            cell.colSpan = colCount;

            var block = document.createElement('div');
            block.className = 'sys-empty-block';

            var title = document.createElement('strong');
            title.textContent = '\u6682\u65e0\u53ef\u5c55\u793a\u6570\u636e';

            var desc = document.createElement('span');
            desc.textContent = hint;

            block.appendChild(title);
            block.appendChild(desc);
            cell.appendChild(block);
            emptyRow.appendChild(cell);
            tbody.appendChild(emptyRow);
        });
    }

    function ensureListEmptyStates() {
        var hint = getDefaultEmptyHint();
        var rules = [
            { selector: '#fileList', item: 'li', text: '\u6682\u65e0\u6587\u6863' },
            { selector: '#planList', item: 'li, .plan-item', text: '\u6682\u65e0\u8ba1\u5212' },
            { selector: '.projects-list', item: '.project-item', text: '\u6682\u65e0\u9879\u76ee' },
            { selector: '.cards-container', item: '.card', text: '\u6682\u65e0\u5361\u7247' }
        ];

        rules.forEach(function (rule) {
            document.querySelectorAll(rule.selector).forEach(function (container) {
                if (!container) {
                    return;
                }

                var hasItems = !!container.querySelector(rule.item);
                var placeholder = container.querySelector('.sys-empty-inline');

                if (hasItems) {
                    if (placeholder) {
                        placeholder.remove();
                    }
                    return;
                }

                if (placeholder) {
                    return;
                }

                placeholder = document.createElement('div');
                placeholder.className = 'sys-empty-inline';
                placeholder.textContent = rule.text || hint;
                container.appendChild(placeholder);
            });
        });
    }

    function ensureDataFeedbackStates() {
        ensureTableEmptyStates();
        ensureListEmptyStates();
    }

    function syncShellMenuWithActiveTab() {
        if (!document.body || !document.body.classList.contains('sys-shell-page')) {
            return;
        }

        var activePane = document.querySelector('.tab-pane.active');
        var iframe = activePane ? activePane.querySelector('iframe, .tab-iframe') : null;
        var activeLeaf = iframe ? getUrlLeaf(iframe.getAttribute('src') || iframe.src) : '';

        if (!activeLeaf) {
            return;
        }

        var items = document.querySelectorAll('#menuNav .menu-item[data-href]');
        items.forEach(function (item) {
            var hrefLeaf = getUrlLeaf(item.getAttribute('data-href'));
            var isActive = hrefLeaf && hrefLeaf === activeLeaf;
            item.classList.toggle('active', !!isActive);
            if (isActive) {
                var parentWrap = item.closest('.sub-wrap');
                if (parentWrap) {
                    parentWrap.classList.add('open');
                }
            }
        });
    }

    function normalizeShellLayout() {
        if (!document.body || !document.body.classList.contains('sys-shell-page')) {
            return;
        }

        var main = document.querySelector('.main-content');
        if (main) {
            main.classList.add('sys-shell-main');
        }

        var tabsContent = document.querySelector('#tabsContent, .tabs-content');
        if (tabsContent && !tabsContent.__sysObserved) {
            tabsContent.__sysObserved = true;
            var observer = new MutationObserver(function () {
                syncShellMenuWithActiveTab();
            });
            observer.observe(tabsContent, {
                subtree: true,
                childList: true,
                attributes: true,
                attributeFilter: ['class']
            });
        }

        document.addEventListener('click', function (event) {
            var trigger = event.target.closest('#menuNav .menu-item, .tab, .tab-close');
            if (!trigger) {
                return;
            }
            setTimeout(syncShellMenuWithActiveTab, 16);
        }, true);

        setTimeout(syncShellMenuWithActiveTab, 0);
    }

    function refineIndexPage() {
        setButtonVariant('.login-btn', 'primary');
        setButtonVariant('.logout-btn', 'danger');
        setButtonVariant('.close-user-info, .collapse-btn', 'secondary');
    }

    function refineXmindPage() {
        document.querySelectorAll('.projects-header, .tree-header, .test-detail-header').forEach(function (toolbar) {
            toolbar.classList.add('sys-table-toolbar');
            splitToolbarGroups(toolbar);
        });

        var statsBar = document.querySelector('.stats-bar');
        if (statsBar) {
            statsBar.classList.add('sys-surface');
        }

        setButtonVariant('.tree-actions button', 'secondary');
        setButtonVariant('.status-actions button[onclick*="pass"]', 'success');
        setButtonVariant('.status-actions button[onclick*="fail"]', 'danger');
        setButtonVariant('.status-actions button[onclick*="pending"]', 'secondary');
    }

    function refineBugPage() {
        var listHeader = document.querySelector('.list-header');
        if (listHeader) {
            listHeader.classList.add('sys-table-toolbar');

            var actionWrap = listHeader.lastElementChild;
            if (actionWrap && actionWrap.querySelector('button')) {
                actionWrap.classList.add('bug-header-actions');
            }

            splitToolbarGroups(listHeader);
        }

        setButtonVariant('#addBugBtn, #saveBugBtn, #startImportBtn', 'primary');
        setButtonVariant('#importExcelBtn, #cancelBtn, #cancelImportBtn, #prevPage, #nextPage', 'secondary');
    }

    function refineBankPage() {
        setButtonVariant('#addRowBtn', 'secondary');
        setButtonVariant('#prevPageBtn, #nextPageBtn', 'secondary');
    }

    function refineBanbenPage() {
        setButtonVariant('#add-version-item, #add-bank-item', 'primary');
        setButtonVariant('#save-version, #save-bank', 'primary');
    }

    function refinePhonePage() {
        setButtonVariant('#add-folder-btn, #add-http-btn', 'primary');
    }

    function refineRobotPage() {
        setButtonVariant('.execute-btn', 'primary');

        var logsTitle = document.querySelector('.logs-title');
        if (logsTitle) {
            logsTitle.classList.add('sys-page-subtitle');
        }
    }

    function refineXuqiuPage() {
        var topActions = document.querySelector('main.main > .glass-card');
        if (topActions) {
            topActions.classList.add('sys-table-toolbar', 'xuqiu-top-actions');
            splitToolbarGroups(topActions);
        }

        setButtonVariant('#add-requirement-btn, #save-card', 'primary');
        setButtonVariant('#cancel-card, #close-card-modal', 'secondary');
    }

    function refineTestjihuaPage() {
        var listHeading = document.querySelector('.plan-list > h2');
        if (listHeading && !listHeading.querySelector('.plan-title-text')) {
            var actionButton = listHeading.querySelector('button');
            var textOnly = (listHeading.textContent || '').replace(/\s+/g, ' ').trim();
            if (actionButton) {
                textOnly = textOnly.replace((actionButton.textContent || '').replace(/\s+/g, ' ').trim(), '').trim();
            }

            listHeading.innerHTML = '';
            var titleText = document.createElement('span');
            titleText.className = 'plan-title-text';
            titleText.textContent = textOnly || '\u5df2\u6709\u8ba1\u5212';
            listHeading.appendChild(titleText);

            if (actionButton) {
                listHeading.appendChild(actionButton);
            }
        }

        if (listHeading) {
            listHeading.classList.add('sys-table-toolbar', 'sys-compact-toolbar');
            splitToolbarGroups(listHeading);
        }

        document.querySelectorAll('.detail-actions').forEach(function (actions) {
            actions.classList.add('sys-toolbar-right');
        });

        setButtonVariant('#newPlanBtn, .new-plan-btn, .btn.btn-primary', 'primary');
        setButtonVariant('.btn.btn-secondary, .btn.btn-execute', 'secondary');
        setButtonVariant('.btn.btn-danger', 'danger');
        setButtonVariant('.btn.btn-complete', 'success');
    }

    function refineWikiPage() {
        var wikiHeader = document.querySelector('.wiki-header');
        if (wikiHeader) {
            wikiHeader.classList.add('sys-table-toolbar');
            splitToolbarGroups(wikiHeader);
        }

        var actionWrap = document.querySelector('.wiki-header > div:last-child');
        if (actionWrap) {
            actionWrap.classList.add('wiki-header-actions');
        }

        var editorToolbar = document.querySelector('.wiki-editor-toolbar');
        if (editorToolbar) {
            editorToolbar.classList.add('sys-editor-toolbar');
        }

        setButtonVariant('#newDocBtn', 'primary');
        setButtonVariant('#editModeBtn', 'secondary');
        setButtonVariant('#saveDocBtn', 'success');
    }


    
    function refineCasePages() {
        setButtonVariant('.upload-btn, .upload-card-btn, #addFolderBtn, #downloadBtn, #confirmDownload, #confirmFolder', 'primary');
        setButtonVariant('#closePreviewBtn, #cancelDownload, #cancelFolder', 'secondary');
        setButtonVariant('.download-btn, .download-file', 'secondary');

        var search = document.querySelector('#searchBox');
        if (search && search.closest('.sys-table-toolbar') == null) {
            var top = search.closest('.upload-header, .list-toolbar, .toolbar, .header-actions');
            if (top) {
                top.classList.add('sys-table-toolbar');
            }
        }
    }

    function refineToolPages() {
        setButtonVariant('.execute-btn, button[name^="submit_"], button[name^="rpa_"], button[name^="qlyh_"], button[name^="ysrpa_"]', 'primary');
        setButtonVariant('.log-tab, button[onclick*="refresh"], button[onclick*="Page("]', 'secondary');

        var logs = document.querySelector('.logs-section, .logs-container, #logs-global, .logs-table');
        if (logs && logs.classList) {
            logs.classList.add('sys-family-section');
        }
    }

    function refineSendKafkaPage() {
        refineToolPages();
        setButtonVariant('button[onclick*="upload"], button[onclick*="inst_xc_origin"], button[onclick*="open_msg"], button[onclick*="new_send_to_kafka"], button[onclick*="sele_xc_qx_records"], button[onclick*="clear_tax_data"]', 'primary');
    }

    function refineDataFilePage() {
        setButtonVariant('#previewDownload, button[data-action="upload"], .btn.btn-primary, .btn-primary', 'primary');
        setButtonVariant('.btn.btn-danger, .btn-danger', 'danger');
        setButtonVariant('.btn.btn-sm:not(.btn-primary):not(.btn-danger)', 'secondary');
    }

function refineOnlineCasesPage() {
        setButtonVariant('.btn.p, .head .btn.p, .toolbar .btn.p', 'primary');
        setButtonVariant('.btn.d, .head .btn.d, .toolbar .btn.d', 'danger');
        setButtonVariant('.btn:not(.p):not(.d), .head .btn:not(.p):not(.d), .toolbar .btn:not(.p):not(.d)', 'secondary');

        var toolbar = document.querySelector('.toolbar');
        if (toolbar) {
            toolbar.classList.add('sys-table-toolbar');
        }
    }

    function markFamilySections(nodes) {
        Array.prototype.forEach.call(nodes || [], function (node) {
            if (node && node.classList) {
                node.classList.add('sys-family-section');
            }
        });
    }

    function applyFamilyLayout() {
        var leaf = applyPageIdentity();
        if (!leaf || !document.body) {
            return;
        }

        if (leaf === 'index.html' && document.body.classList.contains('sys-shell-page')) {
            var indexSidebar = document.querySelector('.sidebar');
            var indexMain = document.querySelector('.main-content');
            var indexCard = document.querySelector('.main-content .glass-card');

            if (indexMain) {
                indexMain.classList.add('sys-family-main', 'sys-family-stack');
            }
            if (indexSidebar) {
                indexSidebar.classList.add('sys-family-left');
            }
            if (indexCard) {
                indexCard.classList.add('sys-family-right', 'sys-family-section');
            }
            return;
        }

        switch (leaf) {
            case 'xmind.html': {
                var xmindMain = document.querySelector('.main-content');
                var xmindSidebar = document.querySelector('.sidebar');
                var xmindRight = document.querySelector('.content-area');

                if (xmindMain) {
                    xmindMain.classList.add('sys-family-main', 'sys-family-shell');
                }
                if (xmindSidebar) {
                    xmindSidebar.classList.add('sys-family-left', 'sys-family-section');
                }
                if (xmindRight) {
                    xmindRight.classList.add('sys-family-right', 'sys-family-stack');
                }

                markFamilySections(document.querySelectorAll('.stats-bar, .test-detail-container'));
                markFamilySections(document.querySelectorAll('.projects-section, .test-tree-container'));
                break;
            }

            case 'bug.html': {
                var bugMain = document.querySelector('.main') || document.querySelector('.sys-page-main');
                if (bugMain) {
                    bugMain.classList.add('sys-family-main', 'sys-family-stack');
                    markFamilySections(bugMain.querySelectorAll(':scope > .glass-card, :scope > .sys-surface, :scope > section'));
                }

                var bugStats = document.querySelector('.stats-grid');
                if (bugStats) {
                    bugStats.classList.add('sys-family-stats');
                }

                var bugToolbar = document.querySelector('.list-header');
                if (bugToolbar) {
                    bugToolbar.classList.add('sys-family-toolbar');
                }
                break;
            }

            case 'bank.html': {
                var bankMain = document.querySelector('.main') || document.querySelector('.sys-page-main');
                if (bankMain) {
                    bankMain.classList.add('sys-family-main', 'sys-family-stack');
                    markFamilySections(bankMain.querySelectorAll(':scope > .glass-card, :scope > .sys-surface, :scope > section'));
                }
                break;
            }

            case 'banben.html': {
                var banbenMain = document.querySelector('.main') || document.querySelector('.sys-page-main');
                if (banbenMain) {
                    banbenMain.classList.add('sys-family-main', 'sys-family-stack');
                    markFamilySections(banbenMain.querySelectorAll(':scope > .glass-card, :scope > .sys-surface, :scope > section'));
                }
                break;
            }

            case 'phone.html': {
                var phoneMain = document.querySelector('.main') || document.querySelector('.sys-page-main');
                if (phoneMain) {
                    phoneMain.classList.add('sys-family-main', 'sys-family-stack');
                }
                break;
            }

            case 'robot.html': {
                var robotMain = document.querySelector('.container') || document.querySelector('.main') || document.querySelector('.sys-page-main');
                var robotDashboard = document.querySelector('.dashboard');
                var robotLogs = document.querySelector('.logs-container');
                var robotLogsPanel = document.querySelector('.logs');

                if (robotMain) {
                    robotMain.classList.add('sys-family-main', 'sys-family-stack');
                }
                if (robotDashboard) {
                    robotDashboard.classList.add('sys-family-section');
                }
                if (robotLogs) {
                    robotLogs.classList.add('sys-family-section', 'sys-surface');
                }
                if (robotLogsPanel) {
                    robotLogsPanel.classList.add('sys-surface');
                }
                break;
            }

            case 'xuqiu.html': {
                var xuqiuMain = document.querySelector('.main') || document.querySelector('.sys-page-main');
                if (xuqiuMain) {
                    xuqiuMain.classList.add('sys-family-main', 'sys-family-stack');
                }

                var xuqiuTop = document.querySelector('main.main > .glass-card, .main > .glass-card');
                if (xuqiuTop) {
                    xuqiuTop.classList.add('sys-family-section', 'sys-family-toolbar-wrap');
                }

                var xuqiuBoard = document.querySelector('#kanban-board, .board');
                if (xuqiuBoard) {
                    xuqiuBoard.classList.add('sys-family-section', 'sys-family-board');
                }
                break;
            }

            case 'testjihua.html': {
                var planMain = document.querySelector('.main') || document.querySelector('.sys-page-main');
                var planLeft = document.querySelector('.plan-list');
                var planRight = document.querySelector('.content');

                if (planMain) {
                    planMain.classList.add('sys-family-main', 'sys-family-shell');
                }
                if (planLeft) {
                    planLeft.classList.add('sys-family-left', 'sys-family-section');
                }
                if (planRight) {
                    planRight.classList.add('sys-family-right', 'sys-family-stack');
                }

                markFamilySections(document.querySelectorAll('#formContainer, #stepsCards, .form-card, .step-card'));
                break;
            }


            case 'anlihebing.html': {
                var repoContainer = document.querySelector('.container');
                var repoLeft = document.querySelector('.upload-section');
                var repoRight = document.querySelector('.files-section');

                if (repoContainer) {
                    repoContainer.classList.add('sys-family-main');
                    repoContainer.classList.remove('sys-family-stack');
                }
                if (repoLeft) {
                    repoLeft.classList.add('sys-family-left', 'sys-family-section');
                }
                if (repoRight) {
                    repoRight.classList.add('sys-family-right', 'sys-family-section');
                }
                break;
            }

            case 'anli.html':
            case 'anlilist.html':
            case 'anliup.html':
            case 'online_cases.html':
            case 'sendkafka.html':
            case 'jiancha.html':
            case 'data_file.html':
            case 'tongyong.html':
            case 'qianshou.html':
            case 'shouzhan.html':
            case 'ziyan.html':
            case 'qlyh.html':
            case 'rpa_qxy.html':
            case 'rpays_zhejiang.html':
            case 'rpays_jiangsu.html':
            case 'ysrpa_auth.html': {
                var genericMain = document.querySelector('.main') || document.querySelector('.container') || document.querySelector('.sys-page-main');
                if (genericMain) {
                    genericMain.classList.add('sys-family-main', 'sys-family-stack');
                    markFamilySections(genericMain.querySelectorAll(':scope > .glass-card, :scope > .scene-card, :scope > .panel, :scope > .card, :scope > section, :scope > .logs-container, :scope > .logs-section'));
                }
                break;
            }

            case 'wiki.html': {
                var wikiMain = document.querySelector('.main') || document.querySelector('.sys-page-main');
                var wikiCard = document.querySelector('.main .glass-card, main .glass-card');
                var wikiShell = document.querySelector('.wiki-content-container');
                var wikiLeft = document.querySelector('.wiki-documents-list');
                var wikiRight = document.querySelector('.wiki-editor-container');

                if (wikiMain) {
                    wikiMain.classList.add('sys-family-main', 'sys-family-stack');
                }
                if (wikiCard) {
                    wikiCard.classList.add('sys-family-section', 'sys-family-stack');
                }
                if (wikiShell) {
                    wikiShell.classList.add('sys-family-shell', 'sys-family-shell-nested');
                }
                if (wikiLeft) {
                    wikiLeft.classList.add('sys-family-left', 'sys-family-section');
                }
                if (wikiRight) {
                    wikiRight.classList.add('sys-family-right', 'sys-family-section');
                }
                break;
            }

            default:
                break;
        }
    }

    function runPageRefiner() {
        var leaf = applyPageIdentity();
        if (!leaf) {
            return;
        }

        var refiners = {
            'index.html': refineIndexPage,
            'xmind.html': refineXmindPage,
            'bug.html': refineBugPage,
            'bank.html': refineBankPage,
            'banben.html': refineBanbenPage,
            'phone.html': refinePhonePage,
            'robot.html': refineRobotPage,
            'xuqiu.html': refineXuqiuPage,
            'testjihua.html': refineTestjihuaPage,
            'wiki.html': refineWikiPage,
            'online_cases.html': refineOnlineCasesPage,
            'anli.html': refineCasePages,
            'anlilist.html': refineCasePages,
            'anliup.html': refineCasePages,
            'anlihebing.html': refineCasePages,
            'tongyong.html': refineToolPages,
            'qianshou.html': refineToolPages,
            'shouzhan.html': refineToolPages,
            'ziyan.html': refineToolPages,
            'qlyh.html': refineToolPages,
            'rpa_qxy.html': refineToolPages,
            'rpays_zhejiang.html': refineToolPages,
            'rpays_jiangsu.html': refineToolPages,
            'ysrpa_auth.html': refineToolPages,
            'sendkafka.html': refineSendKafkaPage,
            'jiancha.html': refineToolPages,
            'data_file.html': refineDataFilePage
        };

        var refiner = refiners[leaf];
        if (typeof refiner === 'function') {
            refiner();
        }
    }

    function normalizeMockLogTables(root) {
        var scope = root && root.querySelectorAll ? root : document;
        var tables = scope.querySelectorAll ? scope.querySelectorAll('.logs-table') : [];
        if (!tables || !tables.length) {
            return;
        }

        tables.forEach(function (table) {
            if (!table || !table.querySelectorAll) {
                return;
            }
            table.style.tableLayout = 'fixed';

            var rows = table.querySelectorAll('tbody tr');
            rows.forEach(function (row) {
                if (!row || !row.children) {
                    return;
                }
                Array.prototype.forEach.call(row.children, function (cell) {
                    if (!cell || cell.colSpan) {
                        return;
                    }
                    cell.style.maxWidth = '0';
                    cell.style.overflow = 'hidden';
                    cell.style.textOverflow = 'ellipsis';
                    cell.style.whiteSpace = 'nowrap';

                    var clip = null;
                    if (cell.children && cell.children.length === 1 && cell.firstElementChild && cell.firstElementChild.classList && cell.firstElementChild.classList.contains('sys-log-cell')) {
                        clip = cell.firstElementChild;
                    } else {
                        clip = document.createElement('span');
                        clip.className = 'sys-log-cell';
                        clip.style.display = 'block';
                        clip.style.width = '100%';
                        clip.style.maxWidth = '100%';
                        clip.style.overflow = 'hidden';
                        clip.style.textOverflow = 'ellipsis';
                        clip.style.whiteSpace = 'nowrap';

                        while (cell.firstChild) {
                            clip.appendChild(cell.firstChild);
                        }
                        cell.appendChild(clip);
                    }

                    var directText = String((clip && clip.innerText) || cell.innerText || '').trim();
                    if (directText && directText !== '-') {
                        cell.title = directText;
                    }
                });
            });

            var spans = table.querySelectorAll('.log-response');
            spans.forEach(function (span) {
                if (!span) {
                    return;
                }
                span.style.display = 'inline-block';
                span.style.maxWidth = '100%';
                span.style.overflow = 'hidden';
                span.style.textOverflow = 'ellipsis';
                span.style.whiteSpace = 'nowrap';
                if (span.classList) {
                    span.classList.add('sys-log-cell');
                }
                var text = String(span.textContent || '').trim();
                if (text) {
                    span.title = text;
                }
            });
        });
    }

    function observeDynamicUi() {
        if (!document.body || document.body.__SYS_DYNAMIC_OBSERVED__) {
            return;
        }
        document.body.__SYS_DYNAMIC_OBSERVED__ = true;

        var timer = null;
        var observer = new MutationObserver(function (mutations) {
            var hasAddedElement = mutations.some(function (mutation) {
                return Array.prototype.some.call(mutation.addedNodes || [], function (node) {
                    return node && node.nodeType === 1;
                });
            });

            if (!hasAddedElement) {
                return;
            }

            clearTimeout(timer);
            timer = setTimeout(function () {
                runPageRefiner();
                applyFamilyLayout();
                normalizeButtons(document);
                normalizeTableToolbars();
                normalizeMockLogTables(document);
                normalizeStatusBadges(document);
                ensureDataFeedbackStates();
                bridgeLegacyNotifications();
            }, 80);
        });

        observer.observe(document.body, {
            childList: true,
            subtree: true
        });
    }

    function addBackToTopButton() {
        if (!document.body || document.querySelector('.sys-fab-top')) {
            return;
        }

        var button = document.createElement('button');
        button.className = 'sys-fab-top';
        button.type = 'button';
        button.title = '返回顶部';
        button.setAttribute('aria-label', '返回顶部');
        button.textContent = '↑';
        document.body.appendChild(button);

        var scrollTarget = document.querySelector('.sys-page-main, .main, .content-area') || window;

        var getScrollTop = function () {
            if (scrollTarget === window) {
                return window.scrollY || document.documentElement.scrollTop || 0;
            }
            return scrollTarget.scrollTop || 0;
        };

        var scrollTop = function () {
            if (scrollTarget === window) {
                window.scrollTo({ top: 0, behavior: 'smooth' });
                return;
            }
            scrollTarget.scrollTo({ top: 0, behavior: 'smooth' });
        };

        var updateState = function () {
            if (getScrollTop() > 260) {
                button.classList.add('visible');
            } else {
                button.classList.remove('visible');
            }
        };

        button.addEventListener('click', scrollTop);

        if (scrollTarget === window) {
            window.addEventListener('scroll', updateState, { passive: true });
        } else {
            scrollTarget.addEventListener('scroll', updateState, { passive: true });
        }

        updateState();
    }

    function bindCopyActions() {
        document.addEventListener('click', function (event) {
            var target = event.target.closest('[data-copy-text]');
            if (!target) {
                return;
            }
            var copyText = target.getAttribute('data-copy-text') || '';
            if (!copyText) {
                return;
            }
            navigator.clipboard.writeText(copyText).then(function () {
                toast('已复制到剪贴板', 'success', 1600);
            }).catch(function () {
                toast('复制失败，请手动复制', 'warning', 1800);
            });
        });
    }

    function bindAutoLoadingButton() {
        document.addEventListener('click', function (event) {
            var button = event.target.closest('[data-loading-text]');
            if (!button || button.disabled || button.dataset.loading === '1') {
                return;
            }

            button.dataset.loading = '1';
            button.dataset.originText = button.innerHTML;
            button.innerHTML = button.getAttribute('data-loading-text') || '处理中...';
            button.disabled = true;

            setTimeout(function () {
                button.disabled = false;
                button.dataset.loading = '0';
                if (button.dataset.originText) {
                    button.innerHTML = button.dataset.originText;
                }
            }, 1200);
        });
    }

    function bindEscToClose() {
        document.addEventListener('keydown', function (event) {
            if (event.key !== 'Escape') {
                return;
            }

            var closeBtn = document.querySelector('.modal.show .close-btn, .modal.show .btn-close, .popup .close-btn, .dialog .close-btn, .login-modal .close-btn');
            if (closeBtn) {
                closeBtn.click();
                return;
            }

            var loginModal = document.querySelector('.login-modal');
            if (loginModal && getComputedStyle(loginModal).display !== 'none') {
                loginModal.style.display = 'none';
                toast('已关闭弹窗', 'info', 1200);
            }
        });
    }

    ready(function () {
        var aiSurface = isAiModuleSurface();

        if (!aiSurface) {
            patchFetch();
            patchXhr();
        }

        bridgeLegacyNotifications();
        classifyPageType();

        if (!aiSurface) {
            normalizeAdminLayout();
            normalizeShellLayout();

            standardizePageHeading();
            applyPageContextTag();
            runPageRefiner();
            applyFamilyLayout();
            normalizeButtons(document);
            normalizeTableToolbars();
            normalizeMockLogTables(document);
            observeDynamicUi();

            addBackToTopButton();
            bindCopyActions();
            bindAutoLoadingButton();
        } else if (document.body) {
            document.body.classList.add('sys-ai-surface');
        }

        bindEscToClose();

        window.SysUI = Object.assign(window.SysUI || {}, {
            toast: toast,
            notify: toast,
            confirm: confirmDialog,
            setBusy: setBusy,
            normalizeButtons: normalizeButtons,
            normalizeTableToolbars: normalizeTableToolbars,
            standardizePageHeading: standardizePageHeading,
            normalizeStatusBadges: normalizeStatusBadges,
            ensureDataFeedbackStates: ensureDataFeedbackStates,
            applyFamilyLayout: applyFamilyLayout,
            runPageRefiner: runPageRefiner,
            bridgeLegacyNotifications: bridgeLegacyNotifications
        });
        // 内部导航保持原生跳转，避免覆盖层影响交互

        // ===== 测试Agent（家族化 + 智能配置） =====
        if (window !== window.top || aiSurface) { return; }

        var oldAgentBall = document.getElementById('sysAgentBall');
        if (oldAgentBall) { oldAgentBall.remove(); }
        var oldAgentModal = document.getElementById('sysAgentModal');
        if (oldAgentModal) { oldAgentModal.remove(); }

        function agentToast(msg, type) {
            if (window.SysUI && typeof window.SysUI.toast === 'function') {
                window.SysUI.toast(msg, type || 'info');
                return;
            }
            console.warn(msg);
        }


        var agentBall = document.createElement('button');
        agentBall.id = 'sysAgentBall';
        agentBall.type = 'button';
        agentBall.className = 'sys-agent-ball';
        agentBall.style.cssText = 'position:fixed;right:24px;bottom:96px;z-index:1100;width:58px;height:58px;border-radius:999px;background:linear-gradient(135deg,#059669,#0d9488);color:#fff;box-shadow:0 14px 30px rgba(5,150,105,.35);cursor:pointer;display:flex;align-items:center;justify-content:center;font-size:11px;font-weight:700;text-align:center;line-height:1.2;font-family:-apple-system,BlinkMacSystemFont,sans-serif;transition:transform .2s ease;';
        agentBall.innerHTML = '<span>测试</span><span>Agent</span>';
        agentBall.title = '测试Agent - 需求自动生成测试资产';
        document.body.appendChild(agentBall);

        var agentModal = document.createElement('div');
        agentModal.id = 'sysAgentModal';
        agentModal.className = 'sys-agent-modal';
        agentModal.style.cssText = 'position:fixed;inset:0;background:rgba(0,0,0,.45);z-index:1200;display:none;align-items:center;justify-content:center;';
        agentModal.innerHTML =
            '<div class="sys-agent-panel" style="background:#f8fafc;border-radius:16px;width:860px;max-width:94vw;max-height:90vh;display:flex;flex-direction:column;box-shadow:0 24px 60px rgba(15,23,42,.3);overflow:hidden;font-family:-apple-system,BlinkMacSystemFont,sans-serif;color:#1f2937;">' +
                '<div class="sys-agent-head" style="padding:16px 20px;background:#0f766e;color:#fff;display:flex;justify-content:space-between;align-items:center;">' +
                    '<div class="sys-agent-title-wrap">' +
                        '<strong class="sys-agent-title" style="font-size:16px;">测试Agent</strong>' +
                        '<span class="sys-agent-subtitle" style="font-size:12px;opacity:.9;margin-left:10px;">需求理解 → 知识库检索 → 资产生成</span>' +
                    '</div>' +
                    '<button id="agentModalClose" class="sys-agent-close" style="background:transparent;border:none;color:#fff;font-size:20px;cursor:pointer;line-height:1;">✕</button>' +
                '</div>' +
                '<div class="sys-agent-body" style="flex:1;overflow-y:auto;padding:16px;">' +
                    '<div class="sys-agent-input card" style="margin-bottom:12px;">' +
                        '<label style="font-size:13px;color:#4b5563;font-weight:600;display:block;margin-bottom:6px;">输入需求内容</label>' +
                        '<div style="display:flex;align-items:center;gap:8px;margin-bottom:8px;">' +
                            '<button id="agentModeTextBtn" type="button" style="height:30px;padding:0 12px;border:1px solid #cbd5e1;border-radius:999px;background:#fff;color:#334155;font-size:12px;cursor:pointer;">文本输入</button>' +
                            '<button id="agentModeImportBtn" type="button" style="height:30px;padding:0 12px;border:1px solid #cbd5e1;border-radius:999px;background:#fff;color:#334155;font-size:12px;cursor:pointer;">导入文件</button>' +
                        '</div>' +
                        '<div style="display:flex;align-items:center;gap:8px;margin-bottom:8px;">' +
                            '<label style="font-size:12px;color:#64748b;white-space:nowrap;">文档类型</label>' +
                            '<select id="agentDocType" style="height:32px;min-width:130px;padding:0 8px;border:1px solid #cbd5e1;border-radius:8px;background:#fff;color:#334155;font-size:12px;">' +
                                '<option value="auto">自动识别</option>' +
                                '<option value="requirement">需求文档</option>' +
                                '<option value="api">接口文档</option>' +
                                '<option value="mixed">混合文档</option>' +
                            '</select>' +
                        '</div>' +
                        '<div id="agentImportWrap" style="display:none;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px;">' +
                            '<input id="agentImportFileName" type="text" readonly style="flex:1;min-width:220px;height:34px;padding:0 10px;border:1px solid #d1d5db;border-radius:8px;background:#f8fafc;color:#334155;font-size:12px;" placeholder="未选择文件" />' +
                            '<button id="agentSelectFileBtn" type="button" class="sys-btn" style="height:34px;padding:0 14px;background:#e2e8f0;color:#1f2937;border:none;border-radius:8px;font-size:12px;cursor:pointer;">选择文件</button>' +
                            '<input id="agentRequirementFile" type="file" accept=".docx,.txt,.md,.markdown,.html,.htm,.json" style="display:none;" />' +
                            '<span id="agentImportHint" style="width:100%;font-size:12px;color:#64748b;line-height:1.4;">支持导入 Word(.docx)、TXT、Markdown、HTML、JSON</span>' +
                        '</div>' +
                        '<textarea id="agentRequirement" style="width:100%;height:96px;padding:10px;border:1px solid #d1d5db;border-radius:8px;font-size:14px;resize:vertical;box-sizing:border-box;" placeholder="例如：江南农商银行新增企业认证接口，需支持扫码认证流程，包含提交、短信验证、结果查询..."></textarea>' +

                        '<div style="display:flex;gap:10px;margin-top:12px;">' +
                            '<button id="agentGenerateBtn" class="sys-btn sys-btn-primary" style="padding:9px 22px;background:#0f766e;color:#fff;border:none;border-radius:8px;font-size:14px;cursor:pointer;">生成测试资产</button>' +
                            '<button id="agentRetryBtn" class="sys-btn" style="padding:9px 16px;background:#f59e0b;color:#fff;border:none;border-radius:8px;font-size:14px;cursor:pointer;display:none;">重试生成</button>' +
                        '</div>' +
                    '</div>' +
                    '<div id="agentProgressWrap" class="sys-agent-progress card" style="display:none;margin-bottom:12px;">' +
                        '<div style="display:flex;justify-content:space-between;font-size:12px;color:#6b7280;margin-bottom:4px;"><span id="agentStageLabel">准备中...</span><span id="agentProgressPct">0%</span></div>' +
                        '<div style="height:8px;background:#e5e7eb;border-radius:4px;overflow:hidden;"><div id="agentProgressBar" style="height:100%;width:0%;background:linear-gradient(90deg,#059669,#0d9488);transition:width .4s;"></div></div>' +
                        '<ol id="agentStageList" class="sys-agent-stage-list" style="display:flex;gap:6px;flex-wrap:wrap;margin:8px 0 0;padding:0;list-style:none;font-size:11px;color:#64748b;">' +
                            '<li data-stage="1">理解需求</li><li data-stage="2">知识库</li><li data-stage="3">计划</li><li data-stage="4">案例</li><li data-stage="5">排期</li><li data-stage="6">完成</li>' +
                        '</ol>' +
                        '<div id="agentLog" class="sys-agent-log" style="margin-top:8px;display:none;"></div>' +
                    '</div>' +
                    '<div id="agentResultWrap" class="sys-agent-result" style="display:none;">' +
                        '<div id="agentSummary" class="sys-agent-summary" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(120px,1fr));gap:8px;margin-bottom:10px;"></div>' +
                        '<div id="agentSections" class="sys-agent-sections" style="display:flex;flex-direction:column;gap:14px;"></div>' +
                    '</div>' +
                '</div>' +
                '<div id="agentFooterBar" class="sys-agent-footer">' +
                    '<div class="sys-agent-footer-meta">' +
                        '<span id="agentWriteSummary" class="sys-agent-write-summary">生成后可预览并确认写入</span>' +
                        '<span id="agentDirtyHint" class="sys-agent-dirty-hint">● 有未保存改动</span>' +
                    '</div>' +
                    '<div class="sys-agent-footer-actions">' +
                        '<button id="agentResetBtn" class="sys-btn" style="padding:9px 14px;background:#e5e7eb;color:#374151;border:none;border-radius:8px;font-size:14px;cursor:pointer;display:none;">重置</button>' +
                        '<button id="agentWriteBtn" class="sys-btn sys-btn-primary" style="padding:9px 22px;background:#2563eb;color:#fff;border:none;border-radius:8px;font-size:14px;cursor:pointer;display:none;">确认写入</button>' +
                    '</div>' +
                '</div>' +
            '</div>';
        document.body.appendChild(agentModal);

        var refs = {
            requirement: document.getElementById('agentRequirement'),
            modeTextBtn: document.getElementById('agentModeTextBtn'),
            modeImportBtn: document.getElementById('agentModeImportBtn'),
            importWrap: document.getElementById('agentImportWrap'),
            docTypeSelect: document.getElementById('agentDocType'),
            importHint: document.getElementById('agentImportHint'),
            fileName: document.getElementById('agentImportFileName'),
            fileInput: document.getElementById('agentRequirementFile'),
            selectFileBtn: document.getElementById('agentSelectFileBtn'),
            generateBtn: document.getElementById('agentGenerateBtn'),
            retryBtn: document.getElementById('agentRetryBtn'),
            writeBtn: document.getElementById('agentWriteBtn'),
            resetBtn: document.getElementById('agentResetBtn'),
            closeBtn: document.getElementById('agentModalClose'),
            progressWrap: document.getElementById('agentProgressWrap'),
            progressBar: document.getElementById('agentProgressBar'),
            progressPct: document.getElementById('agentProgressPct'),
            stageLabel: document.getElementById('agentStageLabel'),
            stageList: document.getElementById('agentStageList'),
            log: document.getElementById('agentLog'),
            resultWrap: document.getElementById('agentResultWrap'),
            summary: document.getElementById('agentSummary'),
            sections: document.getElementById('agentSections'),
            footer: document.getElementById('agentFooterBar'),
            writeSummary: document.getElementById('agentWriteSummary'),
            dirtyHint: document.getElementById('agentDirtyHint')
        };

        var agentData = null;
        var agentSections = [];
        var isGenerating = false;
        var agentCurrentStage = 0;
        var agentCurrentStageLabel = '准备中...';
        var agentDirty = false;
        var agentInputMode = 'text';
        var agentImportedFileMeta = null;

        function markAgentStage(stage) {
            var stageNum = Number(stage || 0);
            var nodes = refs.stageList.querySelectorAll('li[data-stage]');
            nodes.forEach(function(node) {
                var id = Number(node.getAttribute('data-stage'));
                node.classList.remove('active');
                node.classList.remove('done');
                if (id < stageNum) node.classList.add('done');
                if (id === stageNum) node.classList.add('active');
            });
        }

        function renderAgentSummary() {
            refs.summary.innerHTML = "";
            if (!agentData) return;
            var understanding = agentData.understanding || {};
            var cases = Array.isArray(agentData.cases) ? agentData.cases : [];
            var wiki = Array.isArray(agentData.wiki) ? agentData.wiki : [];
            var insights = agentData.insights || {};
            var cards = [
                { k: "业务模块", v: understanding.module || "未识别" },
                { k: "功能点", v: (understanding.features || []).length || 0 },
                { k: "知识命中", v: wiki.length || 0 },
                { k: "案例产出", v: cases.length || 0 },
                { k: "覆盖评分", v: (insights.coverage_score != null ? insights.coverage_score : "-") },
                { k: "功能覆盖", v: (insights.feature_coverage_rate != null ? (insights.feature_coverage_rate + "%") : "-") },
                { k: "风险覆盖", v: (insights.risk_coverage_rate != null ? (insights.risk_coverage_rate + "%") : "-") },
                { k: "完整度", v: (insights.completeness_rate != null ? (insights.completeness_rate + "%") : "-") },
                { k: "重复率", v: (insights.duplicate_rate != null ? (insights.duplicate_rate + "%") : "-") }
            ];

            cards.forEach(function(item){
                var card = document.createElement("div");
                card.className = "sys-agent-summary-item";
                card.innerHTML = "<span class=\"k\">" + item.k + "</span><strong class=\"v\">" + item.v + "</strong>";
                refs.summary.appendChild(card);
            });
        }

        function classifyAgentLogLine(textLine) {
            var line = String(textLine || '').trim();
            var lower = line.toLowerCase();
            if (!line) return { level: 'info', badge: '日志' };

            if (line.indexOf('━━━━ 阶段') === 0) return { level: 'stage', badge: '阶段' };
            if (line.indexOf('【输入】') === 0) return { level: 'input', badge: '输入' };
            if (line.indexOf('【输出】') === 0) return { level: 'output', badge: '输出' };
            if (line.indexOf('【命中】') === 0) return { level: 'hit', badge: '命中' };
            if (line.indexOf('【策略】') === 0) return { level: 'tip', badge: '策略' };
            if (line.indexOf('建议:') === 0) return { level: 'tip', badge: '建议' };
            if (line.indexOf('【自检】') === 0 || line.indexOf('【自检补全】') === 0) return { level: 'audit', badge: '自检' };
            if (line.indexOf('ERROR:') === 0 || line.indexOf('错误:') === 0 || lower.indexOf('request failed') >= 0 || lower.indexOf('network error') >= 0 || lower.indexOf('写入失败') >= 0 || lower.indexOf('请求失败') >= 0) {
                return { level: 'error', badge: '异常' };
            }
            if (line.indexOf('生成完成') >= 0 || line.indexOf('写入完成') >= 0 || line.indexOf('写入成功') >= 0) {
                return { level: 'success', badge: '完成' };
            }
            return { level: 'info', badge: '进度' };
        }

        function agentAddLog(msg) {
            var textLine = String(msg == null ? '' : msg).trim();
            if (!textLine) return;

            if (textLine.indexOf('\n') >= 0) {
                textLine.split(/\n+/).forEach(function(one) {
                    var line = String(one || '').trim();
                    if (line) agentAddLog(line);
                });
                return;
            }

            refs.log.style.display = 'block';

            var meta = classifyAgentLogLine(textLine);
            var item = document.createElement('div');
            item.className = 'sys-agent-log-item ' + meta.level;

            var badge = document.createElement('span');
            badge.className = 'sys-agent-log-badge';
            badge.textContent = meta.badge;

            var content = document.createElement('span');
            content.className = 'sys-agent-log-text';
            content.textContent = textLine;

            var now = new Date();
            var time = document.createElement('span');
            time.className = 'sys-agent-log-time';
            time.textContent = now.toLocaleTimeString('zh-CN', { hour12: false });

            item.appendChild(badge);
            item.appendChild(content);
            item.appendChild(time);
            refs.log.appendChild(item);

            while (refs.log.childElementCount > 500) {
                refs.log.removeChild(refs.log.firstElementChild);
            }

            refs.log.scrollTop = refs.log.scrollHeight;
        }

        function agentSetProgress(pct, label, stage) {
            var val = Math.max(0, Math.min(100, Number(pct) || 0));
            refs.progressBar.style.width = val + '%';
            refs.progressPct.textContent = val + '%';
            agentCurrentStageLabel = label || '处理中...';
            refs.stageLabel.textContent = agentCurrentStageLabel;
            if (stage) {
                agentCurrentStage = Number(stage) || 0;
                markAgentStage(stage);
            }
        }

        function agentBuildSection(title, hintText) {
            var wrap = document.createElement('div');
            wrap.className = 'sys-agent-section';
            wrap.innerHTML = '<div class="sys-agent-section-head"><span>' + title + '</span><span class="hint">' + (hintText || '结构化编辑') + '</span></div>';
            return wrap;
        }

        var MAX_AGENT_CASES_EDIT = 60;
        var agentCasesSnapshot = [];

        function createAgentField(key, field, label, type, value, fullWidth, options) {
            var item = document.createElement('div');
            item.className = 'sys-agent-field' + (fullWidth ? ' full' : '');

            var lab = document.createElement('label');
            lab.className = 'sys-agent-field-label';
            lab.textContent = label;
            item.appendChild(lab);

            var control;
            if (type === 'textarea') {
                control = document.createElement('textarea');
                control.rows = 3;
            } else if (type === 'select') {
                control = document.createElement('select');
                (options || []).forEach(function(opt) {
                    var option = document.createElement('option');
                    option.value = String(opt);
                    option.textContent = String(opt);
                    control.appendChild(option);
                });
            } else {
                control = document.createElement('input');
                control.type = type === 'number' ? 'number' : 'text';
            }

            control.className = 'sys-agent-control';
            control.setAttribute('data-agent-key', key);
            control.setAttribute('data-agent-field', field);
            if (value !== undefined && value !== null) {
                control.value = String(value);
            }
            item.appendChild(control);
            return item;
        }

        function renderMetaObjectSection(key, title, data, fields) {
            var section = agentBuildSection(title, '结构化编辑');
            var form = document.createElement('div');
            form.className = 'sys-agent-form-grid';
            var src = (data && typeof data === 'object') ? data : {};

            fields.forEach(function(cfg) {
                form.appendChild(createAgentField(
                    key,
                    cfg.field,
                    cfg.label,
                    cfg.type || 'text',
                    src[cfg.field],
                    !!cfg.full,
                    cfg.options || []
                ));
            });

            section.appendChild(form);
            return section;
        }

        function formatInsightPriority(priority) {
            var val = String(priority || '').toLowerCase();
            if (val === 'high') return '高优先级';
            if (val === 'medium') return '中优先级';
            if (val === 'low') return '低优先级';
            if (val === 'ok') return '状态良好';
            return '建议';
        }

        function renderInsightsSection(insights) {
            var info = insights && typeof insights === 'object' ? insights : {};
            var section = agentBuildSection('质量诊断', '自动分析');

            var grid = document.createElement('div');
            grid.className = 'sys-agent-insight-grid';
            [
                { k: '覆盖评分', v: info.coverage_score },
                { k: '功能覆盖', v: info.feature_coverage_rate != null ? (info.feature_coverage_rate + '%') : '-' },
                { k: '风险覆盖', v: info.risk_coverage_rate != null ? (info.risk_coverage_rate + '%') : '-' },
                { k: '完整度', v: info.completeness_rate != null ? (info.completeness_rate + '%') : '-' },
                { k: '重复率', v: info.duplicate_rate != null ? (info.duplicate_rate + '%') : '-' },
                { k: '类型多样性', v: info.type_diversity != null ? info.type_diversity : '-' },
                { k: '分层覆盖', v: info.layer_coverage_rate != null ? (info.layer_coverage_rate + '%') : '-' }
            ].forEach(function (item) {
                var row = document.createElement('div');
                row.className = 'sys-agent-insight-item';
                row.innerHTML = '<span class="k">' + item.k + '</span><strong class="v">' + (item.v == null ? '-' : item.v) + '</strong>';
                grid.appendChild(row);
            });
            section.appendChild(grid);

            var uncovered = Array.isArray(info.uncovered_features) ? info.uncovered_features : [];
            var missingRisk = Array.isArray(info.missing_risk_tags) ? info.missing_risk_tags : [];
            var missingLayers = Array.isArray(info.missing_layers) ? info.missing_layers : [];
            var layerDist = info && typeof info.layer_distribution === 'object' ? info.layer_distribution : {};
            var layerOrder = ['主流程', '异常', '边界', '安全'];
            var layerParts = layerOrder
                .filter(function (name) { return Number(layerDist[name] || 0) > 0; })
                .map(function (name) { return name + ' ' + Number(layerDist[name] || 0) + '条'; });

            if (layerParts.length) {
                var layerNote = document.createElement('div');
                layerNote.className = 'sys-agent-note muted';
                layerNote.textContent = '分层分布：' + layerParts.join(' ｜ ');
                section.appendChild(layerNote);
            }

            if (uncovered.length || missingRisk.length || missingLayers.length) {
                var gap = document.createElement('div');
                gap.className = 'sys-agent-note';
                gap.innerHTML = '<strong>覆盖缺口</strong>' +
                    (uncovered.length ? ('<div>未覆盖功能：' + uncovered.join('、') + '</div>') : '') +
                    (missingRisk.length ? ('<div>缺失风险：' + missingRisk.join('、') + '</div>') : '') +
                    (missingLayers.length ? ('<div>缺失分层：' + missingLayers.join('、') + '</div>') : '');
                section.appendChild(gap);
            }

            var recList = Array.isArray(info.recommendations) ? info.recommendations : [];
            if (recList.length) {
                var recWrap = document.createElement('div');
                recWrap.className = 'sys-agent-recommend-list';
                recList.forEach(function (rec) {
                    var item = document.createElement('div');
                    item.className = 'sys-agent-recommend-item';
                    var pri = formatInsightPriority((rec || {}).priority);
                    var title = String((rec || {}).title || '优化建议');
                    var action = String((rec || {}).action || '');
                    item.innerHTML = '<div class="head"><span class="priority">' + pri + '</span><strong>' + title + '</strong></div>' +
                        '<div class="body">' + action + '</div>';
                    recWrap.appendChild(item);
                });
                section.appendChild(recWrap);
            }

            return section;
        }

        function createCaseField(index, field, label, type, value, fullWidth, options) {
            var item = document.createElement('div');
            item.className = 'sys-agent-field' + (fullWidth ? ' full' : '');

            var lab = document.createElement('label');
            lab.className = 'sys-agent-field-label';
            lab.textContent = label;
            item.appendChild(lab);

            var control;
            if (type === 'textarea') {
                control = document.createElement('textarea');
                control.rows = 3;
            } else if (type === 'select') {
                control = document.createElement('select');
                (options || []).forEach(function(opt) {
                    var option = document.createElement('option');
                    option.value = String(opt);
                    option.textContent = String(opt);
                    control.appendChild(option);
                });
            } else {
                control = document.createElement('input');
                control.type = 'text';
            }

            control.className = 'sys-agent-control';
            control.setAttribute('data-agent-case-index', String(index));
            control.setAttribute('data-agent-case-field', field);
            if (value !== undefined && value !== null) {
                control.value = String(value);
            }
            item.appendChild(control);
            return item;
        }

        function renderCasesSection(cases) {
            var list = Array.isArray(cases) ? cases : [];
            agentCasesSnapshot = list.map(function(item) {
                return {
                    title: String((item || {}).title || ''),
                    steps: String((item || {}).steps || ''),
                    expected: String((item || {}).expected || ''),
                    type: String((item || {}).type || '功能'),
                    design_method: String((item || {}).design_method || '场景法')
                };
            });

            var section = agentBuildSection('测试案例（' + list.length + '条）', '结构化视图');

            var note = document.createElement('div');
            note.className = 'sys-agent-note';
            note.textContent = '已切换结构化预览，可直接编辑标题、步骤、预期与类型。';
            section.appendChild(note);

            var insights = (agentData && agentData.insights) || {};
            var methodDist = insights && typeof insights.method_distribution === 'object' ? insights.method_distribution : {};
            var methodParts = Object.keys(methodDist).map(function (name) {
                return name + ' ' + methodDist[name] + '条';
            });
            if (methodParts.length) {
                var distNote = document.createElement('div');
                distNote.className = 'sys-agent-note muted';
                distNote.textContent = '设计方法分布：' + methodParts.join(' ｜ ');
                section.appendChild(distNote);
            }

            var layerDist = insights && typeof insights.layer_distribution === 'object' ? insights.layer_distribution : {};
            var layerOrder = ['主流程', '异常', '边界', '安全'];
            var layerParts = layerOrder.filter(function(name) {
                return Number(layerDist[name] || 0) > 0;
            }).map(function(name) {
                return name + ' ' + Number(layerDist[name] || 0) + '条';
            });
            if (layerParts.length) {
                var layerDistNote = document.createElement('div');
                layerDistNote.className = 'sys-agent-note muted';
                layerDistNote.textContent = '分层分布：' + layerParts.join(' ｜ ');
                section.appendChild(layerDistNote);
            }

            if (list.length > MAX_AGENT_CASES_EDIT) {
                var subNote = document.createElement('div');
                subNote.className = 'sys-agent-note muted';
                subNote.textContent = '当前共 ' + list.length + ' 条，界面仅展示前 ' + MAX_AGENT_CASES_EDIT + ' 条可编辑，剩余内容将按原结果保留写入。';
                section.appendChild(subNote);
            }

            var box = document.createElement('div');
            box.className = 'sys-agent-case-list';
            var maxRender = Math.min(list.length, MAX_AGENT_CASES_EDIT);

            for (var i = 0; i < maxRender; i++) {
                var one = list[i] || {};
                var card = document.createElement('div');
                card.className = 'sys-agent-case-item';

                var head = document.createElement('div');
                head.className = 'sys-agent-case-head';
                head.innerHTML = '<span class="sys-agent-case-index">案例 #' + (i + 1) + '</span>';
                card.appendChild(head);

                var form = document.createElement('div');
                form.className = 'sys-agent-form-grid';
                form.appendChild(createCaseField(i, 'title', '用例标题', 'text', one.title, true));
                form.appendChild(createCaseField(i, 'type', '用例类型', 'select', one.type || '功能', false, ['功能', '接口', '回归', '安全', '兼容', '性能']));
                form.appendChild(createCaseField(i, 'design_method', '设计方法', 'select', one.design_method || '场景法', false, ['场景法', '边界值', '等价类', '异常流', '状态迁移', '判定表', '接口契约', '安全测试']));
                form.appendChild(createCaseField(i, 'steps', '测试步骤', 'textarea', one.steps, true));
                form.appendChild(createCaseField(i, 'expected', '预期结果', 'textarea', one.expected, true));
                card.appendChild(form);

                box.appendChild(card);
            }

            if (list.length === 0) {
                var empty = document.createElement('div');
                empty.className = 'sys-agent-note muted';
                empty.textContent = '暂无可展示的测试案例。';
                box.appendChild(empty);
            }

            section.appendChild(box);
            return section;
        }

        function renderScriptSection(script) {
            var scriptData = script && typeof script === 'object' ? script : {};
            var filename = scriptData.filename || 'agent_test.py';
            var content = scriptData.content || '';

            var section = agentBuildSection('回归脚本（' + filename + '）', '可编辑');
            var ta = document.createElement('textarea');
            ta.id = 'agentField_script';
            ta.className = 'sys-agent-editor sys-agent-script-editor';
            ta.value = String(content || '');
            section.appendChild(ta);
            return section;
        }

        function agentRenderResult() {
            refs.sections.innerHTML = '';
            var meta = agentData.meta || {};
            var cases = Array.isArray(agentData.cases) ? agentData.cases : [];
            var insights = agentData.insights || {};

            refs.sections.appendChild(renderInsightsSection(insights));

            refs.sections.appendChild(renderMetaObjectSection('version', '版本信息', meta.version, [
                { field: 'name', label: '版本名称' },
                { field: 'date', label: '上线日期(YYYY-MM-DD)' },
                { field: 'desc', label: '版本说明', type: 'textarea', full: true }
            ]));

            refs.sections.appendChild(renderMetaObjectSection('requirement', '需求信息', meta.requirement, [
                { field: 'name', label: '需求名称' },
                { field: 'type', label: '需求类型' },
                { field: 'priority', label: '优先级', type: 'select', options: ['高', '中', '低'] },
                { field: 'desc', label: '需求描述', type: 'textarea', full: true }
            ]));

            refs.sections.appendChild(renderMetaObjectSection('plan', '测试计划', meta.plan, [
                { field: 'name', label: '计划名称' },
                { field: 'total', label: '计划案例数', type: 'number' },
                { field: 'date', label: '计划日期' },
                { field: 'desc', label: '计划说明', type: 'textarea', full: true }
            ]));

            refs.sections.appendChild(renderCasesSection(cases));

            renderAgentSummary();
            refs.resultWrap.style.display = 'block';
            refs.writeBtn.style.display = 'inline-flex';
            refs.resetBtn.style.display = 'inline-flex';
            updateWriteSummary(agentBuildWritePayload());
            setAgentDirty(false);
            refs.generateBtn.disabled = false;
            isGenerating = false;
        }

        function parseObjectSection(key) {
            var controls = refs.sections.querySelectorAll('[data-agent-key="' + key + '"][data-agent-field]');
            if (!controls.length) {
                return null;
            }
            var obj = {};
            controls.forEach(function(control) {
                var field = control.getAttribute('data-agent-field');
                if (!field) return;
                obj[field] = String(control.value || '').trim();
            });
            return obj;
        }

        function parseCasesSection() {
            var merged = agentCasesSnapshot.map(function(item) {
                return {
                    title: String((item || {}).title || ''),
                    steps: String((item || {}).steps || ''),
                    expected: String((item || {}).expected || ''),
                    type: String((item || {}).type || '功能'),
                    design_method: String((item || {}).design_method || '场景法')
                };
            });

            var controls = refs.sections.querySelectorAll('[data-agent-case-index][data-agent-case-field]');
            controls.forEach(function(control) {
                var index = Number(control.getAttribute('data-agent-case-index'));
                var field = control.getAttribute('data-agent-case-field');
                if (!Number.isFinite(index) || index < 0 || !field) return;
                if (!merged[index]) {
                    merged[index] = { title: '', steps: '', expected: '', type: '功能', design_method: '场景法' };
                }
                merged[index][field] = String(control.value || '').trim();
            });

            return merged.filter(function(item) {
                var title = String((item || {}).title || '').trim();
                var steps = String((item || {}).steps || '').trim();
                var expected = String((item || {}).expected || '').trim();
                return !!(title || steps || expected);
            });
        }

        function agentParseField(key) {
            if (key === 'script') {
                var scriptEl = document.getElementById('agentField_script');
                return scriptEl ? String(scriptEl.value || '') : '';
            }
            if (key === 'cases') {
                return parseCasesSection();
            }

            var obj = parseObjectSection(key);
            if (obj) return obj;

            var el = document.getElementById('agentField_' + key);
            if (!el) return null;
            try { return JSON.parse(el.value); } catch (e) { return el.value; }
        }


        function hasObjectValue(obj) {
            if (!obj || typeof obj !== 'object') return false;
            return Object.keys(obj).some(function(key) {
                return String(obj[key] == null ? '' : obj[key]).trim() !== '';
            });
        }

        function agentBuildWritePayload() {
            if (!agentData) {
                return {
                    version: null,
                    requirement: null,
                    plan: null,
                    cases: [],
                    script: '',
                    module: 'agent'
                };
            }

            return {
                version: agentParseField('version'),
                requirement: agentParseField('requirement'),
                plan: agentParseField('plan'),
                cases: agentParseField('cases'),
                script: '',
                module: (agentData.understanding || {}).module || 'agent',
                imported_file_meta: agentImportedFileMeta || null
            };
        }

        function updateWriteSummary(payload) {
            if (!refs.writeSummary) return;
            if (!agentData) {
                refs.writeSummary.textContent = '生成后可预览并确认写入';
                return;
            }

            var data = payload || agentBuildWritePayload();
            var caseCount = Array.isArray(data.cases) ? data.cases.length : 0;
            var versionReady = hasObjectValue(data.version) ? '1条' : '0条';
            var requirementReady = hasObjectValue(data.requirement) ? '1条' : '0条';
            var planReady = hasObjectValue(data.plan) ? '1条' : '0条';

            refs.writeSummary.textContent = '待写入：版本' + versionReady + '｜需求' + requirementReady + '｜计划' + planReady + '｜案例' + caseCount + '条';
        }

        function setAgentDirty(flag) {
            agentDirty = !!flag;
            if (refs.dirtyHint) {
                refs.dirtyHint.style.display = agentDirty ? 'inline-flex' : 'none';
            }
            if (refs.writeBtn) {
                refs.writeBtn.classList.toggle('is-dirty', agentDirty);
            }
        }


        function setAgentModeButtonActive(button, active) {
            if (!button) return;
            button.style.borderColor = active ? '#0f766e' : '#cbd5e1';
            button.style.background = active ? '#ecfeff' : '#fff';
            button.style.color = active ? '#0f766e' : '#334155';
            button.style.fontWeight = active ? '600' : '500';
        }

        function setAgentImportHint(textValue, type) {
            if (!refs.importHint) return;
            refs.importHint.textContent = String(textValue || '');
            if (type === 'error') {
                refs.importHint.style.color = '#dc2626';
            } else if (type === 'success') {
                refs.importHint.style.color = '#059669';
            } else {
                refs.importHint.style.color = '#64748b';
            }
        }

        function agentDocTypeLabel(value) {
            var key = String(value || '').trim().toLowerCase();
            if (key === 'api') return '接口文档';
            if (key === 'mixed') return '混合文档';
            if (key === 'requirement') return '需求文档';
            return '自动识别';
        }

        function switchAgentInputMode(mode) {
            agentInputMode = mode === 'import' ? 'import' : 'text';
            var isImport = agentInputMode === 'import';
            if (refs.importWrap) {
                refs.importWrap.style.display = isImport ? 'flex' : 'none';
            }
            setAgentModeButtonActive(refs.modeTextBtn, !isImport);
            setAgentModeButtonActive(refs.modeImportBtn, isImport);
        }

        function clearAgentImportedState(clearRequirementText) {
            agentImportedFileMeta = null;
            if (refs.fileInput) refs.fileInput.value = '';
            if (refs.fileName) refs.fileName.value = '';
            setAgentImportHint('支持导入 Word(.docx)、TXT、Markdown、HTML、JSON', 'info');
            if (refs.docTypeSelect && clearRequirementText) {
                refs.docTypeSelect.value = 'auto';
            }
            if (clearRequirementText && refs.requirement) {
                refs.requirement.value = '';
            }
        }

        function parseRequirementByFile(file) {
            if (!file) return;
            var fd = new FormData();
            fd.append('file', file);
            var selectedDocType = refs.docTypeSelect ? String(refs.docTypeSelect.value || 'auto') : 'auto';
            fd.append('doc_type', selectedDocType);

            if (refs.selectFileBtn) {
                refs.selectFileBtn.disabled = true;
                refs.selectFileBtn.textContent = '解析中...';
            }
            setAgentImportHint('正在解析文件内容，请稍候...', 'info');

            fetch('/api/test_agent/parse_requirement', {
                method: 'POST',
                body: fd
            }).then(function(resp){
                return resp.json().then(function(body){
                    if (!resp.ok || !body || !body.success) {
                        throw new Error((body && body.error) || ('HTTP ' + resp.status));
                    }
                    return body;
                });
            }).then(function(body){
                var requirementText = String(body.requirement || '').trim();
                if (!requirementText) {
                    throw new Error('导入内容为空，请检查文件内容');
                }
                agentImportedFileMeta = body.meta || {};
                if (refs.fileName) {
                    refs.fileName.value = String((agentImportedFileMeta && agentImportedFileMeta.filename) || file.name || '');
                }
                refs.requirement.value = requirementText;

                var resolvedType = String(body.doc_type || (agentImportedFileMeta && agentImportedFileMeta.doc_type) || '').trim();
                if (resolvedType && refs.docTypeSelect && selectedDocType === 'auto') {
                    refs.docTypeSelect.value = resolvedType;
                }

                var currentType = refs.docTypeSelect ? String(refs.docTypeSelect.value || selectedDocType) : selectedDocType;
                var hint = '导入成功，已填充需求内容（' + agentDocTypeLabel(currentType) + '）';
                if (agentImportedFileMeta && agentImportedFileMeta.truncated) {
                    var originalChars = Number(agentImportedFileMeta.original_chars || 0);
                    var keptChars = Number(agentImportedFileMeta.chars || 0);
                    if (originalChars > 0 && keptChars > 0 && originalChars > keptChars) {
                        hint += '（原文约' + originalChars + '字，当前载入' + keptChars + '字；建议按章节分批导入）';
                    } else {
                        hint += '（内容较长，当前仅载入部分内容；建议按章节分批导入）';
                    }
                }
                setAgentImportHint(hint, 'success');
                agentToast('导入成功，已填充需求内容', 'success');
            }).catch(function(err){
                agentImportedFileMeta = null;
                if (refs.fileName) refs.fileName.value = '';
                setAgentImportHint('导入失败：' + err.message, 'error');
                agentToast('导入失败：' + err.message, 'error');
            }).finally(function(){
                if (refs.selectFileBtn) {
                    refs.selectFileBtn.disabled = false;
                    refs.selectFileBtn.textContent = '选择文件';
                }
                if (refs.fileInput) refs.fileInput.value = '';
            });
        }

        function resetAgent(keepRequirement) {
            agentData = null;
            refs.sections.innerHTML = '';
            refs.summary.innerHTML = '';
            refs.resultWrap.style.display = 'none';
            refs.progressWrap.style.display = 'none';
            refs.log.innerHTML = '';
            refs.log.style.display = 'none';
            refs.writeBtn.style.display = 'none';
            refs.resetBtn.style.display = 'none';
            refs.generateBtn.disabled = false;
            if (refs.retryBtn) refs.retryBtn.style.display = 'none';
            refs.progressBar.style.width = '0%';
            refs.progressPct.textContent = '0%';
            refs.stageLabel.textContent = '准备中...';
            agentCurrentStage = 0;
            agentCurrentStageLabel = '准备中...';
            markAgentStage(0);
            isGenerating = false;
            agentCasesSnapshot = [];
            setAgentDirty(false);
            updateWriteSummary(null);
            if (!keepRequirement) {
                if (refs.requirement) refs.requirement.value = '';
                clearAgentImportedState(false);
                switchAgentInputMode('text');
            }
        }

        function openAgentModal() {
            agentModal.style.display = 'flex';
            document.body.classList.add('sys-agent-modal-open');
            setTimeout(function(){ refs.requirement.focus(); }, 30);
        }

        function closeAgentModal() {
            agentModal.style.display = 'none';
            document.body.classList.remove('sys-agent-modal-open');
        }

        refs.generateBtn.addEventListener('click', function() {
            if (isGenerating) return;
            var req = String(refs.requirement.value || '').trim();
            if (!req) {
                agentToast('请输入需求内容', 'warning');
                refs.requirement.focus();
                return;
            }
            resetAgent(true);
            refs.progressWrap.style.display = 'block';
            refs.generateBtn.disabled = true;
            if (refs.retryBtn) refs.retryBtn.style.display = 'none';
            isGenerating = true;
            agentAddLog('开始生成测试资产...');

            var payload = {
                requirement: req,
                input_mode: agentInputMode,
                source_name: agentImportedFileMeta ? String(agentImportedFileMeta.filename || '') : '',
                doc_type: refs.docTypeSelect ? String(refs.docTypeSelect.value || 'auto') : 'auto'
            };
            var collected = {};

            fetch('/api/test_agent/generate', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            }).then(function(resp) {
                if (!resp.ok || !resp.body || !resp.body.getReader) {
                    throw new Error('生成接口异常: HTTP ' + resp.status);
                }
                var reader = resp.body.getReader();
                var decoder = new TextDecoder('utf-8');
                var buffer = '';
                var streamFailed = false;

                function handleChunk(chunk) {
                    var lines = chunk.split('\n');
                    var evt = 'message';
                    var data = '';
                    lines.forEach(function(line) {
                        if (line.indexOf('event:') === 0) evt = line.slice(6).trim();
                        if (line.indexOf('data:') === 0) data += line.slice(5).trim();
                    });
                    if (!data) return;
                    var item;
                    try { item = JSON.parse(data); } catch (e) { return; }
                    if (evt === 'stage') {
                        agentSetProgress(item.progress, item.label, item.stage);
                    } else if (evt === 'log') {
                        agentAddLog(item);
                    } else if (evt === 'result' && item.key) {
                        collected[item.key] = item.data;
                    } else if (evt === 'error') {
                        streamFailed = true;
                        var stageNo = Number((item && item.stage) || agentCurrentStage || 0);
                        var stageLabel = String((item && item.label) || agentCurrentStageLabel || '').trim();
                        var errMsg = String((item && item.msg) || '未知错误');
                        var stagePrefix = stageNo ? ('[阶段' + stageNo + (stageLabel ? (' ' + stageLabel) : '') + '] ') : '';
                        agentAddLog('ERROR: ' + stagePrefix + errMsg);
                        if (item && item.suggestion) {
                            agentAddLog('建议: ' + String(item.suggestion));
                        }
                        if (stageLabel) {
                            refs.stageLabel.textContent = '失败：' + stageLabel;
                        }
                        refs.generateBtn.disabled = false;
                        isGenerating = false;
                        if (refs.retryBtn) refs.retryBtn.style.display = 'inline-flex';
                        if (Object.keys(collected).length) {
                            agentData = collected;
                            agentRenderResult();
                            agentAddLog('已保留已生成阶段结果，可先确认写入。');
                            agentToast('部分阶段失败，已保留可用结果。', 'warning');
                        } else {
                            agentToast('测试Agent生成失败：' + errMsg, 'error');
                        }
                    } else if (evt === 'done') {
                        agentData = collected;
                        agentAddLog('生成完成，请检查并确认写入。');
                        agentRenderResult();
                        if (refs.retryBtn) refs.retryBtn.style.display = 'none';
                        agentToast('测试资产已生成', 'success');
                    }
                }

                function pump() {
                    return reader.read().then(function(result) {
                        if (result.done) return;
                        buffer += decoder.decode(result.value, { stream: true });
                        var normalized = buffer.replace(/\r\n/g, '\n');
                        var idx;
                        while ((idx = normalized.indexOf('\n\n')) !== -1) {
                            var one = normalized.slice(0, idx);
                            normalized = normalized.slice(idx + 2);
                            handleChunk(one);
                            if (streamFailed) {
                                try { reader.cancel(); } catch (_) {}
                                return;
                            }
                        }
                        buffer = normalized;
                        return pump();
                    });
                }
                return pump();
            }).catch(function(err) {
                agentAddLog('请求失败: ' + err.message);
                refs.generateBtn.disabled = false;
                isGenerating = false;
                if (refs.retryBtn) refs.retryBtn.style.display = 'inline-flex';
                agentToast('生成请求失败：' + err.message, 'error');
            });
        });

        if (refs.retryBtn) {
            refs.retryBtn.addEventListener('click', function() {
                if (isGenerating) return;
                refs.generateBtn.click();
            });
        }

        refs.writeBtn.addEventListener('click', function() {
            if (!agentData) {
                agentToast('请先生成测试资产', 'warning');
                return;
            }
            var payload = agentBuildWritePayload();
            if (!Array.isArray(payload.cases) || !payload.cases.length) {
                agentToast('测试案例为空，无法写入', 'warning');
                return;
            }
            updateWriteSummary(payload);
            refs.writeBtn.disabled = true;
            fetch('/api/test_agent/write', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            }).then(function(resp){ return resp.json(); }).then(function(json){
                if (!json || !json.success) {
                    throw new Error((json && json.error) || '未知错误');
                }
                var detail = json.detail || {};
                var errs = json.errors || [];
                agentAddLog('写入完成: 版本=' + (detail.version || '跳过') + ' 需求=' + (detail.requirement || '跳过') + ' 计划=' + (detail.plan || '跳过') + ' 案例=' + (detail.cases || '0条'));
                if (detail.cases_file) {
                    agentAddLog('案例仓库路径: ' + detail.cases_file);
                }
                if (detail.requirement_attachment) {
                    agentAddLog('需求附件已挂载: ' + detail.requirement_attachment);
                }
                if (errs.length) {
                    errs.forEach(function(err){ agentAddLog('错误: ' + err); });
                    agentToast('部分写入失败，请查看日志。', 'warning');
                } else {
                    setAgentDirty(false);
                    updateWriteSummary(payload);
                    agentToast('测试资产写入成功', 'success');
                }
                refs.writeBtn.disabled = false;
                setTimeout(function(){ closeAgentModal(); }, 900);
            }).catch(function(err){
                refs.writeBtn.disabled = false;
                agentAddLog('写入失败: ' + err.message);
                agentToast('写入失败：' + err.message, 'error');
            });
        });


        if (refs.modeTextBtn) {
            refs.modeTextBtn.addEventListener('click', function() {
                switchAgentInputMode('text');
            });
        }
        if (refs.modeImportBtn) {
            refs.modeImportBtn.addEventListener('click', function() {
                switchAgentInputMode('import');
            });
        }
        if (refs.selectFileBtn && refs.fileInput) {
            refs.selectFileBtn.addEventListener('click', function() {
                refs.fileInput.click();
            });
        }
        if (refs.fileInput) {
            refs.fileInput.addEventListener('change', function(e) {
                var file = e && e.target && e.target.files ? e.target.files[0] : null;
                if (!file) return;
                switchAgentInputMode('import');
                parseRequirementByFile(file);
            });
        }
        if (refs.docTypeSelect) {
            refs.docTypeSelect.addEventListener('change', function() {
                if (refs.docTypeSelect.value !== 'auto') {
                    setAgentImportHint('已选择文档类型：' + agentDocTypeLabel(refs.docTypeSelect.value), 'info');
                } else {
                    setAgentImportHint('支持导入 Word(.docx)、TXT、Markdown、HTML、JSON', 'info');
                }
            });
        }

        switchAgentInputMode('text');
        clearAgentImportedState(false);

        refs.resetBtn.addEventListener('click', function() {
            resetAgent(false);
        });


        refs.sections.addEventListener('input', function(event) {
            if (!agentData) return;
            var target = event && event.target;
            if (!target || !target.matches) return;
            if (
                target.matches('[data-agent-key][data-agent-field]') ||
                target.matches('[data-agent-case-index][data-agent-case-field]') ||
                target.matches('#agentField_script')
            ) {
                setAgentDirty(true);
                updateWriteSummary(agentBuildWritePayload());
            }
        });

        agentBall.addEventListener('click', function() {
            openAgentModal();
        });
        refs.closeBtn.addEventListener('click', function() {
            closeAgentModal();
        });
        agentModal.addEventListener('click', function(e) {
            if (e.target === agentModal) closeAgentModal();
        });
        document.addEventListener('keydown', function(e){
            if (e.key === 'Escape' && agentModal.style.display === 'flex') closeAgentModal();
        });
    });
})();






