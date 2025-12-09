from datetime import datetime
from typing import Any

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app import db


class Message(db.Model):
    __tablename__ = "messages"

    id: int = Column(Integer, primary_key=True)
    sender_id: int = Column(Integer, ForeignKey("users.id"), nullable=False)
    receiver_id: int = Column(Integer, ForeignKey("users.id"), nullable=False)
    message_type: str = Column(String(20), default="text")
    payload: str = Column(String(500), nullable=False)
    created_at: datetime = Column(DateTime, default=datetime.utcnow)
    seen_at: datetime = Column(DateTime, nullable=True)

    sender = relationship("User", foreign_keys=[sender_id])
    receiver = relationship("User", foreign_keys=[receiver_id])

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "sender_id": self.sender_id,
            "receiver_id": self.receiver_id,
            "message_type": self.message_type,
            "payload": self.payload,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "seen_at": self.seen_at.isoformat() if self.seen_at else None,
        }
