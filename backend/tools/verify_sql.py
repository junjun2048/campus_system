"""真实执行 sql/schema.sql + sql/seed.sql，并校验 ORM/DDL 字段一致性。"""
import json
import sqlite3
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

import app.models  # noqa: F401
from app.core.database import Base

SQL = BACKEND / "sql"
WORK = BACKEND.parent / "work"


def main() -> int:
    WORK.mkdir(parents=True, exist_ok=True)
    db_file = WORK / "sql_verify.db"
    for suffix in ("", "-wal", "-shm"):
        p = Path(str(db_file) + suffix)
        if p.exists():
            p.unlink()

    con = sqlite3.connect(str(db_file))
    con.executescript((SQL / "schema.sql").read_text(encoding="utf-8"))   # 真实执行 DDL
    con.executescript((SQL / "seed.sql").read_text(encoding="utf-8"))     # 真实执行种子数据

    report = {"ok": True, "tables": {}, "mismatches": []}
    for table in Base.metadata.sorted_tables:
        orm_cols = {c.name for c in table.columns}
        sql_cols = {row[1] for row in con.execute(f"PRAGMA table_info('{table.name}')").fetchall()}
        rows = con.execute(f"SELECT COUNT(*) FROM {table.name}").fetchone()[0]
        report["tables"][table.name] = {"columns": len(sql_cols), "rows": rows}
        if orm_cols != sql_cols:
            report["ok"] = False
            report["mismatches"].append({
                "table": table.name,
                "only_in_orm": sorted(orm_cols - sql_cols),
                "only_in_sql": sorted(sql_cols - orm_cols),
            })

    # 外键完整性检查
    fk_errors = con.execute("PRAGMA foreign_key_check;").fetchall()
    report["foreign_key_errors"] = len(fk_errors)
    if fk_errors:
        report["ok"] = False
    con.close()

    report["total_tables"] = len(report["tables"])
    report["total_rows"] = sum(t["rows"] for t in report["tables"].values())
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
