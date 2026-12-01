"""检查 QQ 邮箱 SMTP 配置并发送一封测试邮件。"""
import argparse
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
BACKEND_DIR = TOOLS_DIR.parent
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.core.config import settings
from app.infra.verification_delivery import _send_email


def main() -> int:
    parser = argparse.ArgumentParser(description="检查校园墙 SMTP 配置")
    parser.add_argument("--to", default="", help="测试收件地址，默认发送到 CW_SMTP_FROM")
    args = parser.parse_args()

    if not settings.SMTP_USERNAME or not settings.SMTP_PASSWORD or not settings.SMTP_FROM:
        print("SMTP 配置不完整，请填写 backend/.env 中的 SMTP 用户名、授权码和发件地址。")
        return 1

    target = args.to.strip() or settings.SMTP_FROM
    print(f"正在通过 {settings.SMTP_HOST}:{settings.SMTP_PORT} 发送测试邮件...")
    _send_email(target, "123456", "reset")
    print(f"测试邮件已发送至 {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
