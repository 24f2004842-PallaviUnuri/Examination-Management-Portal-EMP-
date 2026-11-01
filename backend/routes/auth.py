from flask import Flask, Blueprint,request , jsonify
from flask_jwt_extended import jwt_manager,jwt_required,get_jwt_identity ,create_access_token
from werkzeug.security import generate_password_hash ,check_password_hash
from models import User

auth_api = Blueprint('auth_api',__name__,url_prefix='/api/auth')


@auth_api.route('/login', methods=['POST'])
def login():
    data = request.get_json()

    if not data or not data.get("username") or not data.get("password"): 
        return jsonify({"error": "Missing Username or Password."}), 400
    
    # Fetch the user record from data by username
    user = User.query.filter_by(username = data.get("username")).first()
    
    if not user or not check_password_hash(user.password, data.get("password")):
        return jsonify({"error" : "Invalid Credentials."})
    
    access_token = create_access_token(identity = str(user.id))
    
    return jsonify({
        "message": "Login Successful.",
        "access_token" : access_token ,
        "user" : {
            "id" : user.id,
            "username" : user.username,
            "email": user.email,
            "role": user.role
        }
    })