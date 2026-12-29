"""一次性迁移：密码哈希只保留方案 2（HMAC-SHA256(pepper) + bcrypt），移除版本前缀。

背景：密码方案不再保留历史方案 1，库中无需再存 `$pwd2$` 版本前缀，统一为裸 bcrypt 摘要。
- `$pwd2$<bcrypt>` 直接去掉前 6 个字符即可，bcrypt 摘要不变，用户密码不受影响；
- 若存在 `$pwd1$` 历史哈希，因无法从 bcrypt 摘要反推明文，不能自动迁移，需重置密码；
- 同时把 sql/seed.sql 静态导出中的 `$pwd2$` 前缀一并去掉。

运行（在 backend 目录下）：
    .venv\\Scripts\\python.exe tools\\migrate_drop_pwd_scheme.py
"""
import shutil
import sqlite3
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
PREFIX = "$pwd2$"
LEGACY_PREFIX = "$pwd1$"


def migrate_database(db_path: Path) -> None:
    if not db_path.exists():
        print(f"跳过（文件不存在）：{db_path}")
        return

    # 先把 WAL 落盘，保证备份包含最新数据
    con = sqlite3.connect(db_path)
    con.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    con.close()

    backup = db_path.with_name(db_path.name + ".bak-pwd-scheme")
    shutil.copy2(db_path, backup)
    for suffix in ("-wal", "-shm"):
        side = Path(str(db_path) + suffix)
        if side.exists():
            shutil.copy2(side, Path(str(backup) + suffix))

    con = sqlite3.connect(db_path)
    try:
        rows = con.execute("SELECT id, username, password_hash FROM users").fetchall()
        migrated = legacy = 0
        for uid, username, stored in rows:
            if not stored:
                continue
            if stored.startswith(PREFIX):
                con.execute("UPDATE users SET password_hash = ? WHERE id = ?",
                            (stored[len(PREFIX):], uid))
                migrated += 1
            elif stored.startswith(LEGACY_PREFIX):
                legacy += 1
                print(f"  [警告] 用户 {username}(id={uid}) 仍是方案 1 哈希，无法逆向迁移，需重置密码")
        con.commit()
        print(f"{db_path.name}：去除版本前缀 {migrated} 条，方案 1 遗留 {legacy} 条；备份 {backup.name}")
    finally:
        con.close()

    # 用应用自身的校验逻辑验证演示账号（admin / Admin@123，其余 / Campus@123）
    try:
        sys.path.insert(0, str(BACKEND))
        from app.core.security import verify_password  # noqa: E402

        con = sqlite3.connect(db_path)
        failed = []
        for uid, username, stored in con.execute("SELECT id, username, password_hash FROM users"):
            demo_pwd = "Admin@123" if username == "admin" else "Campus@123"
            if not verify_password(demo_pwd, stored):
                failed.append(username)
        con.close()
        if failed:
            print(f"  [提示] 以下账号非演示默认密码（可能已自行修改），跳过校验：{', '.join(failed)}")
        else:
            print("  演示账号密码校验：全部通过")
    except Exception as exc:  # 校验仅为辅助，不影响迁移结果
        print(f"  跳过应用层校验：{exc}")


def normalize_seed_sql() -> None:
    seed_sql = BACKEND / "sql" / "seed.sql"
    if not seed_sql.exists():
        print("跳过 seed.sql（不存在）")
        return
    text = seed_sql.read_text(encoding="utf-8")
    count = text.count(PREFIX)
    if count == 0:
        print("seed.sql：无需处理")
        return
    seed_sql.write_text(text.replace(PREFIX, ""), encoding="utf-8")
    print(f"seed.sql：去除 {count} 处版本前缀")


if __name__ == "__main__":
    normalize_seed_sql()
    targets = [Path(sys.argv[1])] if len(sys.argv) > 1 else [
        BACKEND / "campus_wall.db",
        BACKEND / "test_campus_wall.db",
    ]
    for target in targets:
        migrate_database(target)
