"""应用工厂，同时支持完整应用和单模块应用。"""
import asyncio
import contextlib
from collections.abc import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException

import app.models  # noqa: F401
from .core.config import settings
from .core.database import SessionLocal
from .core.errors import BizError
from .core.migrations import ensure_compatible_schema
from .infra.response import fail, ok
from .infra.security_headers import SecurityHeadersMiddleware
from .modules.registry import available_modules, load_all_modules, load_module


async def _expire_worker() -> None:
    from .services.admin_service import recover_credit
    from .services.post_service import expire_due
    from .services.trade_service import expire_stale_deals

    while True:
        db = SessionLocal()
        try:
            expire_due(db)
            expire_stale_deals(db)
            recover_credit(db)
        except Exception:
            db.rollback()
        finally:
            db.close()
        await asyncio.sleep(3600)


@contextlib.asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    ensure_compatible_schema()
    task = asyncio.create_task(_expire_worker()) if getattr(app.state, "background_jobs", False) else None
    try:
        yield
    finally:
        if task is not None:
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await task


def _configure(app: FastAPI) -> None:
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(BizError)
    async def _biz_error(_request: Request, exc: BizError):
        return fail(exc.code, exc.msg, exc.http_status)

    @app.exception_handler(RequestValidationError)
    async def _validation_error(_request: Request, exc: RequestValidationError):
        first = exc.errors()[0] if exc.errors() else {}
        loc = ".".join(str(x) for x in first.get("loc", []) if x != "body")
        return fail(4000, f"参数校验失败：{loc or ''} {first.get('msg', '')}".strip(), 422)

    @app.exception_handler(StarletteHTTPException)
    async def _http_error(_request: Request, exc: StarletteHTTPException):
        return fail(exc.status_code * 10, str(exc.detail), exc.status_code)

    @app.exception_handler(Exception)
    async def _unhandled(_request: Request, exc: Exception):
        if settings.DEBUG:
            return fail(5000, f"服务器内部错误：{exc}", 500)
        return fail(5000, "服务器内部错误", 500)


def create_application(module_key: str | None = None) -> FastAPI:
    if module_key is not None and module_key not in available_modules():
        raise ValueError(f"未知模块 {module_key}")

    specs = (load_module(module_key),) if module_key else load_all_modules()
    title = f"{settings.APP_NAME} - {specs[0].name}" if module_key else f"{settings.APP_NAME} API"

    app = FastAPI(
        title=title,
        version=settings.APP_VERSION,
        description="校园墙多分区信息撮合平台",
        lifespan=lifespan,
    )
    app.state.background_jobs = module_key is None
    app.state.module_key = module_key
    _configure(app)

    for spec in specs:
        for router in spec.routers:
            app.include_router(router, prefix="/api")

    @app.get("/api/health", tags=["系统"])
    def health():
        return ok({
            "app": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "env": settings.APP_ENV,
            "module": module_key or "all",
        })

    app.mount("/static", StaticFiles(directory=str(settings.STATIC_DIR)), name="static")
    dist = settings.STATIC_DIR / "app"
    if dist.exists():
        app.mount("/app", StaticFiles(directory=str(dist), html=True), name="app")

    @app.get("/", include_in_schema=False)
    def root():
        return RedirectResponse(url="/app/")

    return app

