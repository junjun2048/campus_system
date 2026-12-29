"""补拍注册页与登录页截图（与既有 shots/ 截图同一口径：1440 CSS 宽、DPR 2）。

前置：后端已在 127.0.0.1:8000 运行。
用法：python tools/capture_auth.py
"""
import asyncio
import base64
import json
import subprocess
import time
import urllib.request
from pathlib import Path

import websockets

BACKEND = Path(__file__).resolve().parents[1]
PROJECT = BACKEND.parent
OUT = PROJECT / "shots"
PROFILE = PROJECT / "work" / "edge-profile-auth"

EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]
BASE = "http://127.0.0.1:8000"
DEBUG_PORT = 9225


def find_edge() -> str:
    for path in EDGE_CANDIDATES:
        if Path(path).exists():
            return path
    raise SystemExit("未找到 Edge 浏览器")


def http_json(url: str):
    with urllib.request.urlopen(url, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


class CDP:
    def __init__(self, ws):
        self.ws = ws
        self.seq = 0

    async def call(self, method: str, params: dict | None = None):
        self.seq += 1
        mid = self.seq
        await self.ws.send(json.dumps({"id": mid, "method": method, "params": params or {}}))
        while True:
            msg = json.loads(await self.ws.recv())
            if msg.get("id") == mid:
                return msg

    async def evaluate(self, expr: str):
        return await self.call("Runtime.evaluate", {"expression": expr, "awaitPromise": True})

    async def goto(self, url: str, wait: float = 2.5):
        await self.call("Page.navigate", {"url": url})
        await asyncio.sleep(wait)

    async def shot(self, path: Path):
        res = await self.call("Page.captureScreenshot",
                              {"format": "png", "captureBeyondViewport": True})
        path.write_bytes(base64.b64decode(res["result"]["data"]))
        print("saved", path.name)


FILL_JS = """
(() => {
  const pairs = %s;
  const setter = Object.getOwnPropertyDescriptor(window.HTMLInputElement.prototype, 'value').set;
  const inputs = [...document.querySelectorAll('input')];
  pairs.forEach(([idx, val]) => {
    const el = inputs[idx];
    if (!el) return;
    setter.call(el, val);
    el.dispatchEvent(new Event('input', { bubbles: true }));
    el.dispatchEvent(new Event('change', { bubbles: true }));
    el.blur();
  });
  document.activeElement && document.activeElement.blur();
  return inputs.length;
})()
"""


async def run():
    OUT.mkdir(parents=True, exist_ok=True)
    PROFILE.mkdir(parents=True, exist_ok=True)
    edge = find_edge()

    proc = subprocess.Popen([
        edge, "--headless=new", f"--remote-debugging-port={DEBUG_PORT}",
        f"--user-data-dir={PROFILE}", "--no-first-run", "--no-default-browser-check",
        "--disable-gpu", "--hide-scrollbars", "--window-size=1440,960", "about:blank",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    try:
        targets = None
        for _ in range(40):
            try:
                targets = http_json(f"http://127.0.0.1:{DEBUG_PORT}/json/list")
                if targets:
                    break
            except Exception:
                time.sleep(0.5)
        if not targets:
            raise SystemExit("CDP 未就绪")
        ws_url = next(t["webSocketDebuggerUrl"] for t in targets if t["type"] == "page")

        async with websockets.connect(ws_url, max_size=40 * 1024 * 1024) as ws:
            cdp = CDP(ws)
            await cdp.call("Page.enable")
            await cdp.call("Runtime.enable")
            await cdp.call("Emulation.setDeviceMetricsOverride",
                           {"width": 1440, "height": 960, "deviceScaleFactor": 2, "mobile": False})

            await cdp.goto(f"{BASE}/app/", 2.0)
            await cdp.evaluate("localStorage.clear();'ok'")

            # 注册页：填写用户名、昵称、邮箱、密码
            await cdp.goto(f"{BASE}/app/#/register", 2.5)
            await cdp.evaluate(FILL_JS % json.dumps([
                [0, "chenyu2026"], [1, "陈宇"], [2, "chenyu@example.com"],
                [3, "13800001234"], [4, "Campus@2026"]], ensure_ascii=False))
            await asyncio.sleep(0.8)
            await cdp.shot(OUT / "register.png")

            # 登录页：填写邮箱与密码
            await cdp.goto(f"{BASE}/app/#/login", 2.5)
            await cdp.evaluate(FILL_JS % json.dumps([
                [0, "chenyu@example.com"], [1, "Campus@2026"]], ensure_ascii=False))
            await asyncio.sleep(0.8)
            await cdp.shot(OUT / "login.png")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except Exception:
            proc.kill()


if __name__ == "__main__":
    asyncio.run(run())