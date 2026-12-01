"""使用本机 Edge（无头模式，通过 CDP）对真实渲染的页面截图，用于报告。

前置：后端已在 127.0.0.1:8000 运行，且前端 dist 已挂载到 /app。
用法：python tools/capture_screenshots.py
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
OUT = PROJECT / "docs" / "screenshots"
PROFILE = PROJECT / "work" / "edge-profile"

EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]
BASE = "http://127.0.0.1:8000"
DEBUG_PORT = 9223
UA = "screenshot-agent/1.0"


def find_edge() -> str:
    for path in EDGE_CANDIDATES:
        if Path(path).exists():
            return path
    raise SystemExit("未找到 Edge 浏览器")


def http_json(url: str, method: str = "GET"):
    req = urllib.request.Request(url, method=method)
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


def api_post(path: str, payload: dict) -> dict:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(BASE + path, data=body, method="POST",
                                headers={"Content-Type": "application/json", "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))["data"]


def api_get(path: str) -> dict:
    req = urllib.request.Request(BASE + path, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))["data"]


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

        posts = api_get("/api/posts?section=trade&page_size=1")["items"]
        post_id = posts[0]["id"]
        alice = api_post("/api/auth/login", {"username": "alice", "password": "Campus@123"})
        admin = api_post("/api/auth/login", {"username": "admin", "password": "Admin@123"})

        async with websockets.connect(ws_url, max_size=40 * 1024 * 1024) as ws:
            cdp = CDP(ws)
            await cdp.call("Page.enable")
            await cdp.call("Runtime.enable")
            await cdp.call("Emulation.setDeviceMetricsOverride",
                           {"width": 1440, "height": 960, "deviceScaleFactor": 1, "mobile": False})

            async def login_as(tokens):
                await cdp.goto(f"{BASE}/app/", 2.0)
                expr = (f"localStorage.setItem('cw_access', {json.dumps(tokens['access_token'])});"
                        f"localStorage.setItem('cw_refresh', {json.dumps(tokens['refresh_token'])});'ok'")
                await cdp.evaluate(expr)

            async def logout():
                await cdp.goto(f"{BASE}/app/", 1.5)
                await cdp.evaluate("localStorage.clear();'ok'")

            await logout()
            await cdp.goto(f"{BASE}/app/#/login", 2.0)
            await cdp.shot(OUT / "01-login.png")

            await cdp.goto(f"{BASE}/app/#/home", 2.5)
            await cdp.shot(OUT / "02-home-feed.png")

            await cdp.goto(f"{BASE}/app/#/post/{post_id}", 2.5)
            await cdp.shot(OUT / "03-post-detail.png")

            await login_as(alice)
            await cdp.goto(f"{BASE}/app/#/home", 2.5)
            await cdp.shot(OUT / "04-student-home.png")

            await cdp.goto(f"{BASE}/app/#/create", 2.0)
            await cdp.shot(OUT / "05-post-create.png")

            await cdp.goto(f"{BASE}/app/#/match", 2.5)
            await cdp.shot(OUT / "06-match-center.png")

            await cdp.goto(f"{BASE}/app/#/messages", 2.5)
            await cdp.shot(OUT / "07-messages.png")

            await cdp.goto(f"{BASE}/app/#/deals", 2.0)
            await cdp.shot(OUT / "08-my-deals.png")

            await cdp.goto(f"{BASE}/app/#/profile", 2.5)
            await cdp.shot(OUT / "09-profile.png")

            await login_as(admin)
            await cdp.goto(f"{BASE}/app/#/admin", 3.5)
            await cdp.shot(OUT / "10-admin-dashboard.png")

            try:
                await cdp.evaluate(
                    "(()=>{const t=[...document.querySelectorAll('.el-tabs__item')]"
                    ".find(e=>e.textContent.includes('操作日志'));if(t)t.click();return 'clicked';})()")
                await asyncio.sleep(2.0)
                await cdp.evaluate(
                    "(()=>{const b=[...document.querySelectorAll('button')]"
                    ".find(e=>e.textContent.includes('校验哈希链'));if(b)b.click();return 'verify';})()")
                await asyncio.sleep(2.0)
                await cdp.shot(OUT / "11-admin-logs-verify.png")
            except Exception as exc:                       # noqa: BLE001
                print("logs screenshot skipped:", exc)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except Exception:
            proc.kill()


if __name__ == "__main__":
    asyncio.run(run())
