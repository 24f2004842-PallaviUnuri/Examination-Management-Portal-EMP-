
import os
from flask import Blueprint, request, jsonify, send_from_directory, current_app
from flask_jwt_extended import get_jwt_identity, jwt_required
from celery.result import AsyncResult

from models import db, User, Notification, AsyncJob
from utils.helper import role_required

jobs_api = Blueprint("jobs_api", __name__, url_prefix="/api/jobs")

def get_celery():
    return current_app.celery

@jobs_api.route("/export/results", methods=["POST"])
@role_required("student")
def trigger_student_export():
    """
    Student triggers an async export of their own exam
    booking + result history to CSV.

    Response:
        {
            "message": "Export started",
            "task_id": "abc123-..."   ← use this to poll status
        }
    """
    user_id = int(get_jwt_identity())

    celery = get_celery()

    task = celery.send_task(
        "tasks.exports.export_student_results",   # task name (must match registered name)
        args=[user_id]                             # arguments passed to the task function
    )
    db.session.add(AsyncJob(task_id=task.id, user_id=user_id))
    db.session.commit()

    return jsonify({
        "message": "Export started. You will be notified when it is ready.",
        "task_id": task.id
    }), 202   # 202 Accepted = "request accepted, processing asynchronously"

@jobs_api.route("/export/exam/<int:exam_id>", methods=["POST"])
@role_required("admin")
def trigger_exam_export(exam_id):
    """
    Admin triggers an async export of all booking records
    for a specific examination.

    Response: {task_id: "..."}
    """
    admin_id = int(get_jwt_identity())
    celery   = get_celery()

    task = celery.send_task(
        "tasks.exports.export_exam_bookings",
        args=[exam_id, admin_id]
    )
    db.session.add(AsyncJob(task_id=task.id, user_id=admin_id))
    db.session.commit()

    return jsonify({
        "message": f"Export for exam {exam_id} started.",
        "task_id": task.id
    }), 202

@jobs_api.route("/reports/monthly", methods=["POST"])
@role_required("admin")
def trigger_monthly_report():
    """
    Admin manually triggers the monthly examination report.
    Normally runs on the 1st of every month via Celery Beat.

    Response: {task_id: "..."}
    """
    celery = get_celery()

    task = celery.send_task(
        "tasks.reports.generate_monthly_report",
        args=[]
    )
    db.session.add(AsyncJob(task_id=task.id, user_id=int(get_jwt_identity())))
    db.session.commit()

    return jsonify({
        "message": "Monthly report generation started.",
        "task_id": task.id
    }), 202

@jobs_api.route("/status/<task_id>", methods=["GET"])
@jwt_required()
def get_task_status(task_id):
    """
    Poll the status of an async task by its task_id.

    Response when PENDING:
        {"state": "PENDING", "status": "Task is waiting to be processed"}

    Response when SUCCESS:
        {"state": "SUCCESS", "result": {"status": "success", "filename": "..."}}

    Response when FAILURE:
        {"state": "FAILURE", "error": "error message"}
    """
    user = User.query.get(int(get_jwt_identity()))
    if not user or user.account_status != "active":
        return jsonify({"error": "Account is not active."}), 403
    job = AsyncJob.query.filter_by(task_id=task_id, user_id=user.id).first()
    if not job:
        return jsonify({"error": "Task not found."}), 404

    celery = get_celery()

    task_result = AsyncResult(task_id, app=celery)

    state = task_result.state

    if state == "PENDING":
        response = {
            "state":  "PENDING",
            "status": "Task is waiting to be processed..."
        }

    elif state == "STARTED":
        response = {
            "state":  "STARTED",
            "status": "Task is currently running..."
        }

    elif state == "SUCCESS":
        if isinstance(task_result.result, dict) and task_result.result.get("filename"):
            job.filename = os.path.basename(task_result.result["filename"])
            db.session.commit()
        response = {
            "state":  "SUCCESS",
            "result": task_result.result
        }

    elif state == "FAILURE":
        response = {
            "state": "FAILURE",
            "error": str(task_result.result)   # result holds the exception
        }

    elif state == "RETRY":
        response = {
            "state":  "RETRY",
            "status": "Task is being retried..."
        }

    else:
        response = {
            "state":  state,
            "status": "Unknown state"
        }

    return jsonify(response), 200

@jobs_api.route("/download/<filename>", methods=["GET"])
@jwt_required()
def download_file(filename):
    
    user = User.query.get(int(get_jwt_identity()))
    if not user or user.account_status != "active":
        return jsonify({"error": "Account is not active."}), 403

    if not filename.endswith(".csv"):
        return jsonify({"error": "Invalid file type."}), 400

    safe_filename = os.path.basename(filename)

    owned_task = AsyncJob.query.filter_by(user_id=user.id, filename=safe_filename).first()
    if not owned_task:
        return jsonify({"error": "Export not found."}), 404

    export_folder = current_app.config["EXPORT_FOLDER"]

    full_path = os.path.join(export_folder, safe_filename)

    if not os.path.isfile(full_path):
        return jsonify({"error": "File not found or export not ready yet."}), 404

    return send_from_directory(
        export_folder,
        safe_filename,
        as_attachment=True,          # triggers "Save As" in browser
        download_name=safe_filename
    )

@jobs_api.route("/notifications", methods=["GET"])
@jwt_required()
def get_notifications():
   
    user_id  = int(get_jwt_identity())
    show_all = request.args.get("all", "false").lower() == "true"

    query = Notification.query.filter_by(user_id=user_id)

    if not show_all:
        query = query.filter_by(is_read=False)

    notifications = query.order_by(Notification.created_at.desc()).all()

    return jsonify({
        "notifications": [
            {
                "id":         n.id,
                "message":    n.message,
                "is_read":    n.is_read,
                "created_at": n.created_at.isoformat()
            }
            for n in notifications
        ],
        "unread_count": Notification.query.filter_by(
            user_id=user_id, is_read=False
        ).count()
    }), 200

@jobs_api.route("/notifications/<int:notif_id>/read", methods=["PUT"])
@jwt_required()
def mark_notification_read(notif_id):
    
    user_id = int(get_jwt_identity())

    notification = Notification.query.filter_by(
        id=notif_id,
        user_id=user_id
    ).first()

    if not notification:
        return jsonify({"error": "Notification not found."}), 404

    notification.is_read = True
    db.session.commit()

    return jsonify({"message": "Notification marked as read."}), 200
