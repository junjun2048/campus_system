"""校验前端 dist 是否被后端正确挂载并可被浏览器加载（HTTP 层真实校验）。

前置：后端已在 127.0.0.1:8000 运行。用法：python tools/verify_frontend.py
"""
import json
import re
import urllib.error
import urllib.request
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
PROJECT = BACKEND.parent
DIST = BACKEND / "static" / "app"
BASE = "http://127.0.0.1:8000"
UA = "verify-agent/1.0"


def get(path: str):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.status, resp.headers.get("Content-Type", ""), resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.headers.get("Content-Type", ""), exc.read()


def post(path: str, payload: dict, token: str | None = None):
    headers = {"Content-Type": "application/json", "User-Agent": UA}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(BASE + path, data=json.dumps(payload).encode(), method="POST",
                                headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode())


def main() -> int:
    report = {"ok": True, "checks": [], "assets": [], "api": {}}

    def check(name, cond, detail=""):
        report["checks"].append({"name": name, "ok": bool(cond), "detail": str(detail)})
        if not cond:
            report["ok"] = False

    # 1) dist 产物
    files = sorted(p for p in DIST.rglob("*") if p.is_file())
    total = sum(p.stat().st_size for p in files)
    check("dist 存在且非空", len(files) > 0, f"{len(files)} 个文件, {total/1024:.1f} KB")

    # 2) /app/ 返回 index.html 且包含挂载点
    status, ctype, body = get("/app/")
    html = body.decode("utf-8", "ignore")
    check("GET /app/ 返回 200", status == 200, status)
    check("/app/ 为 HTML", "text/html" in ctype, ctype)
    check("index.html 含 SPA 挂载点 #app", '<div id="app">' in html)
    check("index.html 含模块脚本", "type=\"module\"" in html or "type='module'" in html)

    # 3) 逐个资源可达
    refs = re.findall(r'(?:src|href)="\.?/?([^"]+\.(?:js|css))"', html)
    for ref in refs:
        st, ct, data = get("/app/" + ref.lstrip("./"))
        ok = st == 200 and len(data) > 0
        report["assets"].append({"ref": ref, "status": st, "type": ct, "bytes": len(data)})
        check(f"资源可加载 {ref}", ok, f"{st} {len(data)}B")

    # 4) CSS 内包含 Element Plus 特征，JS 内包含应用特征
    css = next((a for a in report["assets"] if a["ref"].endswith(".css")), None)
    if css:
        _, _, data = get("/app/" + css["ref"].lstrip("./"))
        check("样式包含 Element Plus", b"el-button" in data or b"--el-color-primary" in data)
    js_refs = [a["ref"] for a in report["assets"] if a["ref"].endswith(".js")]
    if js_refs:
        _, _, data = get("/app/" + js_refs[0].lstrip("./"))
        check("入口 JS 含应用标识", "校园墙".encode() in data or b"campus" in data.lower())

    # 5) 前端依赖的接口在真实服务上可用
    for path in ("/api/health", "/api/posts/sections", "/api/posts?page_size=1",
                 "/api/posts?section=trade&sort=hot"):
        st, _, data = get(path)
        payload = json.loads(data.decode())
        report["api"][path] = {"status": st, "code": payload.get("code")}
        check(f"接口可用 {path}", st == 200 and payload.get("code") == 0)

    # 6) 前端登录/读取流程（模拟浏览器将发起的请求）
    login = post("/api/auth/login", {"username": "alice", "password": "Campus@123"})
    check("登录接口返回双令牌", login["code"] == 0 and login["data"]["access_token"]
          and login["data"]["refresh_token"])
    token = login["data"]["access_token"]
    req = urllib.request.Request(BASE + "/api/users/me/stats", headers={"Authorization": f"Bearer {token}",
                                                                        "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=15) as resp:
        stats = json.loads(resp.read().decode())
    check("鉴权接口可用（个人统计）", stats["code"] == 0, stats.get("data"))

    print(json.dumps(report, ensure_ascii=False, indent=2))
    (BACKEND / ".." / "work" / "frontend_verify.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
