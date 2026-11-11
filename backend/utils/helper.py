from flask_jwt_extended import jwt_required, get_jwt_identity
from functools import wraps
from flask import jsonify
from models import User


def role_required(required_role):

    def decorator(func):

        @wraps(func)
        @jwt_required()
        def wrapper(*args, **kwargs):

            user_id = get_jwt_identity()

            user = User.query.get(user_id)

            if not user or user.role != required_role:
                return jsonify({
                    "error": "Access denied."
                }), 403

            if user.account_status != 'active':
                return jsonify({
                    "error": "Account is not active."
                }), 403

            return func(*args, **kwargs)

        return wrapper

    return decorator


