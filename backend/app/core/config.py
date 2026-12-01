"""全局配置。所有密钥均可由环境变量（前缀 CW_）覆盖，默认值为演示用途。"""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]        # -> backend/
STATIC_DIR = BASE_DIR / "static"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"), env_prefix="CW_", extra="ignore"
    )

    APP_NAME: str = "校园墙"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "dev"
    DEBUG: bool = True

    # 数据库（SQLite 单文件，WAL + 外键）
    DB_URL: str = f"sqlite:///{(BASE_DIR / 'campus_wall.db').as_posix()}"

    # ---- 密码技术 ----
    PASSWORD_PEPPER: str = "dev-pepper-change-me"
    CURRENT_PWD_SCHEME: int = 2          # 密码哈希方案版本号（配合无感升级）
    BCRYPT_ROUNDS: int = 12
    MASTER_KEY: str = "dev-master-key-change-me-please-32bytes"

    # JWT
    JWT_ISS: str = "campus-wall"
    JWT_AUD: str = "campus-wall-client"
    ACCESS_TOKEN_EXPIRE_MIN: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 14

    # 邮箱/短信验证码
    VERIFICATION_CODE_TTL_SECONDS: int = 300
    VERIFICATION_CODE_COOLDOWN_SECONDS: int = 60
    VERIFICATION_CODE_MAX_ATTEMPTS: int = 5
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = ""
    SMTP_USE_TLS: bool = True

    # 密码强度策略
    PWD_MIN_LEN: int = 8
    PWD_MAX_LEN: int = 64

    # 静态资源 / 上传
    STATIC_DIR: Path = STATIC_DIR
    UPLOAD_SUBDIR: str = "uploads"
    UPLOAD_MAX_MB: int = 5
    ALLOWED_IMAGE_EXT: tuple[str, ...] = (".png", ".jpg", ".jpeg", ".gif", ".webp")

    # 业务常量
    HANDOFF_CODE_DIGITS: int = 8         # 交易交接核验短码位数
    LOST_DEFAULT_DAYS: int = 30          # 失物招领默认挂牌天数

    CORS_ORIGINS: list[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]

    RATE_LIMIT_ENABLED: bool = True

    # 业务超时与信用分
    TRADE_RESERVE_TIMEOUT_HOURS: int = 48      # 预定后卖家迟迟不同意 → 自动取消
    TRADE_HANDOFF_TIMEOUT_DAYS: int = 7        # 同意后长期不交接 → 自动取消
    CREDIT_RECOVERY_DAYS: int = 30             # 无违规满 30 天恢复信用分
    CREDIT_RECOVERY_AMOUNT: int = 5


@lru_cache
def get_settings() -> Settings:
    s = Settings()
    if s.APP_ENV.lower() in {"prod", "production"}:
        insecure_values = {
            "CW_PASSWORD_PEPPER": s.PASSWORD_PEPPER,
            "CW_MASTER_KEY": s.MASTER_KEY,
        }
        for name, value in insecure_values.items():
            lowered = (value or "").lower()
            if lowered.startswith("dev-") or "change" in lowered or len(value) < 24:
                raise RuntimeError(f"{name} 在生产环境必须设置为足够长的随机值")
    (s.STATIC_DIR / s.UPLOAD_SUBDIR).mkdir(parents=True, exist_ok=True)
    (s.STATIC_DIR / "app").mkdir(parents=True, exist_ok=True)
    return s


settings = get_settings()
