from datetime import datetime
from typing import Any

from flask import Blueprint, jsonify, request

from app import create_jwt, db
from models.user import User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register() -> Any:
    data = request.get_json() or {}
    username = data.get("username")
    password = data.get("password")
    is_admin = bool(data.get("is_admin", False))

    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"error": "Username already exists"}), 400

    user = User(username=username, created_at=datetime.utcnow(), last_seen=datetime.utcnow(), is_admin=is_admin)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    token = create_jwt(user)
    return jsonify({"token": token, "user": user.to_dict()})


@auth_bp.route("/login", methods=["POST"])
def login() -> Any:
    data = request.get_json() or {}
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "Username and password required"}), 400

    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid credentials"}), 401

    token = create_jwt(user)
    user.last_seen = datetime.utcnow()
    db.session.commit()
    return jsonify({"token": token, "user": user.to_dict()})
