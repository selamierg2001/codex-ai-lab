from typing import Any

from flask import Blueprint, jsonify, request

from app import db, jwt_required
from models.user import User

users_bp = Blueprint("users", __name__)


@users_bp.route("", methods=["GET"])
@jwt_required(admin_only=True)
def list_users() -> Any:
    users = User.query.all()
    return jsonify([user.to_dict() for user in users])


@users_bp.route("/<int:user_id>", methods=["GET"])
@jwt_required()
def get_user(user_id: int) -> Any:
    user = User.query.get_or_404(user_id)
    if not request.current_user.is_admin and request.current_user.id != user.id:
        return jsonify({"error": "Forbidden"}), 403
    return jsonify(user.to_dict())


@users_bp.route("/<int:user_id>", methods=["PUT"])
@jwt_required()
def update_user(user_id: int) -> Any:
    user = User.query.get_or_404(user_id)
    data = request.get_json() or {}

    if request.current_user.is_admin:
        if "is_active" in data:
            user.is_active = bool(data["is_active"])
    elif request.current_user.id != user.id:
        return jsonify({"error": "Cannot modify other users"}), 403

    if "username" in data:
        user.username = data["username"]
    if "profile_photo" in data:
        user.profile_photo = data["profile_photo"]
    db.session.commit()
    return jsonify(user.to_dict())


@users_bp.route("/<int:user_id>", methods=["DELETE"])
@jwt_required(admin_only=True)
def delete_user(user_id: int) -> Any:
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({"status": "deleted"})
