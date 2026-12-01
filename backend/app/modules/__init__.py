"""校园墙业务模块注册入口。"""
from .registry import available_modules, load_all_modules, load_module

__all__ = ["available_modules", "load_all_modules", "load_module"]

