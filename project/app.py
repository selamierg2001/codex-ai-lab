from datetime import datetime
from functools import wraps
from typing import Any, Dict, Optional

import bcrypt
import jwt
from flask import Flask, jsonify, redirect, render_template, request, url_for
from flask_socketio import SocketIO, emit, join_room, leave_room
from flask_sqlalchemy import SQLAlchemy

from config import Config

app = Flask(__name__)
app.config.from_object(Config)
db = SQLAlchemy(app)
socketio = SocketIO(app, cors_allowed_origins=Config.SOCKET_CORS_ALLOWED_ORIGINS)


# Import models after db initialization to avoid circular imports
from models.user import User  # noqa: E402
from models.message import Message  # noqa: E402


@app.before_first_request
def create_tables() -> None:
    db.create_all()


def create_jwt(user: User) -> str:
    payload = {
        "user_id": user.id,
        "username": user.username,
        "is_admin": user.is_admin,
        "exp": datetime.utcnow() + Config.JWT_EXP_DELTA,
    }
    return jwt.encode(payload, Config.JWT_SECRET, algorithm=Config.JWT_ALGORITHM)


def decode_jwt(token: str) -> Optional[Dict[str, Any]]:
    try:
        return jwt.decode(token, Config.JWT_SECRET, algorithms=[Config.JWT_ALGORITHM])
    except jwt.PyJWTError:
        return None


def jwt_required(admin_only: bool = False):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            auth_header = request.headers.get("Authorization", "")
            if not auth_header.startswith("Bearer "):
                return jsonify({"error": "Missing token"}), 401
            token = auth_header.split(" ", 1)[1]
            payload = decode_jwt(token)
            if not payload:
                return jsonify({"error": "Invalid token"}), 401
            user = User.query.get(payload["user_id"])
            if not user or not user.is_active:
                return jsonify({"error": "Inactive or missing user"}), 403
            if admin_only and not user.is_admin:
                return jsonify({"error": "Admin required"}), 403
            request.current_user = user
            return func(*args, **kwargs)

        return wrapper

    return decorator


@app.route("/")
def root() -> Any:
    return redirect(url_for("login"))


@app.route("/login")
def login() -> Any:
    return render_template("login.html")


@app.route("/admin")
@jwt_required(admin_only=True)
def admin_dashboard() -> Any:
    return render_template("admin_dashboard.html")


@app.route("/dashboard")
@jwt_required()
def user_dashboard() -> Any:
    return render_template("user_dashboard.html")


@socketio.on("connect")
def handle_connect():
    token = request.args.get("token")
    payload = decode_jwt(token) if token else None
    if not payload:
        return False
    user = User.query.get(payload.get("user_id"))
    if not user:
        return False
    user.status = "online"
    user.last_seen = datetime.utcnow()
    db.session.commit()
    join_room(f"user_{user.id}")
    emit(
        "status_update",
        {"user_id": user.id, "status": user.status, "last_seen": user.last_seen.isoformat()},
        broadcast=True,
    )


@socketio.on("disconnect")
def handle_disconnect():
    token = request.args.get("token")
    payload = decode_jwt(token) if token else None
    if not payload:
        return
    user = User.query.get(payload.get("user_id"))
    if not user:
        return
    user.status = "offline"
    user.last_seen = datetime.utcnow()
    db.session.commit()
    leave_room(f"user_{user.id}")
    emit(
        "status_update",
        {"user_id": user.id, "status": user.status, "last_seen": user.last_seen.isoformat()},
        broadcast=True,
    )


@socketio.on("message_seen")
def handle_message_seen(data: Dict[str, Any]):
    message_id = data.get("message_id")
    token = request.args.get("token")
    payload = decode_jwt(token) if token else None
    if not payload:
        return
    message = Message.query.get(message_id)
    if message and message.receiver_id == payload.get("user_id"):
        message.seen_at = datetime.utcnow()
        db.session.commit()
        emit(
            "message_seen",
            {"message_id": message.id, "seen_at": message.seen_at.isoformat()},
            room=f"user_{message.sender_id}",
        )


# Register blueprints
from routes.auth import auth_bp  # noqa: E402
from routes.users import users_bp  # noqa: E402
from routes.messages import messages_bp  # noqa: E402

app.register_blueprint(auth_bp, url_prefix="/auth")
app.register_blueprint(users_bp, url_prefix="/users")
app.register_blueprint(messages_bp, url_prefix="/messages")


if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000)
