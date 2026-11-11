from flask import Flask, jsonify
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from werkzeug.security import generate_password_hash
from config import Config
from models import User, db

from routes.admin import admin_api
from routes.auth import auth_api
from routes.examiner import examiner_api
from routes.student import student_api
from routes.jobs import jobs_api      


# Import the Celery factory and task registrar
from celery_app import make_celery
from celery_config import register_tasks

import os


# ===========================================================
# App Factory
# ===========================================================

app = Flask(__name__)
app.config.from_object(Config)

# Ensure the exports directory exists on startup
os.makedirs(app.config["EXPORT_FOLDER"], exist_ok=True)

# Initialize extensions
db.init_app(app)

# Enable CORS for Vue frontend
CORS(
    app,
    resources={
        r"/api/*": {
            "origins": [
                "http://localhost:5173",
                "http://127.0.0.1:5173"
            ]
        }
    },
    supports_credentials=True
)

# JWT
jwt = JWTManager(app)

# ===========================================================
# Celery — created here so tasks can import it
# ===========================================================
# IMPORTANT: We create the celery instance and attach it to the
# app object so it's accessible as app.celery everywhere.
celery = make_celery(app)
app.celery = celery

# Register tasks and Beat schedule
register_tasks(celery)

# Register blueprints
app.register_blueprint(admin_api)
app.register_blueprint(auth_api)
app.register_blueprint(examiner_api)
app.register_blueprint(student_api)
app.register_blueprint(jobs_api)       


def seed_admin():
    email = app.config['ADMIN_EMAIL']
    username = app.config['ADMIN_USERNAME']
    password = app.config['ADMIN_PASSWORD']

    if User.query.filter_by(email=email).first():
        return

    if User.query.filter_by(username=username).first():
        return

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
