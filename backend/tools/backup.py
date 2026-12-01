"""一键备份：数据库 + 上传图片 → backups/YYYYmmdd-HHMMSS/

用法：python tools/backup.py
"""
import shutil
from datetime import datetime
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
PROJECT = BACKEND.parent
SOURCE_DB = BACKEND / "campus_wall.db"
SOURCE_UPLOADS = BACKEND / "static" / "uploads"
BACKUP_ROOT = PROJECT / "backups"


def main() -> int:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    target = BACKUP_ROOT / stamp
    target.mkdir(parents=True, exist_ok=True)

    copied = []
    if SOURCE_DB.exists():
        shutil.copy2(SOURCE_DB, target / SOURCE_DB.name)
        copied.append(SOURCE_DB.name)
    # SQLite WAL 文件也一并备份，保证一致性
    for suffix in ("-wal", "-shm"):
        side = Path(str(SOURCE_DB) + suffix)
        if side.exists():
            shutil.copy2(side, target / side.name)
            copied.append(side.name)

    if SOURCE_UPLOADS.exists():
        shutil.copytree(SOURCE_UPLOADS, target / "uploads", dirs_exist_ok=True)
        copied.append("uploads/")

    (target / "README.txt").write_text(
        f"校园墙备份 {stamp}\n包含：{', '.join(copied) or '（无文件）'}\n"
        "恢复方式：把 campus_wall.db（含 -wal/-shm）与 uploads/ 复制回 backend/ 对应位置即可。\n",
        encoding="utf-8",
    )
    print(f"备份完成 → {target}")
    print("已包含：", ", ".join(copied) or "（无文件）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
