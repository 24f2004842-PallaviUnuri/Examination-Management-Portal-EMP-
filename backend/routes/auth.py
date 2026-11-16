from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from werkzeug.security import generate_password_hash, check_password_hash
from models import *

auth_api = Blueprint('auth_api',__name__,url_prefix='/api/auth')

@auth_api.route('/login', methods=['POST'])
def login():

    data = request.get_json()

    if not data or not data.get('username') or not data.get('password'):
        return jsonify({"error": "Username and password are required."}), 400

    user = User.query.filter_by(username=data['username']).first()

    if not user or not check_password_hash(user.password, data['password']):
        return jsonify({"error": "Invalid username or password."}), 401

    if user.account_status != 'active' and not (
        user.role == "examiner" and user.account_status == "deactivated"
    ):
        return jsonify({"error": "Your account is not active."}), 403

    access_token = create_access_token(
        identity=str(user.id)
    )

    return jsonify({
        "message": "Login successful.",
        "access_token": access_token,
        "user_id": user.id,
        "role": user.role
    }), 200
    
    
@auth_api.route('/register', methods=['POST'])
def register_student():

    data = request.get_json()

    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    name = data.get('name')

    if not username or not email or not password or not name:
        return jsonify({
            'message': 'All fields are required'
        }), 400

    existing_user = User.query.filter_by(username=username).first()

    if existing_user:
        return jsonify({
            'message': 'Username already exists'
        }), 409

    existing_email = User.query.filter_by(email=email).first()

    if existing_email:
        return jsonify({
            'message': 'Email already registered'
        }), 409

    hashed_password = generate_password_hash(password)

    new_user = User(
        username=username,
        email=email,
        password=hashed_password,
        role='student',
        account_status='active'
    )

    try:
        db.session.add(new_user)

        db.session.commit()

        return jsonify({
            'message': 'Student registered successfully',
            'student': {
                'id': new_user.id,
                'username': new_user.username,
                'email': new_user.email,
                'role': new_user.role
            }
        }), 201

    except Exception as e:
        db.session.rollback()

        return jsonify({
            'message': 'Registration failed',
            'error': str(e)
        }), 500
