from datetime import datetime
from os import getenv
from os.path import join
from pathlib import Path
from zoneinfo import ZoneInfo

Base_dir = Path(__file__).parent.parent
Env_path = join(Base_dir, '.env')


class Settings:
    ENV = getenv('ENV', 'dev').lower()
    DEBUG = getenv('DEBUG', 'true').lower() in ('1', 'true', 'yes')
    IS_PROD = ENV == 'prod' or not DEBUG

    DB_URL = getenv('DB_URL', "sqlite+aiosqlite:///./test.db")
    ADMIN_USERNAME = getenv('ADMIN_USERNAME')
    ADMIN_PASSWORD = getenv('ADMIN_PASSWORD')

    SECRET_KEY = getenv('SECRET_KEY', "change-me-in-env-jwt-secret-key-32b!")
    SESSION_SECRET_KEY = getenv('SESSION_SECRET_KEY', "change-me-in-env-session-secret")
    ADMIN_SECRET_KEY = getenv('ADMIN_SECRET_KEY', "change-me-in-env-admin-secret")
    HTTPS_ONLY = getenv('HTTPS_ONLY', 'true' if IS_PROD else 'false').lower() in ('1', 'true', 'yes')

    ACCESS_TOKEN_EXPIRE_MINUTES = int(getenv('ACCESS_TOKEN_EXPIRE_MINUTES', '60'))
    REFRESH_TOKEN_EXPIRE_DAYS = int(getenv('REFRESH_TOKEN_EXPIRE_DAYS', '7'))

    CORS_ORIGINS = [
        origin.strip()
        for origin in getenv('CORS_ORIGINS', "http://localhost:8000,http://127.0.0.1:8000").split(",")
        if origin.strip()
    ]


UZB_TZ = ZoneInfo("Asia/Tashkent")


def get_current_uzb_time() -> datetime:
    return datetime.now(UZB_TZ)
