"""测试夹具：使用独立数据库并写入种子数据。"""
import os
import sys
import tempfile
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))
TEST_DB = Path(tempfile.gettempdir()) / f"campus_wall_test_{os.getpid()}.db"
for suffix in ("", "-wal", "-shm"):
    p = Path(str(TEST_DB) + suffix)
    if p.exists():
        p.unlink()

os.environ["CW_DB_URL"] = f"sqlite:///{TEST_DB.as_posix()}"
os.environ["CW_PASSWORD_PEPPER"] = "test-pepper"
os.environ["CW_MASTER_KEY"] = "test-master-key-0123456789abcdef0123456789"
os.environ["CW_RATE_LIMIT_ENABLED"] = "false"
os.environ["CW_DEBUG"] = "true"
os.environ["CW_APP_ENV"] = "dev"
os.environ["CW_SMTP_HOST"] = ""
os.environ["CW_SMTP_USERNAME"] = ""
os.environ["CW_SMTP_PASSWORD"] = ""
os.environ["CW_SMTP_FROM"] = ""

import pytest

UA = "pytest-agent/1.0"
SEED_EMAILS = {
    "admin": "admin@campus-wall.local",
    "alice": "alice@campus-wall.local",
    "bob": "bob@campus-wall.local",
    "carol": "carol@campus-wall.local",
    "dave": "dave@campus-wall.local",
    "erin": "erin@campus-wall.local",
    "ming": "ming@campus-wall.local",
    "tao": "tao@campus-wall.local",
    "hao": "hao@campus-wall.local",
    "kai": "kai@campus-wall.local",
    "long": "long@campus-wall.local",
    "jing": "jing@campus-wall.local",
    "xin": "xin@campus-wall.local",
    "yuqi": "yuqi@campus-wall.local",
}


@pytest.fixture(scope="session")
def client():
    import app.models  # noqa: F401
    from app.core.database import Base, SessionLocal, engine
    from app.seed.seed_data import seed

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()

    from app.main import app
    from fastapi.testclient import TestClient

    with TestClient(app) as c:
        yield c


def auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}", "User-Agent": UA}


def login(client, identifier: str, password: str) -> dict:
    email = identifier if "@" in identifier else SEED_EMAILS.get(
        identifier, f"{identifier}@example.test",
    )
    resp = client.post("/api/auth/login",
                       json={"email": email, "password": password},
                       headers={"User-Agent": UA})
    assert resp.status_code == 200, resp.text
    return resp.json()["data"]


def pytest_sessionfinish(session, exitstatus):
    """Release and remove the per-process test database after pytest exits."""
    try:
        from app.core.database import engine

        engine.dispose()
    except Exception:
        pass
    for suffix in ("", "-wal", "-shm"):
        Path(str(TEST_DB) + suffix).unlink(missing_ok=True)
