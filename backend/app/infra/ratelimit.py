"""轻量内存限流（滑动窗口）。不引入 Redis 等中间件。"""
import time
from collections import defaultdict, deque

from fastapi import Request

from ..core.config import settings
from ..core.errors import BizError, ERR_FORBIDDEN

_HITS: dict[str, deque] = defaultdict(deque)


def _client_id(request: Request) -> str:
    fwd = request.headers.get("x-forwarded-for")
    if fwd:
        return fwd.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def limit(request: Request, bucket: str, max_calls: int, window_seconds: int) -> None:
    if not settings.RATE_LIMIT_ENABLED:
        return
    key = f"{bucket}:{_client_id(request)}"
    now = time.time()
    q = _HITS[key]
    while q and now - q[0] > window_seconds:
        q.popleft()
    if len(q) >= max_calls:
        raise BizError(ERR_FORBIDDEN, "操作过于频繁，请稍后再试", http_status=429)
    q.append(now)
