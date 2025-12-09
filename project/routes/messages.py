from datetime import datetime
from typing import Any, List

from flask import Blueprint, jsonify, request

from app import db, jwt_required, socketio
from models.message import Message
from models.user import User

messages_bp = Blueprint("messages", __name__)


def _broadcast_message(msg: Message) -> None:
    payload = msg.to_dict()
    socketio.emit("new_message", payload, room=f"user_{msg.receiver_id}")


@messages_bp.route("/send", methods=["POST"])
@jwt_required()
def send_message() -> Any:
    data = request.get_json() or {}
    receiver_id = data.get("receiver_id")
    message_type = data.get("message_type", "text")
    payload = data.get("payload", "")
    broadcast = bool(data.get("broadcast", False))

    if broadcast:
        if not request.current_user.is_admin:
            return jsonify({"error": "Only admin can broadcast"}), 403
        users = User.query.filter(User.id != request.current_user.id, User.is_active == True).all()  # noqa: E712
        messages: List[dict[str, Any]] = []
        for user in users:
            msg = Message(
                sender_id=request.current_user.id,
                receiver_id=user.id,
                message_type=message_type,
                payload=payload,
            )
            db.session.add(msg)
            db.session.flush()
            _broadcast_message(msg)
            messages.append(msg.to_dict())
        db.session.commit()
        return jsonify(messages)

    if not receiver_id:
        return jsonify({"error": "receiver_id required"}), 400

    msg = Message(
        sender_id=request.current_user.id,
        receiver_id=receiver_id,
        message_type=message_type,
        payload=payload,
    )
    db.session.add(msg)
    db.session.commit()
    _broadcast_message(msg)
    return jsonify(msg.to_dict())


@messages_bp.route("/inbox", methods=["GET"])
@jwt_required()
def inbox() -> Any:
    messages = (
        Message.query.filter_by(receiver_id=request.current_user.id)
        .order_by(Message.created_at.desc())
        .all()
    )
    return jsonify([m.to_dict() for m in messages])


@messages_bp.route("/conversation/<int:other_id>", methods=["GET"])
@jwt_required()
def conversation(other_id: int) -> Any:
    messages = (
        Message.query.filter(
            ((Message.sender_id == request.current_user.id) & (Message.receiver_id == other_id))
            | ((Message.sender_id == other_id) & (Message.receiver_id == request.current_user.id))
        )
        .order_by(Message.created_at.asc())
        .all()
    )
    return jsonify([m.to_dict() for m in messages])


@messages_bp.route("/seen", methods=["POST"])
@jwt_required()
def mark_seen() -> Any:
    data = request.get_json() or {}
    message_ids = data.get("message_ids", [])
    updated = []
    for msg_id in message_ids:
        message = Message.query.get(msg_id)
        if message and message.receiver_id == request.current_user.id:
            message.seen_at = datetime.utcnow()
            updated.append(message.id)
            _broadcast_message(message)
    db.session.commit()
    return jsonify({"updated": updated})
