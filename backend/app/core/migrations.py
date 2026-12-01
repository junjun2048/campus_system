"""SQLite 轻量兼容迁移。只添加新列，不删除或重写已有数据。"""
from sqlalchemy import inspect, text

from .database import Base, engine


def ensure_compatible_schema() -> None:
    Base.metadata.create_all(bind=engine)
    inspector = inspect(engine)
    changes = (
        ("carpools", "contact_enc", "TEXT NOT NULL DEFAULT ''"),
        ("carpool_signups", "contact_enc", "TEXT NOT NULL DEFAULT ''"),
        ("users", "email", "VARCHAR(128)"),
        ("users", "phone", "VARCHAR(32)"),
    )
    with engine.begin() as connection:
        for table, column, definition in changes:
            columns = {item["name"] for item in inspector.get_columns(table)}
            if column not in columns:
                connection.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {definition}"))
        connection.execute(text(
            "CREATE UNIQUE INDEX IF NOT EXISTS ix_users_email ON users(email) "
            "WHERE email IS NOT NULL"
        ))
        connection.execute(text(
            "CREATE UNIQUE INDEX IF NOT EXISTS ix_users_phone ON users(phone) "
            "WHERE phone IS NOT NULL"
        ))

