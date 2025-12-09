from datetime import datetime
from typing import Any

import bcrypt
from sqlalchemy import Boolean, Column, DateTime, Integer, String

from app import db


class User(db.Model):
    __tablename__ = "users"

    id: int = Column(Integer, primary_key=True)
    username: str = Column(String(80), unique=True, nullable=False)
    password_hash: str = Column(String(128), nullable=False)
    profile_photo: str = Column(String(255), nullable=True)
    status: str = Column(String(20), default="offline")
    is_admin: bool = Column(Boolean, default=False)
    is_active: bool = Column(Boolean, default=True)
    created_at: datetime = Column(DateTime, default=datetime.utcnow)
    last_seen: datetime = Column(DateTime, default=datetime.utcnow)

    def set_password(self, password: str) -> None:
        self.password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    def check_password(self, password: str) -> bool:
        return bcrypt.checkpw(password.encode(), self.password_hash.encode())

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "username": self.username,
            "profile_photo": self.profile_photo,
            "status": self.status,
            "is_admin": self.is_admin,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "last_seen": self.last_seen.isoformat() if self.last_seen else None,
        }
