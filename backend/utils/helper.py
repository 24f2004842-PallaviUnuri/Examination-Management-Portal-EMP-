from flask_jwt_extended import jwt_required, get_jwt_identity
from functools import wraps
from flask import jsonify
from models import User

def role_required(required_role, allow_deactivated_examiner=False):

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

            may_finish_examiner_evaluations = (
                allow_deactivated_examiner
                and required_role == "examiner"
                and user.role == "examiner"
                and user.account_status == "deactivated"
            )
            if user.account_status != 'active' and not may_finish_examiner_evaluations:
                return jsonify({
                    "error": "Account is not active."
                }), 403

            return func(*args, **kwargs)

        return wrapper

    return decorator

