from flask import Flask, Blueprint,request , jsonify
from flask_jwt_extended import jwt_manager,jwt_required,get_jwt_identity ,create_access_token
from werkzeug.security import generate_password_hash ,check_password_hash
from models import *

auth_api = Blueprint('auth_api',__name__,url_prefix='/api/auth')



@auth_api.route('/login', methods=['POST'])
def login():

    data = request.get_json()

    # Check required fields
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({"error": "Username and password are required."}), 400

    # Find user
    user = User.query.filter_by(username=data['username']).first()

    # Check username and password
    if not user or not check_password_hash(user.password, data['password']):
        return jsonify({"error": "Invalid username or password."}), 401

    # Check account status
    if user.account_status != 'active':
        return jsonify({"error": "Your account is not active."}), 403

    # Generate JWT token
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

    # 1. Get registration details
    username = data.get('username')
    email = data.get('email')
    password = data.get('password')
    name = data.get('name')

    # 2. Check required fields
    if not username or not email or not password or not name:
        return jsonify({
            'message': 'All fields are required'
        }), 400

    # 3. Check duplicate username
    existing_user = User.query.filter_by(username=username).first()

    if existing_user:
        return jsonify({
            'message': 'Username already exists'
        }), 409

    # 4. Check duplicate email
    existing_email = User.query.filter_by(email=email).first()

    if existing_email:
        return jsonify({
            'message': 'Email already registered'
        }), 409

    # 5. Hash password
    hashed_password = generate_password_hash(password)

    # 6. Create User
    new_user = User(
        username=username,
        email=email,
        password=hashed_password,
        role='student',
        account_status='active'
    )

    try:
        db.session.add(new_user)


        # 8. Save both records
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