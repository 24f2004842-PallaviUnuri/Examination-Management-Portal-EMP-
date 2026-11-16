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

from celery_app import make_celery
from celery_config import register_tasks
from utils.data_time import migrate_legacy_examination_times

import os

app = Flask(__name__)
app.config.from_object(Config)
if not app.config.get("JWT_SECRET_KEY"):
    raise RuntimeError("Set JWT_SECRET_KEY in the environment before starting EMP.")

os.makedirs(app.config["EXPORT_FOLDER"], exist_ok=True)

db.init_app(app)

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

jwt = JWTManager(app)

celery = make_celery(app)
app.celery = celery

register_tasks(celery)

app.register_blueprint(admin_api)
app.register_blueprint(auth_api)
app.register_blueprint(examiner_api)
app.register_blueprint(student_api)
app.register_blueprint(jobs_api)       

def seed_admin():
    email = app.config['ADMIN_EMAIL']
    username = app.config['ADMIN_USERNAME']
    password = app.config['ADMIN_PASSWORD']

    if not email:
        raise RuntimeError("Set ADMIN_EMAIL before initializing EMP.")

    if User.query.filter_by(email=email, role="admin").first():
        return

    if not password:
        raise RuntimeError("Set ADMIN_PASSWORD before creating the initial admin account.")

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
        migrate_legacy_examination_times(db.engine)
        with db.engine.begin() as connection:
            columns = {row["name"] for row in connection.exec_driver_sql("PRAGMA table_info(evaluation)").mappings()}
            if "published" not in columns:
                connection.exec_driver_sql("ALTER TABLE evaluation ADD COLUMN published BOOLEAN NOT NULL DEFAULT 0")
        seed_admin()
    app.run(debug=True)
