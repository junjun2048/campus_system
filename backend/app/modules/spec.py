"""模块元数据定义。"""
from dataclasses import dataclass

from fastapi import APIRouter


@dataclass(frozen=True)
class ModuleSpec:
    """一个可独立挂载的业务模块。"""

    key: str
    name: str
    routers: tuple[APIRouter, ...]
    dependencies: tuple[str, ...] = ()

