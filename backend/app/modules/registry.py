"""按需加载业务模块，避免模块启动时引入无关路由。"""
from functools import lru_cache
from importlib import import_module

from .spec import ModuleSpec

MODULE_PATHS = {
    "accounts": "app.modules.accounts",
    "content": "app.modules.content",
    "trade": "app.modules.trade",
    "carpool": "app.modules.carpool",
    "activity": "app.modules.activity",
    "match": "app.modules.match",
    "communication": "app.modules.communication",
    "governance": "app.modules.governance",
    "system": "app.modules.system",
}


def available_modules() -> tuple[str, ...]:
    return tuple(MODULE_PATHS)


@lru_cache(maxsize=None)
def load_module(key: str) -> ModuleSpec:
    try:
        package = import_module(MODULE_PATHS[key])
    except KeyError as exc:
        choices = "、".join(available_modules())
        raise ValueError(f"未知模块 {key}，可选模块：{choices}") from exc
    return package.MODULE


def load_all_modules() -> tuple[ModuleSpec, ...]:
    return tuple(load_module(key) for key in available_modules())

