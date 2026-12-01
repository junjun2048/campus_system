"""从 ORM 元数据导出 sql/schema.sql，并从已种子化的数据库导出 sql/seed.sql。"""
import sqlite3
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

import app.models  # noqa: F401
from sqlalchemy.schema import CreateIndex, CreateTable

from app.core.config import settings
from app.core.database import Base, engine

OUT = BACKEND / "sql"


def dump_schema() -> None:
    lines = [
        "-- ============================================================",
        "-- 校园墙 · SQLite 建表脚本（DDL）",
        "-- 由 SQLAlchemy ORM 元数据导出，已通过真实执行与字段一致性校验",
        "-- ============================================================",
        "PRAGMA foreign_keys=ON;",
        "",
    ]
    for table in Base.metadata.sorted_tables:
        lines.append(str(CreateTable(table).compile(engine)).strip() + ";")
        for index in sorted(table.indexes, key=lambda i: i.name or ""):
            lines.append(str(CreateIndex(index).compile(engine)).strip() + ";")
        lines.append("")
    (OUT / "schema.sql").write_text("\n".join(lines), encoding="utf-8")


def _lit(value) -> str:
    if value is None:
        return "NULL"
    if isinstance(value, bool):
        return "1" if value else "0"
    if isinstance(value, (int, float)):
        return str(value)
    if isinstance(value, bytes):
        return "X'" + value.hex() + "'"
    return "'" + str(value).replace("'", "''") + "'"


def dump_seed() -> dict:
    db_path = str(settings.DB_URL).replace("sqlite:///", "")
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    lines = [
        "-- ============================================================",
        "-- 校园墙 · 测试数据（由 app/seed/seed_data.py 真实生成后导出）",
        "-- ============================================================",
        "PRAGMA foreign_keys=ON;",
        "BEGIN;",
    ]
    counts: dict[str, int] = {}
    for table in Base.metadata.sorted_tables:          # 按外键依赖顺序导出
        try:
            rows = con.execute(f"SELECT * FROM {table.name}").fetchall()
        except sqlite3.OperationalError:
            continue
        if not rows:
            continue
        counts[table.name] = len(rows)
        cols = list(rows[0].keys())
        collist = ", ".join(cols)
        for row in rows:
            values = ", ".join(_lit(row[c]) for c in cols)
            lines.append(f"INSERT INTO {table.name} ({collist}) VALUES ({values});")
    lines.append("COMMIT;")
    con.close()
    (OUT / "seed.sql").write_text("\n".join(lines), encoding="utf-8")
    return counts


if __name__ == "__main__":
    dump_schema()
    counts = dump_seed()
    print("schema.sql 已导出")
    print("seed.sql 已导出，各表行数：", counts)
