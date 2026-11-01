from flask import Flask,jsonify
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from werkzeug.security import generate_password_hash 
from config import Config
from models import User

from routes.admin import admin_api
from routes.auth import auth_api

from models import db


app = Flask(__name__)

app.config.from_object(Config)

db.init_app(app)
CORS(app)
jwt = JWTManager(app)


app.register_blueprint(admin_api)
app.register_blueprint(auth_api)

def seed_admin():
    
    email = app.config['ADMIN_EMAIL']
    username = app.config['ADMIN_USERNAME']
    password = app.config['ADMIN_PASSWORD']
    admin_email = User.query.filter_by(email = email).first()
    if admin_email:
            return jsonify({"error": "This email already exist."})
    admin_username = User.query.filter_by(username = username).first()
    if admin_username:
            return jsonify({"error": "Prebuilt Admin already exits. Skipping Initialization"})
        
    admin = User(
            username=username,
            email=email,
            password=generate_password_hash(str(password)),
            role='admin'
        )
    db.session.add(admin)
    db.session.commit()
    
    
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        seed_admin()
    app.run(debug=True)