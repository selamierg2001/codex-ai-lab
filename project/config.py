import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-me")
    SQLALCHEMY_DATABASE_URI: str = os.getenv("DATABASE_URL", "sqlite:///c2panel.db")
    SQLALCHEMY_TRACK_MODIFICATIONS: bool = False
    JWT_SECRET: str = os.getenv("JWT_SECRET", "another-change-me")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    JWT_EXP_DELTA: timedelta = timedelta(hours=12)
    SOCKET_CORS_ALLOWED_ORIGINS = os.getenv("SOCKET_CORS_ALLOWED_ORIGINS", "*").split(",")
