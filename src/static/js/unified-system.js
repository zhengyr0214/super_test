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
        'xmind.html': '测试案例执行',

        'bug.html': 'BUG 管理',
        'bug-bk.html': 'BUG 管理',
        'bank.html': '银行登记',
        'banben.html': '版本管理',
        'xuqiu.html': '需求管理',
        'testjihua.html': '测试计划',

        'robot.html': '自动化测试',
        'phone.html': '多窗口测试',
        'data_file.html': '新增数据文件',
        'sendkafka.html': '测试工具',
        'jiancha.html': '结果检查',

        'wiki.html': 'Wiki 文档中心',
        'ai.html': 'AI 客服',
        'deepseek.html': 'AI 测试案例生成',
        'deepseek-bk.html': 'AI 测试案例生成'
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
        if (!document.body || !document.body.classList.contains('sys-admin-page')) {
            return;
        }

        var leaf = getUrlLeaf(window.location.href);
        var contextText = PAGE_CONTEXT_MAP[leaf];
        if (!contextText) {
            return;
        }

        var header = document.querySelector('.sys-page-header, body > header, body > .header, .header');
        if (!header) {
            return;
        }

        var tag = header.querySelector('.sys-page-context');
        if (!tag) {
            tag = document.createElement('span');
            tag.className = 'sys-page-context';

            var heading = header.querySelector('.sys-page-title, h1, h2');
            if (heading && heading.parentNode) {
                heading.parentNode.insertBefore(tag, heading.nextSibling);
            } else {
                header.appendChild(tag);
            }
        }

        tag.textContent = contextText;
    }

    function shouldSkipButton(el) {
        if (!el) {
            return true;
        }
        var cls = (el.className || '').toLowerCase();
        if (cls.indexOf('tab-close') >= 0 || cls.indexOf('collapse-btn') >= 0 || cls.indexOf('close-user-info') >= 0 || cls.indexOf('entry-summary') >= 0) {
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
            'wiki.html': refineWikiPage
        };

        var refiner = refiners[leaf];
        if (typeof refiner === 'function') {
            refiner();
        }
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
        if (!isAiModuleSurface()) {
            patchFetch();
            patchXhr();
        }

        bridgeLegacyNotifications();
        classifyPageType();
        normalizeAdminLayout();
        normalizeShellLayout();

        standardizePageHeading();
        applyPageContextTag();
        runPageRefiner();
        applyFamilyLayout();
        normalizeButtons(document);
        normalizeTableToolbars();
        observeDynamicUi();

        addBackToTopButton();
        bindCopyActions();
        if (!isAiModuleSurface()) {
            bindAutoLoadingButton();
        }
        bindEscToClose();

        window.SysUI = Object.assign(window.SysUI || {}, {
            toast: toast,
            notify: toast,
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

        // 拦截内部导航，先铺白屏消除闪烁
        var whiteOverlay = document.createElement('div');
        whiteOverlay.style.cssText = 'position:fixed;inset:0;background:#fff;z-index:99999;';
        document.addEventListener('click', function(e) {
            var link = e.target.closest('a[href]');
            if (!link || link.host !== location.host || link.target) return;
            e.preventDefault();
            document.body.appendChild(whiteOverlay);
            location.href = link.href;
        });
    });
})();






