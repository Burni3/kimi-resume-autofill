"""UTF-8 safe Python client for Kimi Browser Extension (kimi-webbridge) on Windows/macOS/Linux."""

import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

DEFAULT_ADDR = os.environ.get("KIMI_WEBBRIDGE_ADDR", "127.0.0.1:10086")
DEFAULT_SESSION = os.environ.get("KIMI_WEBBRIDGE_SESSION", "resume-autofill")


def _base_url(addr=None):
    a = addr or DEFAULT_ADDR
    if not a.startswith("http://") and not a.startswith("https://"):
        a = "http://" + a
    return a.rstrip("/")


def status(addr=None, timeout=5):
    """Query daemon /status endpoint."""
    url = f"{_base_url(addr)}/status"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception as exc:
        return {"running": False, "error": str(exc)}


def cmd(action, args=None, session=None, addr=None, timeout=30):
    """Send a single UTF-8 JSON command to kimi-webbridge /command."""
    payload = {
        "action": action,
        "args": args or {},
        "session": session or DEFAULT_SESSION,
    }
    req = urllib.request.Request(
        f"{_base_url(addr)}/command",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def eval_js(code, session=None, addr=None):
    """Evaluate JavaScript in the current tab and return data.value."""
    res = cmd("evaluate", {"code": code}, session=session, addr=addr)
    if not res.get("ok"):
        raise RuntimeError(f"evaluate failed: {res}")
    return res["data"].get("value")


def attach_or_open(url, session=None, group_title="简历填写", addr=None):
    """Attach to an existing browser tab matching url, or open a new tab."""
    sess = session or DEFAULT_SESSION
    tabs_res = cmd("list_browser_tabs", {}, session=sess, addr=addr)
    if not tabs_res.get("ok"):
        raise RuntimeError(f"list_browser_tabs failed: {tabs_res}")
    tabs = tabs_res.get("data", {}).get("tabs", [])
    for tab in tabs:
        if tab.get("url") == url or (url in tab.get("url", "")):
            return cmd("attach_tab", {"tabId": tab["tabId"]}, session=sess, addr=addr)
    return cmd(
        "navigate",
        {"url": url, "newTab": True, "group_title": group_title},
        session=sess,
        addr=addr,
    )


def click_visible(selector, session=None, addr=None, delay=0.2):
    """Scroll an element to viewport center and click it with real pointer input."""
    eval_js(
        f"document.querySelector({json.dumps(selector)})?.scrollIntoView({{block:'center'}})",
        session=session,
        addr=addr,
    )
    time.sleep(delay)
    return cmd("mouse_click", {"selector": selector}, session=session, addr=addr)


def select_ant_option(selector, option_text, session=None, addr=None):
    """Open an Ant Design Select via real mouse click and select an option containing option_text."""
    click_visible(selector, session=session, addr=addr)
    time.sleep(0.4)
    return eval_js(
        f"""(() => {{
  const opts = Array.from(document.querySelectorAll('.ant-select-dropdown:not(.ant-select-dropdown-hidden) .ant-select-item-option'));
  const target = opts.find(o => o.innerText.includes({json.dumps(option_text, ensure_ascii=False)}));
  if (target) {{ target.click(); return 'selected:' + target.innerText.trim(); }}
  return 'not_found:' + opts.map(o => o.innerText.trim()).join('|');
}})()""",
        session=session,
        addr=addr,
    )


def main():
    if len(sys.argv) < 2:
        print("Usage: webbridge.py <status|action> [json_args] [session]")
        sys.exit(1)
    action = sys.argv[1]
    if action == "status":
        print(json.dumps(status(), ensure_ascii=False, indent=2))
        return
    args = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    session = sys.argv[3] if len(sys.argv) > 3 else DEFAULT_SESSION
    print(json.dumps(cmd(action, args, session=session), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
