# -*- coding: utf-8 -*-
import os
import re
import socket
import threading
import time
from pathlib import Path
from typing import Tuple

import requests
from flask import Response, jsonify, render_template, request

from services.ab_compare_tool.web import run_server

_SERVER_HOST = "127.0.0.1"
_SERVER_PORT = int(os.environ.get("AB_COMPARE_PORT", "19001"))
_START_LOCK = threading.Lock()
_SERVER_THREAD = None


def _is_server_alive(host: str = _SERVER_HOST, port: int = _SERVER_PORT, timeout: float = 0.2) -> bool:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        return sock.connect_ex((host, port)) == 0
    finally:
        sock.close()


def _server_defaults() -> Tuple[str, str, str, str]:
    project_root = Path(__file__).resolve().parents[2]
    reports_dir = project_root / "src" / "file" / "ai_compare_reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    default_a = str(project_root)
    default_b = str(project_root)
    output_base = str(reports_dir)
    default_sample_root = str(Path.home())
    return default_a, default_b, output_base, default_sample_root


def ensure_ab_compare_server() -> bool:
    global _SERVER_THREAD

    if _is_server_alive():
        return True

    with _START_LOCK:
        if _is_server_alive():
            return True

        if _SERVER_THREAD is None or not _SERVER_THREAD.is_alive():
            default_a, default_b, output_base, default_sample_root = _server_defaults()

            def _target() -> None:
                run_server(
                    host=_SERVER_HOST,
                    port=_SERVER_PORT,
                    default_a=default_a,
                    default_b=default_b,
                    output_base=output_base,
                    default_sample_root=default_sample_root,
                )

            _SERVER_THREAD = threading.Thread(target=_target, name="ab-compare-web", daemon=True)
            _SERVER_THREAD.start()

    for _ in range(40):
        if _is_server_alive(timeout=0.25):
            return True
        time.sleep(0.1)
    return False


def ab_compare_index():
    ready = ensure_ab_compare_server()
    return render_template(
        "deepseek-bid.html",
        compare_proxy_base="/ab-compare/",
        compare_ready=ready,
        compare_error="AI智能比对服务启动失败，请稍后重试。" if not ready else "",
    )


def proxy_ab_compare(subpath: str = ""):
    if request.method == "OPTIONS":
        return Response(status=204)

    if not ensure_ab_compare_server():
        return jsonify({"error": "AI智能比对服务未就绪"}), 503

    tail = subpath or ""
    target_url = f"http://{_SERVER_HOST}:{_SERVER_PORT}/{tail}"
    if request.query_string:
        target_url += "?" + request.query_string.decode("utf-8", errors="ignore")

    outbound_headers = {
        k: v
        for k, v in request.headers.items()
        if k.lower() not in {"host", "content-length", "connection", "accept-encoding"}
    }

    try:
        resp = requests.request(
            method=request.method,
            url=target_url,
            headers=outbound_headers,
            data=request.get_data(),
            cookies=request.cookies,
            allow_redirects=False,
            timeout=180,
        )
    except Exception as exc:
        return jsonify({"error": f"请求AI智能比对服务失败: {exc}"}), 502

    content_type = resp.headers.get("Content-Type", "")
    body = resp.content

    if "text/html" in content_type.lower():
        try:
            html_text = body.decode("utf-8", errors="ignore")
            html_text = html_text.replace('"/api/', '"/ab-compare/api/')
            html_text = html_text.replace("'/api/", "'/ab-compare/api/")

            if request.args.get("compact") == "1":
                html_text = re.sub(r"<h1[^>]*>.*?</h1>", "", html_text, flags=re.IGNORECASE | re.DOTALL)
                html_text = re.sub(
                    r"<title>\s*(?:A/B\s*(?:\u6df1\u5ea6\u6bd4\u5bf9\u5de5\u4f5c\u53f0|Compare\s*Workbench)|AI\u667a\u80fd\u6bd4\u5bf9)\s*</title>",
                    "<title>AI\u667a\u80fd\u6bd4\u5bf9</title>",
                    html_text,
                    flags=re.IGNORECASE,
                )
                compact_style = (
                    "<style id='compactProxyPatch'>"
                    "html,body{margin:0!important;padding:0!important;min-width:0!important;overflow-x:hidden!important;background:#fff!important;}"
                    ":root{--bg:#fff!important;--bg-soft:#fff!important;--panel:#fff!important;--primary-soft:#fff!important;--ok-soft:#fff!important;--danger-soft:#fff!important;--card-shadow:none!important;--card-shadow-soft:none!important;}"
                    "h1,.card h1{display:none!important;}"
                    ".wrap{width:100%!important;max-width:100%!important;margin:0!important;padding:8px!important;background:#fff!important;}"
                    ".card{margin:0!important;border:0!important;border-radius:0!important;box-shadow:none!important;padding:8px!important;overflow-x:hidden!important;background:#fff!important;}"
                    ".workspace-block,.metric,.scroll,.tree-scroll,.tree-body,.detail-meta,.history-scroll,.structured-panel,.structured-panel pre,table,th,td{background:#fff!important;background-image:none!important;box-shadow:none!important;}"
                    "</style>"
                )
                if "compactProxyPatch" not in html_text:
                    if "</head>" in html_text:
                        html_text = html_text.replace("</head>", compact_style + "</head>", 1)
                    else:
                        html_text = compact_style + html_text
            body = html_text.encode("utf-8")
        except Exception:
            pass

    excluded = {"content-encoding", "transfer-encoding", "connection", "content-length"}
    headers = [(k, v) for k, v in resp.headers.items() if k.lower() not in excluded]
    return Response(body, status=resp.status_code, headers=headers)


