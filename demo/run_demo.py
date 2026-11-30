"""Run a live Kimi WebBridge autofill demo on demo/mock_portal.html and record demo/demo.gif."""

import http.server
import os
import socketserver
import sys
import threading
import time
from PIL import Image

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO_ROOT, ".agents", "skills", "resume-autofill", "scripts"))
import webbridge

SESSION = "kimi-demo-v2"
FRAMES = []


def capture_frame(duration_ms=700):
    res = webbridge.cmd("screenshot", {"format": "png"}, session=SESSION)
    path = (res.get("data") or {}).get("path")
    if res.get("ok") and path and os.path.exists(path):
        img = Image.open(path).convert("RGB")
        img.thumbnail((1000, 750))
        FRAMES.append((img, duration_ms))


def main():
    demo_dir = os.path.join(REPO_ROOT, "demo")
    os.chdir(demo_dir)

    handler = http.server.SimpleHTTPRequestHandler
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()

    url = f"http://127.0.0.1:{port}/mock_portal.html"
    print("Demo URL:", url)

    try:
        webbridge.cmd("navigate", {"url": url, "newTab": True, "group_title": "Kimi Demo"}, session=SESSION)
        time.sleep(1.5)
        capture_frame(900)

        steps = [
            ("#name", "fill", "张宇轩"),
            ("#gender", "select", "男"),
            ("#phone", "fill", "13800138000"),
            ("#email", "fill", "zhangyuxuan@example.edu.cn"),
            ("#degree", "select", "硕士"),
            ("#city", "fill", "杭州/上海/深圳"),
            ("#school", "fill", "江南工业大学"),
            ("#major", "fill", "软件工程"),
            ("#grad", "fill", "2026-06-30"),
            ("#gpa", "fill", "3.72/4.0（前15%）"),
            ("#company", "fill", "阿里云海科技有限公司"),
            ("#role", "fill", "后端开发实习生"),
            ("#desc", "fill", "参与高并发订单结算链路重构，引入本地多级缓存与 Redis 分片批处理，P99 延迟从 185ms 降至 42ms，单机 QPS 提升 2.6 倍；基于 RocketMQ 事务消息保障分布式事务零差错。"),
            ("#english", "fill", "CET-6（536分）/ JLPT N2"),
            ("#pref", "fill", "ISTJ / 22000+"),
            ("#self", "fill", "具备扎实的操作系统与分布式系统基础，有高并发交易链路与 Go 微服务网关实习经验，注重性能压测与线上稳定性。"),
        ]

        for idx, (sel, kind, val) in enumerate(steps):
            webbridge.eval_js(f"document.querySelector('{sel}')?.scrollIntoView({{block:'center'}})", session=SESSION)
            time.sleep(0.1)
            if kind == "fill":
                webbridge.cmd("fill", {"selector": sel, "value": val}, session=SESSION)
            else:
                webbridge.eval_js(
                    f"(() => {{ const s = document.querySelector('{sel}'); s.value = '{val}'; s.dispatchEvent(new Event('change', {{bubbles:true}})); }})()",
                    session=SESSION,
                )
            if idx % 2 == 1 or idx == len(steps) - 1:
                capture_frame(650)

        webbridge.eval_js("document.querySelector('#save-btn')?.scrollIntoView({block:'center'})", session=SESSION)
        time.sleep(0.2)
        webbridge.cmd("mouse_click", {"selector": "#save-btn"}, session=SESSION)
        time.sleep(0.3)
        capture_frame(1800)

        gif_path = os.path.join(demo_dir, "demo.gif")
        imgs = [f[0] for f in FRAMES]
        durations = [f[1] for f in FRAMES]
        imgs[0].save(
            gif_path,
            save_all=True,
            append_images=imgs[1:],
            duration=durations,
            loop=0,
            optimize=True,
        )
        print(f"Saved {gif_path} ({len(imgs)} frames, {os.path.getsize(gif_path)} bytes)")
        webbridge.cmd("mark_tab", {"keep": "deliverable"}, session=SESSION)
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    main()
