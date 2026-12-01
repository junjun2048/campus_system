"""一键重建数据库并写入演示数据：python init_db.py"""
import app.models  # noqa: F401
from app.core.database import Base, SessionLocal, engine
from app.seed.seed_data import seed


def main() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        info = seed(db)
        print("初始化完成：", info)
    finally:
        db.close()


if __name__ == "__main__":
    main()
