"""本地图片上传：校验扩展名、大小与真实图片格式，存入 static/uploads。"""
import secrets
from pathlib import Path

from fastapi import UploadFile
from PIL import Image

from ..core.config import settings
from ..core.errors import BizError, ERR_PARAM


def save_image(file: UploadFile, subdir: str = "") -> str:
    if not file or not file.filename:
        raise BizError(ERR_PARAM, "未选择文件")

    ext = Path(file.filename).suffix.lower()
    if ext not in settings.ALLOWED_IMAGE_EXT:
        raise BizError(ERR_PARAM, f"仅支持图片格式：{', '.join(settings.ALLOWED_IMAGE_EXT)}")

    raw = file.file.read()
    if len(raw) > settings.UPLOAD_MAX_MB * 1024 * 1024:
        raise BizError(ERR_PARAM, f"图片不能超过 {settings.UPLOAD_MAX_MB} MB")

    target_dir = settings.STATIC_DIR / settings.UPLOAD_SUBDIR / subdir
    target_dir.mkdir(parents=True, exist_ok=True)
    name = f"{secrets.token_hex(16)}{ext}"     # CSPRNG 文件名，避免覆盖与猜测
    path = target_dir / name
    path.write_bytes(raw)

    try:
        with Image.open(path) as img:
            img.verify()                        # 确认真是图片
    except Exception:
        path.unlink(missing_ok=True)
        raise BizError(ERR_PARAM, "文件不是有效图片")

    rel = f"/static/{settings.UPLOAD_SUBDIR}/"
    if subdir:
        rel += f"{subdir}/"
    return rel + name
