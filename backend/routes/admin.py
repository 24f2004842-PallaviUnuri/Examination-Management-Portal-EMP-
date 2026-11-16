from flask import Blueprint, request, jsonify, current_app
from werkzeug.security import generate_password_hash
from datetime import datetime
from models import *
from utils.helper import role_required
from utils.data_time import now_utc, parse_datetime, refresh_examination_status
from utils.cache import cache_get, cache_set, cache_delete

admin_api = Blueprint("admin_api", __name__, url_prefix="/api/admin")

@admin_api.route("/dashboard", methods=["GET"])
@role_required("admin")
def dashboard():

    try:
        total_courses = Course.query.count()
        recent_courses = Course.query.order_by(Course.id.desc()).limit(5).all()

        total_examinations = Examination.query.count()

        total_examiners = User.query.filter_by(role="examiner").count()

        total_students = User.query.filter_by(role="student").count()

        total_slots = ExaminationSlot.query.count()

        total_bookings = Booking.query.count()

        bookings_by_exam = []
        for exam in Examination.query.all():
            booking_count = (
                Booking.query.join(ExaminationSlot)
                .filter(
                    ExaminationSlot.examination_id == exam.id,
                    Booking.status.in_(["booked", "completed"]),
                )
                .count()
            )
            bookings_by_exam.append({"exam": exam.name, "count": booking_count})
        bookings_by_exam.sort(key=lambda item: item["count"], reverse=True)

        now = now_utc()
        monthly_participation = []
        for offset in range(5, -1, -1):
            month_index = now.month - offset
            year = now.year + (month_index - 1) // 12
            month = (month_index - 1) % 12 + 1
            start = datetime(year, month, 1)
            next_year = year + (month == 12)
            next_month = 1 if month == 12 else month + 1
            end = datetime(next_year, next_month, 1)
            monthly_participation.append({
                "month": start.strftime("%b %Y"),
                "count": Booking.query.filter(
                    Booking.booking_date >= start,
                    Booking.booking_date < end,
                    Booking.status.in_(["booked", "completed"]),
                ).count(),
            })

        evaluations = (
            db.session.query(Evaluation.total_marks, Examination.max_marks)
            .join(Booking, Evaluation.booking_id == Booking.id)
            .join(ExaminationSlot, Booking.slot_id == ExaminationSlot.id)
            .join(Examination, ExaminationSlot.examination_id == Examination.id)
            .filter(Evaluation.status == "completed", Evaluation.total_marks.isnot(None))
            .all()
        )
        pass_fail = {"pass": 0, "fail": 0}
        for marks, max_marks in evaluations:
            if max_marks and marks / max_marks >= 0.4:
                pass_fail["pass"] += 1
            else:
                pass_fail["fail"] += 1

        return (
            jsonify(
                {
                    "total_courses": total_courses,
                    "recent_courses": [
                        {
                            "id": course.id,
                            "code": course.code,
                            "name": course.name,
                            "description": course.description,
                            "status": course.status,
                        }
                        for course in recent_courses
                    ],
                    "total_examinations": total_examinations,
                    "total_examiners": total_examiners,
                    "total_students": total_students,
                    "total_slots": total_slots,
                    "total_bookings": total_bookings,
                    "bookings_by_exam": bookings_by_exam[:10],
                    "monthly_participation": monthly_participation,
                    "pass_fail": pass_fail,
                    "pass_threshold_percent": 40,
                }
            ),
            200,
        )

    except Exception:
        current_app.logger.exception("Dashboard API failed")

        return jsonify({"error": "Unable to fetch dashboard statistics"}), 500

@admin_api.route("/course")
@role_required("admin")
def get_courses():
    cache_key = "admin_courses"
    cached = cache_get(cache_key)
    if cached is not None:
        return jsonify(cached), 200

    courses = Course.query.all()
    course_list = []
    for course in courses:
        course_list.append(
            {
                "id": course.id,
                "code": course.code,
                "name": course.name,
                "description": course.description,
                "status": course.status,
            }
        )

    response_data = {"course": course_list}
    cache_set(cache_key, response_data, ttl=300)
    return jsonify(response_data), 200

@admin_api.route("/course/<int:courseId>",methods=['GET'])
@role_required("admin")
def get_one_course(courseId):

    course = Course.query.get(courseId)
    if not course : 
        return jsonify({
            "message": "Request Course Does not exist."
        }), 400

    return jsonify(
        {
            "message": "Requested Course",
            "course": {
                "id": course.id,
                "code": course.code,
                "name": course.name,
                "description": course.description,
                "status": course.status,
            }
        }
    ), 200

@admin_api.route("/course", methods=["POST"])
@role_required("admin")
def create_course():

    data = request.get_json()

    if not data or not data.get("name") or not data.get("code"):
        return jsonify({"error": "Required Fields are missing."}), 400

    existing_course = Course.query.filter_by(code=data.get("code")).first()

    if existing_course:
        return jsonify({"error": "Course with this code already exists."}), 409

    new_course = Course(
        name=data["name"],
        code=data["code"],
        description=data.get("description", ""),
        status=data.get("status", "active"),
    )

    db.session.add(new_course)
    db.session.commit()
    cache_delete("admin_courses")
    cache_delete("student_available_exams")

    return (
        jsonify(
            {
                "message": "Course created successfully.",
                "course": {
                    "id": new_course.id,
                    "name": new_course.name,
                    "code": new_course.code,
                    "description": new_course.description,
                    "status": new_course.status,
                },
            }
        ),
        201,
    )

@admin_api.route("/course/<int:course_id>", methods=["PUT"])
@role_required("admin")
def update_course(course_id):

    data = request.get_json()

    course = Course.query.get(course_id)
    if not course:
        return jsonify({"error": "Course not found."}), 404

    required_fields = ["name", "code", "description", "status"]

    for field in required_fields:
        if not data.get(field):
            return jsonify({"error": f"{field} is required and cannot be empty."}), 400

    course.name = data["name"]
    course.code = data["code"]
    course.description = data["description"]
    course.status = data["status"]

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()

        return jsonify({"error": "Unable to update course."}), 500
    cache_delete("admin_courses")
    cache_delete("student_available_exams")
    return jsonify(
        {
            "message": "Course Updated successfully.",
            "course": {
                "id": course.id,
                "name": course.name,
                "code": course.code,
                "description": course.description,
                "status": course.status,
            },
        }
    )

@admin_api.route("/course/<int:course_id>", methods=["DELETE"])
@role_required("admin")
def delete_course(course_id):

    course = Course.query.get(course_id)

    if not course:
        return jsonify({
            "error": "Course not found."
        }), 404

    try:
        db.session.delete(course)
        db.session.commit()
        cache_delete("admin_courses")
        cache_delete("student_available_exams")

        return jsonify({
            "message": "Course deleted successfully."
        }), 200

    except Exception:
        db.session.rollback()

        return jsonify({
            "error": "Unable to delete course."
        }), 500

@admin_api.route("/examinations", methods=["POST"])
@role_required("admin")
def create_examination():

    data = request.get_json()

    required_fields = [
        "name",
        "course_id",
        "exam_type",
        "duration",
        "max_marks",
        "slot_creation_start",
        "slot_creation_end",
        "slot_booking_start",
        "slot_booking_end",
    ]

    for field in required_fields:
        if not data.get(field):
            return jsonify({"error": f"{field} is required and cannot be empty."}), 400

    course = Course.query.get(data.get("course_id"))

    if not course:
        return jsonify({"error": "Selected course does not exist."}), 404

    allowed_types = ["viva", "practical", "project_demo", "assessment"]

    if data.get("exam_type") not in allowed_types:
        return jsonify({"error": "Invalid examination type."}), 400

    try:
        duration = int(data.get("duration"))
        max_marks = int(data.get("max_marks"))

        creation_start = parse_datetime(data["slot_creation_start"])
        creation_end = parse_datetime(data["slot_creation_end"])

        booking_start = parse_datetime(data["slot_booking_start"])
        booking_end = parse_datetime(data["slot_booking_end"])

    except (ValueError, TypeError):
        return jsonify({"error": "Invalid duration, marks or date format."}), 400

    if duration <= 0 or max_marks <= 0:
        return jsonify({"error": "Duration and maximum marks must be positive."}), 400

    if creation_start >= creation_end:
        return jsonify({"error": "Invalid slot creation period."}), 400

    if booking_start >= booking_end:
        return jsonify({"error": "Invalid slot booking period."}), 400

    if booking_start < creation_end:
        return jsonify({"error": "Booking must start after slot creation ends."}), 400

    new_examination = Examination(
        name=data["name"],
        course_id=course.id,
        exam_type=data["exam_type"],
        duration=duration,
        max_marks=max_marks,
        slot_creation_start=creation_start,
        slot_creation_end=creation_end,
        slot_booking_start=booking_start,
        slot_booking_end=booking_end,
        status="draft",
    )
    refresh_examination_status(new_examination)

    try:
        db.session.add(new_examination)
        db.session.commit()

    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to create examination."}), 500
    cache_delete("student_available_exams")
    cache_delete("admin_examinations")

    return (
        jsonify(
            {
                "message": "Examination created successfully.",
                "examination": {
                    "id": new_examination.id,
                    "name": new_examination.name,
                    "course_id": new_examination.course_id,
                    "exam_type": new_examination.exam_type,
                    "duration": new_examination.duration,
                    "max_marks": new_examination.max_marks,
                    "status": new_examination.status,
                },
            }
        ),
        201,
    )

@admin_api.route("/examination/<int:examination_id>", methods=["PUT"])
@role_required("admin")
def update_examination(examination_id):

    data = request.get_json()

    examination = Examination.query.get(examination_id)

    if not examination:
        return jsonify({"error": "Examination not found."}), 404

    required_fields = [
        "name",
        "course_id",
        "exam_type",
        "duration",
        "max_marks",
        "slot_creation_start",
        "slot_creation_end",
        "slot_booking_start",
        "slot_booking_end",
    ]

    for field in required_fields:
        if not data.get(field):
            return jsonify({"error": f"{field} is required and cannot be empty."}), 400

    course = Course.query.get(data.get("course_id"))

    if not course:
        return jsonify({"error": "Selected course does not exist."}), 404

    allowed_types = ["viva", "practical", "project_demo", "assessment"]

    if data.get("exam_type") not in allowed_types:
        return jsonify({"error": "Invalid examination type."}), 400

    try:
        duration = int(data.get("duration"))
        max_marks = int(data.get("max_marks"))

        creation_start = parse_datetime(data["slot_creation_start"])

        creation_end = parse_datetime(data["slot_creation_end"])

        booking_start = parse_datetime(data["slot_booking_start"])

        booking_end = parse_datetime(data["slot_booking_end"])

    except (ValueError, TypeError):
        return jsonify({"error": "Invalid duration, marks or date format."}), 400

    if duration <= 0 or max_marks <= 0:
        return jsonify({"error": "Duration and maximum marks must be positive."}), 400

    if creation_start >= creation_end:
        return jsonify({"error": "Invalid slot creation period."}), 400

    if booking_start >= booking_end:
        return jsonify({"error": "Invalid slot booking period."}), 400

    if booking_start < creation_end:
        return jsonify({"error": "Booking must start after slot creation ends."}), 400

    examination.name = data["name"]
    examination.course_id = course.id
    examination.exam_type = data["exam_type"]
    examination.duration = duration
    examination.max_marks = max_marks

    examination.slot_creation_start = creation_start
    examination.slot_creation_end = creation_end

    examination.slot_booking_start = booking_start
    examination.slot_booking_end = booking_end

    refresh_examination_status(examination)

    try:
        db.session.commit()

    except Exception:
        db.session.rollback()

        return jsonify({"error": "Unable to update examination."}), 500
    cache_delete("student_available_exams")
    cache_delete("admin_examinations")

    return (
        jsonify(
            {
                "message": "Examination updated successfully.",
                "examination": {
                    "id": examination.id,
                    "name": examination.name,
                    "course_id": examination.course_id,
                    "exam_type": examination.exam_type,
                    "duration": examination.duration,
                    "max_marks": examination.max_marks,
                    "slot_creation_start": examination.slot_creation_start.isoformat(),
                    "slot_creation_end": examination.slot_creation_end.isoformat(),
                    "slot_booking_start": examination.slot_booking_start.isoformat(),
                    "slot_booking_end": examination.slot_booking_end.isoformat(),
                    "status": examination.status,
                },
            }
        ),
        200,
    )

@admin_api.route("/examinations", methods=["GET"])
@role_required("admin")
def get_examinations():
    
    
    search = request.args.get("search","").strip()
    exam_type = request.args.get("status","")
    query = Examination.query
    
    if search: 
        query = query.filter(Examination.name.ilike(f"%{search}%"))
        
    if exam_type:
        query = query.filter(Examination.exam_type == exam_type)

    examination_list = []
    status_changed = False
    examinations = query.all()
    for exam in examinations:
        status_changed = refresh_examination_status(exam) or status_changed
        examination_list.append(
            {
                "id": exam.id,
                "name": exam.name,
                "course_name": exam.course.name,
                "exam_type": exam.exam_type,
                "duration": exam.duration,
                "max_marks": exam.max_marks,
                "status": exam.status,
            }
        )

    if status_changed:
        db.session.commit()
    return jsonify({"examinations": examination_list}), 200

@admin_api.route("/examination/<int:examination_id>", methods=["GET"])
@role_required("admin")
def get_examination(examination_id):

    examination = Examination.query.get(examination_id)

    if not examination:
        return jsonify({"error": "Examination not found."}), 404

    if refresh_examination_status(examination):
        db.session.commit()

    return (
        jsonify(
            {
                "id": examination.id,
                "name": examination.name,
                "course_id": examination.course_id,
                "exam_type": examination.exam_type,
                "duration": examination.duration,
                "max_marks": examination.max_marks,
                "slot_creation_start": examination.slot_creation_start.isoformat(),
                "slot_creation_end": examination.slot_creation_end.isoformat(),
                "slot_booking_start": examination.slot_booking_start.isoformat(),
                "slot_booking_end": examination.slot_booking_end.isoformat(),
                "status": examination.status,
            }
        ),
        200,
    )

@admin_api.route("/examination/<int:examination_id>", methods=["DELETE"])
@role_required("admin")
def delete_examination(examination_id):

    examination = Examination.query.get(examination_id)

    if not examination:
        return jsonify({"error": "Examination not found."}), 404

    try:
        db.session.delete(examination)
        db.session.commit()
        cache_delete(f"rubrics_exam_{examination_id}")
        cache_delete("student_available_exams")
        cache_delete("admin_examinations")

        return jsonify({"message": "Examination deleted successfully."}), 200

    except Exception as e:
        db.session.rollback()

        return jsonify({"error": "Unable to delete examination."}), 500

    
    

    
    

@admin_api.route(
    "/examinations/<int:exam_id>/examiners",
    methods=["POST"]
)
@role_required("admin")
def assign_examiner(exam_id):

    examination = Examination.query.get(exam_id)

    if not examination:
        return jsonify({
            "message": "Examination not found."
        }), 404

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Invalid request data."
        }), 400

    user_id = data.get("examiner_id")

    if not user_id:
        return jsonify({
            "message": "Examiner ID is required."
        }), 400

    examiner = ExaminerProfile.query.filter_by(
        user_id=user_id
    ).first()

    if not examiner:
        return jsonify({
            "message": "Examiner not found."
        }), 404

    existing = ExaminationExaminer.query.filter_by(
        examination_id=exam_id,
        examiner_id=examiner.id,
    
    ).first()

    if existing:
        if existing.status == "inactive":
            existing.status = "active"
            db.session.commit()
            return jsonify({
                    "message": "Examiner assigned successfully."
                }), 201
            
        return jsonify({
            "message": "Examiner is already assigned."
        }), 400

    assignment = ExaminationExaminer(
        examination_id=exam_id,

        examiner_id=examiner.id
    )

    db.session.add(assignment)
    db.session.commit()

    return jsonify({
        "message": "Examiner assigned successfully."
    }), 201
    
@admin_api.route(
    "/examinations/<int:exam_id>/examiners/<int:examiner_id>",
    methods=["DELETE"]
)
@role_required("admin")
def remove_examiner(exam_id, examiner_id):
    examiner = ExaminerProfile.query.filter_by(
        user_id=examiner_id
    ).first()

    if examiner is None:
        return jsonify({"message": "Examiner not found"}), 404

    assignment = ExaminationExaminer.query.filter_by(
        examination_id=exam_id,
        examiner_id=examiner.id
    ).first()

    if assignment is None:
        return jsonify({"message": "Examiner assignment not found"}), 404

    assignment.status = "inactive"
    db.session.commit()

    return jsonify({"message": "Examiner removed from examination"}), 200


@admin_api.route("/examiners", methods=["POST"])
@role_required("admin")
def create_examiner():

    data = request.get_json()

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request data."}), 400

    required_fields = ["username", "email", "password", "name"]

    for field in required_fields:
        if not isinstance(data.get(field), str) or not data[field].strip():
            return jsonify({"error": f"{field} is required."}), 400

    examiner_username = User.query.filter_by(username=data["username"]).first()

    if examiner_username:
        return jsonify({"error": "Examiner with this username already exists."}), 409

    examiner_email = User.query.filter_by(email=data["email"]).first()

    if examiner_email:
        return jsonify({"error": "Examiner with this email already exists."}), 409

    try:
        new_user = User(
            username=data["username"],
            email=data["email"],
            password=generate_password_hash(data["password"]),
            role="examiner",
        )

        db.session.add(new_user)
        db.session.flush()

        new_examiner = ExaminerProfile(
            user_id=new_user.id,
            name=data["name"],
            department=data.get("department") or None,
            contact_details=data.get("contact_details") or None,
        )

        db.session.add(new_examiner)
        db.session.commit()

        return (
            jsonify(
                {
                    "message": "Examiner created successfully.",
                    "examiner": {
                        "id": new_user.id,
                        "username": new_user.username,
                        "email": new_user.email,
                        "role": new_user.role
                    },
                }
            ),
            201,
        )

    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to create examiner."}), 500

@admin_api.route("/examiners")
@role_required("admin")
def get_examiners():
    examiners = ExaminerProfile.query.all()
    examiner_list = []

    for examiner in examiners:
        examiner_list.append(
            {
                "id": examiner.user.id,
                "username": examiner.user.username,
                "name": examiner.name,
                "email_id": examiner.user.email,
                "department": examiner.department,
                "contact_details": examiner.contact_details,
                "account_status": examiner.user.account_status,
            }
        )
    return jsonify({"examiner": examiner_list}), 200

@admin_api.route(
    "/examinations/<int:exam_id>/examiners",
    methods=["GET"]
)
@role_required("admin")
def get_assigned_examiners(exam_id):

    examination = Examination.query.get(exam_id)

    if not examination:
        return jsonify({
            "message": "Examination not found."
        }), 404

    assignments = ExaminationExaminer.query.filter_by(
        examination_id=exam_id,
        status="active"
    ).all()

    examiner_list = []

    for assignment in assignments:

        examiner = assignment.examiner

        examiner_list.append({
            "assignment_id": assignment.id,
            "examiner_id": examiner.user.id,
            "profile_id": examiner.id,
            "name": examiner.name,
            "email": examiner.user.email,
            "department": examiner.department,
            "status": examiner.user.account_status
        })

    return jsonify({
        "examiners": examiner_list
    }), 200

@admin_api.route("/examiners/<int:examiner_id>", methods=["PUT"])
@role_required("admin")
def update_examiner(examiner_id):

    data = request.get_json()

    if not isinstance(data, dict):
        return jsonify({"message": "Invalid request data"}), 400

    if "account_status" in data and data["account_status"] not in ["active", "suspended", "deactivated"]:
        return jsonify({"message": "Invalid account status"}), 400

    examiner = User.query.get(examiner_id)

    if not examiner:
        return jsonify({"message": "Examiner not found"}), 404

    profile = ExaminerProfile.query.filter_by(user_id=examiner.id).first()

    if not profile:
        return jsonify({"message": "Examiner profile not found"}), 404

    username = data.get("username")

    if (
        username
        and User.query.filter(User.username == username, User.id != examiner_id).first()
    ):
        return jsonify({"message": "Username already exists"}), 409

    email = data.get("email")

    if email and User.query.filter(User.email == email, User.id != examiner_id).first():
        return jsonify({"message": "Email already exists"}), 409

    if username:
        examiner.username = username

    if email:
        examiner.email = email

    if "name" in data:
        profile.name = data["name"]

    if "department" in data:
        profile.department = data["department"] or None

    if "contact_details" in data:
        profile.contact_details = data["contact_details"] or None

    if "account_status" in data:
        examiner.account_status = data["account_status"]

    password = data.get("password")

    if password:
        examiner.password = generate_password_hash(password)

    try:
        db.session.commit()

        return jsonify({"message": "Examiner updated successfully"}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500

@admin_api.route("/examiners/<int:examiner_id>/deactivate", methods=["PUT"])
@role_required("admin")
def deactivate_examiner(examiner_id):

    examiner = User.query.get(examiner_id)

    if not examiner or examiner.role != "examiner":
        return jsonify({"message": "Examiner not found"}), 404

    examiner.account_status = "deactivated"

    try:
        db.session.commit()

        return jsonify({
            "message": "Examiner deactivated successfully",
            "account_status": examiner.account_status,
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500

@admin_api.route("/examiners/<int:examiner_id>/activate", methods=["PUT"])
@role_required("admin")
def activate_examiner(examiner_id):

    examiner = User.query.get(examiner_id)

    if not examiner or examiner.role != "examiner":
        return jsonify({"message": "Examiner not found"}), 404

    examiner.account_status = "active"

    try:
        db.session.commit()

        return jsonify({
            "message": "Examiner activated successfully",
            "account_status": examiner.account_status,
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500

@admin_api.route("/examinations/<int:exam_id>/rubrics", methods=["POST"])
@role_required("admin")
def create_rubric(exam_id):

    data = request.get_json()

    if not data or not data.get("name") or not data.get("max_marks"):
        return jsonify({"error": "Required fields are missing."}), 400

    examination = Examination.query.get(exam_id)

    if not examination:
        return jsonify({"error": "Examination not found."}), 404

    try:
        max_marks = int(data["max_marks"])
        weightage = float(data.get("weightage", 1.0))
    except (ValueError, TypeError):
        return jsonify({"error": "Rubric marks and weightage must be numeric."}), 400
    existing_max = db.session.query(db.func.coalesce(db.func.sum(ExaminationRubric.max_marks), 0)).filter_by(examination_id=exam_id).scalar()
    if max_marks <= 0 or weightage <= 0 or existing_max + max_marks > examination.max_marks:
        return jsonify({"error": "Rubric marks must be positive and total rubric marks cannot exceed examination maximum marks."}), 400

    new_rubric = ExaminationRubric(
        examination_id=exam_id,
        criterion_name=data["name"],
        max_marks=max_marks,
        weightage=weightage,
        description=data.get("description", ""),
    )

    db.session.add(new_rubric)
    db.session.commit()
    cache_delete(f"rubrics_exam_{exam_id}")

    return (
        jsonify(
            {
                "message": "Rubric created successfully.",
                "rubric": {
                    "id": new_rubric.id,
                    "examination_id": new_rubric.examination_id,
                    "name": new_rubric.criterion_name,
                    "max_marks": new_rubric.max_marks,
                    "weightage": new_rubric.weightage,
                    "description": new_rubric.description,
                },
            }
        ),
        201,
    )

@admin_api.route("/examinations/<int:exam_id>/rubrics", methods=["GET"])
@role_required("admin")
def get_rubrics(exam_id):

    examination = Examination.query.get(exam_id)
    if not examination:
        return jsonify({"error": "Examination not found"}), 404

    cache_key = f"rubrics_exam_{exam_id}"
    cached = cache_get(cache_key)
    if cached is not None:
        return jsonify(cached), 200

    rubrics = ExaminationRubric.query.filter_by(examination_id=exam_id).all()

    response_data = {
        "rubrics": [
            {
                "id": rubric.id,
                "name": rubric.criterion_name,
                "max_marks": rubric.max_marks,
                "weightage": rubric.weightage,
                "description": rubric.description,
            }
            for rubric in rubrics
        ]
    }
    cache_set(cache_key, response_data, ttl=600)
    return jsonify(response_data), 200

@admin_api.route("/rubrics/<int:rubric_id>", methods=["PUT"])
@role_required("admin")
def update_rubric(rubric_id):

    rubric = ExaminationRubric.query.get(rubric_id)

    if not rubric:
        return jsonify({"error": "Rubric not found"}), 404

    exam_id = rubric.examination_id

    if EvaluationCriterionScore.query.filter_by(rubric_id=rubric.id).first():
        return jsonify({"error": "This criterion is part of saved evaluations and cannot be changed."}), 409

    data = request.get_json()

    if not data:
        return jsonify({"error": "Request data is required."}), 400
    try:
        new_max_marks = int(data.get("max_marks", rubric.max_marks))
        new_weightage = float(data.get("weightage", rubric.weightage))
    except (ValueError, TypeError):
        return jsonify({"error": "Rubric marks and weightage must be numeric."}), 400
    total_other_marks = db.session.query(db.func.coalesce(db.func.sum(ExaminationRubric.max_marks), 0)).filter(
        ExaminationRubric.examination_id == exam_id,
        ExaminationRubric.id != rubric.id,
    ).scalar()
    if new_max_marks <= 0 or new_weightage <= 0 or total_other_marks + new_max_marks > rubric.examination.max_marks:
        return jsonify({"error": "Rubric marks must be positive and total rubric marks cannot exceed examination maximum marks."}), 400

    rubric.criterion_name = data.get("name", rubric.criterion_name)
    rubric.max_marks = new_max_marks
    rubric.weightage = new_weightage
    rubric.description = data.get("description", rubric.description)

    db.session.commit()
    cache_delete(f"rubrics_exam_{exam_id}")

    return jsonify({"message": "Rubric updated successfully"}), 200

@admin_api.route("/rubrics/<int:rubric_id>", methods=["DELETE"])
@role_required("admin")
def delete_rubric(rubric_id):

    rubric = ExaminationRubric.query.get(rubric_id)

    if not rubric:
        return jsonify({"error": "Rubric not found"}), 404

    exam_id = rubric.examination_id

    if EvaluationCriterionScore.query.filter_by(rubric_id=rubric.id).first():
        return jsonify({"error": "This criterion is part of saved evaluations and cannot be deleted."}), 409

    db.session.delete(rubric)
    db.session.commit()
    cache_delete(f"rubrics_exam_{exam_id}")

    return jsonify({"message": "Rubric deleted successfully"}), 200

@admin_api.route("/students", methods=["GET"])
@role_required("admin")
def get_students():

    students = User.query.filter_by(role="student").all()

    student_list = []

    for student in students:
        student_list.append({
            "id": student.id,
            "username": student.username,
            "email": student.email,
            "account_status": student.account_status,
            "created_at": student.created_at,
            "updated_at": student.updated_at,
        })

    return jsonify(student_list), 200

@admin_api.route("/students/<int:student_id>", methods=["GET"])
@role_required("admin")
def get_student(student_id):

    student = User.query.filter_by(
        id=student_id,
        role="student"
    ).first()

    if not student:
        return jsonify({
            "message": "Student not found"
        }), 404

    return jsonify({
        "id": student.id,
        "username": student.username,
        "email": student.email,
        "account_status": student.account_status,
        "created_at": student.created_at,
        "updated_at": student.updated_at
    }), 200
    
    
@admin_api.route("/students/<int:student_id>/status", methods=["PUT"])
@role_required("admin")
def update_student_status(student_id):

    student = User.query.filter_by(
        id=student_id,
        role="student"
    ).first()

    if not student:
        return jsonify({
            "message": "Student not found"
        }), 404

    data = request.get_json()

    new_status = data.get("account_status")

    if new_status not in ["active", "suspended", "deactivated"]:
        return jsonify({
            "message": "Invalid account status"
        }), 400

    student.account_status = new_status

    db.session.commit()

    return jsonify({
        "message": "Student status updated successfully",
        "student": {
            "id": student.id,
            "username": student.username,
            "account_status": student.account_status
        }
    }), 200

@admin_api.route("/slots", methods=["GET"])
@role_required("admin")
def get_all_slots():

    try:
        search = request.args.get("search", "").strip()
        exam_id = request.args.get("exam_id", type=int)

        query = ExaminationSlot.query

        if exam_id:
            query = query.filter_by(examination_id=exam_id)

        if search:
            query = query.join(Examination).filter(
                Examination.name.ilike(f"%{search}%")
            )

        slots = query.order_by(
            ExaminationSlot.date.asc(),
            ExaminationSlot.start_time.asc()
        ).all()

        slot_list = []

        for slot in slots:
            slot_list.append({
                "id": slot.id,
                "examination_id": slot.examination_id,
                "examination_name": slot.examination.name,
                "course_name": slot.examination.course.name,
                "examiner_name": slot.examiner.name,
                "date": slot.date.isoformat(),
                "start_time": slot.start_time.isoformat(),
                "end_time": slot.end_time.isoformat(),
                "max_capacity": slot.max_capacity,
                "booked_count": slot.booked_count,
                "available_seats": slot.max_capacity - slot.booked_count,
                "status": slot.status,
            })

        return jsonify({"slots": slot_list}), 200

    except Exception:
        current_app.logger.exception("Admin get all slots failed")
        return jsonify({"error": "Unable to fetch slots."}), 500

@admin_api.route("/bookings", methods=["GET"])
@role_required("admin")
def get_all_bookings():

    try:
        search = request.args.get("search", "").strip()
        exam_id = request.args.get("exam_id", type=int)
        status = request.args.get("status", "")

        query = Booking.query.join(ExaminationSlot)

        if exam_id:
            query = query.filter(ExaminationSlot.examination_id == exam_id)

        if status:
            query = query.filter(Booking.status == status)

        if search:
            query = query.join(User, Booking.student_id == User.id).filter(
                User.username.ilike(f"%{search}%")
            )

        bookings = query.order_by(Booking.booking_date.desc()).all()

        booking_list = []

        for booking in bookings:
            slot = booking.slot
            examination = slot.examination

            booking_list.append({
                "id": booking.id,
                "student_id": booking.student_id,
                "student_username": booking.student.username,
                "student_email": booking.student.email,
                "examination_id": examination.id,
                "examination_name": examination.name,
                "course_name": examination.course.name,
                "slot_id": slot.id,
                "slot_date": slot.date.isoformat(),
                "slot_start_time": slot.start_time.isoformat(),
                "slot_end_time": slot.end_time.isoformat(),
                "examiner_name": slot.examiner.name,
                "booking_date": booking.booking_date.isoformat(),
                "status": booking.status,
            })

        return jsonify({"bookings": booking_list}), 200

    except Exception:
        current_app.logger.exception("Admin get all bookings failed")
        return jsonify({"error": "Unable to fetch bookings."}), 500

@admin_api.route("/bookings/<int:booking_id>/reschedule", methods=["PUT"])
@role_required("admin")
def reschedule_booking(booking_id):

    try:
        data = request.get_json()

        new_slot_id = data.get("new_slot_id")

        if not new_slot_id:
            return jsonify({"error": "new_slot_id is required."}), 400

        booking = Booking.query.get(booking_id)

        if not booking:
            return jsonify({"error": "Booking not found."}), 404

        if booking.status == "cancelled":
            return jsonify({"error": "Cannot reschedule a cancelled booking."}), 400

        new_slot = ExaminationSlot.query.get(new_slot_id)

        if not new_slot:
            return jsonify({"error": "New slot not found."}), 404

        if new_slot.examination_id != booking.slot.examination_id:
            return jsonify({"error": "New slot must be for the same examination."}), 400

        if new_slot.booked_count >= new_slot.max_capacity:
            return jsonify({"error": "New slot is full."}), 400

        existing = Booking.query.filter(
            Booking.student_id == booking.student_id,
            Booking.slot_id == new_slot_id,
            Booking.id != booking_id,
        ).first()

        if existing:
            return jsonify({"error": "Student already has a booking for this slot."}), 409

        old_slot = booking.slot
        old_slot.booked_count -= 1
        if old_slot.status == "full":
            old_slot.status = "available"

        booking.slot_id = new_slot_id
        new_slot.booked_count += 1
        if new_slot.booked_count >= new_slot.max_capacity:
            new_slot.status = "full"

        db.session.commit()

        return jsonify({
            "message": "Booking rescheduled successfully.",
            "booking_id": booking.id,
            "new_slot_id": new_slot_id,
        }), 200

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Admin reschedule booking failed")
        return jsonify({"error": "Unable to reschedule booking."}), 500

@admin_api.route("/slots/<int:slot_id>/examiner", methods=["PUT"])
@role_required("admin")
def change_slot_examiner(slot_id):

    try:
        data = request.get_json()

        new_examiner_user_id = data.get("examiner_id")

        if not new_examiner_user_id:
            return jsonify({"error": "examiner_id is required."}), 400

        slot = ExaminationSlot.query.get(slot_id)

        if not slot:
            return jsonify({"error": "Slot not found."}), 404

        new_examiner = ExaminerProfile.query.filter_by(
            user_id=new_examiner_user_id
        ).first()

        if not new_examiner:
            return jsonify({"error": "Examiner not found."}), 404

        assignment = ExaminationExaminer.query.filter_by(
            examination_id=slot.examination_id,
            examiner_id=new_examiner.id,
            status="active",
        ).first()

        if not assignment:
            return jsonify({
                "error": "Examiner is not assigned to this examination."
            }), 400

        slot.examiner_id = new_examiner.id

        db.session.commit()

        return jsonify({
            "message": "Examiner changed successfully.",
            "slot_id": slot_id,
            "new_examiner": new_examiner.name,
        }), 200

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Admin change slot examiner failed")
        return jsonify({"error": "Unable to change examiner."}), 500

@admin_api.route("/history", methods=["GET"])
@role_required("admin")
def get_all_history():

    try:
        search = request.args.get("search", "").strip()

        query = Examination.query

        if search:
            query = query.filter(Examination.name.ilike(f"%{search}%"))

        examinations = query.order_by(Examination.created_at.desc()).all()

        result = []

        for exam in examinations:
            total_slots = len(exam.slots)
            total_bookings = sum(len(slot.bookings) for slot in exam.slots)
            completed_bookings = sum(
                1
                for slot in exam.slots
                for b in slot.bookings
                if b.status == "completed"
            )
            published_results = Evaluation.query.join(Booking).join(ExaminationSlot).filter(
                ExaminationSlot.examination_id == exam.id,
                Evaluation.status == "completed",
                Evaluation.published.is_(True),
            ).count()

            result.append({
                "id": exam.id,
                "name": exam.name,
                "course_name": exam.course.name,
                "exam_type": exam.exam_type,
                "max_marks": exam.max_marks,
                "status": exam.status,
                "total_slots": total_slots,
                "total_bookings": total_bookings,
                "completed_bookings": completed_bookings,
                "published_results": published_results,
                "slot_creation_start": exam.slot_creation_start.isoformat(),
                "slot_creation_end": exam.slot_creation_end.isoformat(),
                "slot_booking_start": exam.slot_booking_start.isoformat(),
                "slot_booking_end": exam.slot_booking_end.isoformat(),
                "created_at": exam.created_at.isoformat(),
            })

        return jsonify({"examinations": result}), 200

    except Exception:
        current_app.logger.exception("Admin get history failed")
        return jsonify({"error": "Unable to fetch examination history."}), 500

@admin_api.route("/examinations/<int:exam_id>/publish-results", methods=["POST"])
@role_required("admin")
def publish_examination_results(exam_id):
    examination = Examination.query.get(exam_id)
    if not examination:
        return jsonify({"error": "Examination not found."}), 404
    pending_bookings = Booking.query.join(ExaminationSlot).filter(
        ExaminationSlot.examination_id == exam_id,
        Booking.status == "booked").count()
    if pending_bookings:
        return jsonify({"error": "Finish all active bookings before publishing examination results."}), 409
    evaluations = Evaluation.query.join(Booking).join(ExaminationSlot).filter(
        ExaminationSlot.examination_id == exam_id,
        Evaluation.status == "completed").all()
    if not evaluations:
        return jsonify({"error": "There are no completed evaluations to publish."}), 400
    
    for evaluation in evaluations:
        evaluation.published = True
    db.session.commit()
    return jsonify({"message": "Examination results published.", "published_count": len(evaluations)}), 200
