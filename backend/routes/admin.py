from flask import Flask, Blueprint,request,jsonify
from flask_jwt_extended import jwt_manager,jwt_required,get_jwt_identity
from werkzeug.security import generate_password_hash ,check_password_hash
from models import User,db,ExaminerProfile,Course,Examination,Booking,ExaminationSlot


admin_api = Blueprint('admin_api',__name__,url_prefix='/api/admin')

def verify_admin_access():
    
    current_user_id = get_jwt_identity()
    
    user = User.query.get(int(current_user_id))
    
    if not user: 
        return jsonify({"error":"user profile not found"})
    
    if user.role != 'admin':
        return jsonify({"error": "Access forbidden, Admin privileges required."})
    
    return jsonify({"msg": "Admin Login Successful."}) 


@admin_api.route('/examiners',methods=['POST'])
def create_examiner():
    data = request.get_json()
    
    # check data is none or the required credentials are missing 
    
    if not data or not data.get("username") or not data.get("email") or not data.get("password"):
        return jsonify({"error": "Required Fields are missing."}),400
    
    # check for existing examiner with same details
    
    examiner_username = User.query.filter_by(username = data.get("username")).first()
    if examiner_username: 
        return jsonify({"error" : "Examiner With this username exist."}), 409
    
    examiner_email = User.query.filter_by(email = data.get("email")).first()
    if examiner_email: 
            return jsonify({"error" : "Examiner With this email exist."}), 409
    
    new_user = User(
        username=data['username'],
        email = data['email'],
        password = generate_password_hash(data['password']),
        role='examiner'
    )

    db.session.add(new_user)
    db.session.flush()
    
    new_examiner = ExaminerProfile(user_id = new_user.id, name=data['name'])
    
    db.session.add(new_examiner)
    db.session.commit()
    
    return jsonify({
        "message": "Examiner created successfully.",
        "examiner" : {
            'id' : new_user.id,
            'username' : new_user.username,
            'email' : new_user.email,
            "role" : new_user.role
        }
    }),201
@admin_api.route('/dashboard',methods=['GET'])
def dashboard():
    total_course = Course.query.count()
    return  jsonify({"total_course": total_course })
    