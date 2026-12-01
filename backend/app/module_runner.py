"""单模块启动入口。"""
import argparse

import uvicorn

from .factory import create_application
from .modules import available_modules


def main() -> None:
    parser = argparse.ArgumentParser(description="校园墙单模块服务")
    parser.add_argument("module", nargs="?", help="模块标识")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--list", action="store_true", help="列出可用模块")
    args = parser.parse_args()

    if args.list:
        print("\n".join(available_modules()))
        return
    if not args.module:
        parser.error("必须指定模块，或使用 --list 查看可选项")

    uvicorn.run(create_application(args.module), host=args.host, port=args.port)


if __name__ == "__main__":
    main()

