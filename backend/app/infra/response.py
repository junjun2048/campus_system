"""统一响应封装：{code, msg, data}。"""
from typing import Any

from fastapi.responses import JSONResponse


def ok(data: Any = None, msg: str = "ok") -> dict:
    return {"code": 0, "msg": msg, "data": data}


def page(items: list, total: int, page_no: int, page_size: int, **extra) -> dict:
    payload = {
        "items": items,
        "total": total,
        "page": page_no,
        "page_size": page_size,
    }
    payload.update(extra)
    return payload


def fail(code: int, msg: str, http_status: int = 400) -> JSONResponse:
    return JSONResponse(status_code=http_status, content={"code": code, "msg": msg, "data": None})
