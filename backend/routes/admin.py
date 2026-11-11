from flask import Flask, Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_manager, jwt_required, get_jwt_identity, JWTManager
from werkzeug.security import generate_password_hash, check_password_hash
from models import *
from datetime import datetime
from utils.helper import role_required
from utils.data_time import datetime , parse_datetime
from utils.cache import cache_get, cache_set, cache_delete

admin_api = Blueprint("admin_api", __name__, url_prefix="/api/admin")


# ==================================
## Helper function
# ==================================

from datetime import datetime


# def update_examination_status(examination):

#     now = datetime.now()

#     if now < examination.slot_creation_start:
#         examination.status = "draft"

#     elif now < examination.slot_creation_end:
#         examination.status = "slot_creation"

#     elif now < examination.slot_booking_start:
#         examination.status = "draft"

#     elif now < examination.slot_booking_end:
#         examination.status = "booking_open"

#     else:
#         examination.status = "closed"

#     return examination.status

from datetime import datetime, timezone

from datetime import datetime
from utils.data_time import get_utc_now, parse_datetime


def update_examination_status(examination):

    # Current time in naive UTC
    now = get_utc_now()

    # 1. Before slot creation starts
    if now < examination.slot_creation_start:
        examination.status = "draft"

    # 2. Examiner slot creation period
    elif now < examination.slot_creation_end:
        examination.status = "slot_creation"

    # 3. Between slot creation and student booking
    elif now < examination.slot_booking_start:
        examination.status = "draft"

    # 4. Student booking period
    elif now < examination.slot_booking_end:
        examination.status = "booking_open"

    # 5. Booking has ended
    else:
        examination.status = "closed"

        if examination.slots:

            all_slots_finished = True

            for slot in examination.slots:

                # Slot date and time are assumed to be IST.
                slot_end = datetime.combine(
                    slot.date,
                    slot.end_time
                )

                # Convert IST to naive UTC
                slot_end_utc = parse_datetime(slot_end)

                if now < slot_end_utc:
                    all_slots_finished = False
                    break

            if all_slots_finished:
                examination.status = "completed"

    return examination.status


@admin_api.route("/dashboard", methods=["GET"])
@role_required("admin")
def dashboard():

    try:
        total_courses = Course.query.count()

        total_examinations = Examination.query.count()

        total_examiners = User.query.filter_by(role="examiner").count()

        total_students = User.query.filter_by(role="student").count()

        total_slots = ExaminationSlot.query.count()

        total_bookings = Booking.query.count()

        return (
            jsonify(
                {
                    "total_courses": total_courses,
                    "total_examinations": total_examinations,
                    "total_examiners": total_examiners,
                    "total_students": total_students,
                    "total_slots": total_slots,
                    "total_bookings": total_bookings,
                }
            ),
            200,
        )

    except Exception:
        current_app.logger.exception("Dashboard API failed")

        return jsonify({"error": "Unable to fetch dashboard statistics"}), 500


# ====================================================================
# Admin Course API
# ===================================================================


@admin_api.route("/course")
@role_required("admin")
def get_courses():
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

    return jsonify({"course": course_list}), 200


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

    # Check if data is none or required fields are missing
    if not data or not data.get("name") or not data.get("code"):
        return jsonify({"error": "Required Fields are missing."}), 400

    # Check for existing course with same code
    existing_course = Course.query.filter_by(code=data.get("code")).first()

    if existing_course:
        return jsonify({"error": "Course with this code already exists."}), 409

    # Create new course
    new_course = Course(
        name=data["name"],
        code=data["code"],
        description=data.get("description", ""),
        status=data.get("status", "active"),
    )

    db.session.add(new_course)
    db.session.commit()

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

    # find the course

    course = Course.query.get(course_id)
    # check required fields
    if not course:
        return jsonify({"error": "Course not found."}), 404

    required_fields = ["name", "code", "description", "status"]

    for field in required_fields:
        if not data.get(field):
            return jsonify({"error": f"{field} is required and cannot be empty."}), 400

    # update course

    course.name = data["name"]
    course.code = data["code"]
    course.description = data["description"]
    course.status = data["status"]

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()

        return jsonify({"error": "Unable to update course."}), 500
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

    # Find the course
    course = Course.query.get(course_id)

    # Check if course exists
    if not course:
        return jsonify({
            "error": "Course not found."
        }), 404

    try:
        # Delete course
        db.session.delete(course)
        db.session.commit()

        return jsonify({
            "message": "Course deleted successfully."
        }), 200

    except Exception:
        db.session.rollback()

        return jsonify({
            "error": "Unable to delete course."
        }), 500

# ====================================================================
# Course API end
# ======================================================================


@admin_api.route("/examinations", methods=["POST"])
@role_required("admin")
def create_examination():

    data = request.get_json()

    # Check required fields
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

    # Check whether course exists
    course = Course.query.get(data.get("course_id"))

    if not course:
        return jsonify({"error": "Selected course does not exist."}), 404

    # Validate examination type
    allowed_types = ["viva", "practical", "project_demo", "assessment"]

    if data.get("exam_type") not in allowed_types:
        return jsonify({"error": "Invalid examination type."}), 400

    # Convert and validate numbers and dates
    try:
        duration = int(data.get("duration"))
        max_marks = int(data.get("max_marks"))

        creation_start = datetime.fromisoformat(data["slot_creation_start"])
        creation_end = datetime.fromisoformat(data["slot_creation_end"])

        booking_start = datetime.fromisoformat(data["slot_booking_start"])
        booking_end = datetime.fromisoformat(data["slot_booking_end"])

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

    # 5. Create examination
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

    try:
        db.session.add(new_examination)
        db.session.commit()

    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to create examination."}), 500

    # 6. Return success response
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

    # Find examination
    examination = Examination.query.get(examination_id)

    if not examination:
        return jsonify({"error": "Examination not found."}), 404

    # Check required fields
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

    # Check whether course exists
    course = Course.query.get(data.get("course_id"))

    if not course:
        return jsonify({"error": "Selected course does not exist."}), 404

    # Validate examination type
    allowed_types = ["viva", "practical", "project_demo", "assessment"]

    if data.get("exam_type") not in allowed_types:
        return jsonify({"error": "Invalid examination type."}), 400

    # Convert and validate numbers and dates
    try:
        duration = int(data.get("duration"))
        max_marks = int(data.get("max_marks"))

        creation_start = datetime.fromisoformat(data["slot_creation_start"])

        creation_end = datetime.fromisoformat(data["slot_creation_end"])

        booking_start = datetime.fromisoformat(data["slot_booking_start"])

        booking_end = datetime.fromisoformat(data["slot_booking_end"])

    except (ValueError, TypeError):
        return jsonify({"error": "Invalid duration, marks or date format."}), 400

    # Validate numbers
    if duration <= 0 or max_marks <= 0:
        return jsonify({"error": "Duration and maximum marks must be positive."}), 400

    # Validate slot creation period
    if creation_start >= creation_end:
        return jsonify({"error": "Invalid slot creation period."}), 400

    # Validate booking period
    if booking_start >= booking_end:
        return jsonify({"error": "Invalid slot booking period."}), 400

    # Booking must start after slot creation
    if booking_start < creation_end:
        return jsonify({"error": "Booking must start after slot creation ends."}), 400

    # Update examination
    examination.name = data["name"]
    examination.course_id = course.id
    examination.exam_type = data["exam_type"]
    examination.duration = duration
    examination.max_marks = max_marks

    examination.slot_creation_start = creation_start
    examination.slot_creation_end = creation_end

    examination.slot_booking_start = booking_start
    examination.slot_booking_end = booking_end

    # Update status according to timeline
    update_examination_status(examination)

    try:
        db.session.commit()

    except Exception:
        db.session.rollback()

        return jsonify({"error": "Unable to update examination."}), 500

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

    examinations = Examination.query.all()

    examination_list = []

    for exam in examinations:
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

    return jsonify({"examinations": examination_list}), 200


@admin_api.route("/examination/<int:examination_id>", methods=["GET"])
@role_required("admin")
def get_examination(examination_id):

    examination = Examination.query.get(examination_id)

    if not examination:
        return jsonify({"error": "Examination not found."}), 404

    # Update status according to current timeline
    update_examination_status(examination)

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

        return jsonify({"message": "Examination deleted successfully."}), 200

    except Exception as e:
        db.session.rollback()

        return jsonify({"error": "Unable to delete examination."}), 500

# # ============================================================
# # Get examiners assigned to an examination
# # ============================================================

# @admin_api.route(
#     "/examinations/<int:exam_id>/examiners",
#     methods=["GET"]
# )
# @role_required("admin")
# def get_assigned_examiners(exam_id):

#     # Check whether examination exists
#     examination = Examination.query.get(exam_id)

#     if not examination:
#         return jsonify({
#             "message": "Examination not found."
#         }), 404

#     # Get active examiner assignments
#     assignments = ExaminationExaminer.query.filter_by(
#         examination_id=exam_id,
#         status="active"
#     ).all()

#     examiner_list = []

#     for assignment in assignments:

#         examiner = assignment.examiner

#         examiner_list.append({
#             "assignment_id": assignment.id,
#             "examiner_id": examiner.id,
#             "name": examiner.name,
#             "email": examiner.user.email,
#             "department": examiner.department,
#             "status": examiner.user.account_status
#         })

#     return jsonify({
#         "examiners": examiner_list
#     }), 200
    
    
# @admin_api.route(
#     "/examinations/<int:exam_id>/examiners",
#     methods=["POST"]
# )
# @role_required("admin")
# def assign_examiner(exam_id):

#     examination = Examination.query.get(exam_id)

#     if not examination:
#         return jsonify({
#             "message": "Examination not found"
#         }), 404

#     data = request.get_json()

#     examiner_id = data.get("examiner_id")

#     examiner = ExaminerProfile.query.get(examiner_id)

#     if not examiner:
#         return jsonify({
#             "message": "Examiner not found"
#         }), 404

#     existing = ExaminationExaminer.query.filter_by(
#         examination_id=exam_id,
#         examiner_id=examiner.id
#     ).first()

#     if existing:
#         return jsonify({
#             "message": "Examiner already assigned"
#         }), 400

#     assignment = ExaminationExaminer(
#         examination_id=exam_id,
#         examiner_id=examiner_id
#     )

#     db.session.add(assignment)
#     db.session.commit()

#     return jsonify({
#         "message": "Examiner assigned successfully"
#     }), 201
    
    
# @admin_api.route(
#     "/examinations/<int:exam_id>/examiners",
#     methods=["POST"]
# )
# @role_required("admin")
# def assign_examiner(exam_id):

#     # Check examination
#     examination = Examination.query.get(exam_id)

#     if not examination:
#         return jsonify({
#             "message": "Examination not found."
#         }), 404

#     data = request.get_json()

#     if not data:
#         return jsonify({
#             "message": "Invalid request data."
#         }), 400

#     user_id = data.get("examiner_id")

#     if not user_id:
#         return jsonify({
#             "message": "Examiner ID is required."
#         }), 400

#     # Find examiner profile using USER ID
#     examiner = ExaminerProfile.query.filter_by(
#         user_id=user_id
#     ).first()

#     if not examiner:
#         return jsonify({
#             "message": "Examiner not found."
#         }), 404

#     # Check if already assigned
#     existing = ExaminationExaminer.query.filter_by(
#         examination_id=exam_id,
#         examiner_id=examiner.id
#     ).first()

#     if existing:

#         if existing.status == "active":
#             return jsonify({
#                 "message": "Examiner is already assigned."
#             }), 400

#         # Reactivate old assignment
#         existing.status = "active"
#         db.session.commit()

#         return jsonify({
#             "message": "Examiner assigned successfully."
#         }), 200

#     # Create new assignment
#     assignment = ExaminationExaminer(
#         examination_id=exam_id,
#         examiner_id=examiner.id
#     )

#     db.session.add(assignment)
#     db.session.commit()

#     return jsonify({
#         "message": "Examiner assigned successfully."
#     }), 201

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

    # IMPORTANT:
    # examiner_id coming from Vue is actually User.id
    examiner = ExaminerProfile.query.filter_by(
        user_id=user_id
    ).first()

    if not examiner:
        return jsonify({
            "message": "Examiner not found."
        }), 404

    # Check duplicate assignment
    existing = ExaminationExaminer.query.filter_by(
        examination_id=exam_id,
        examiner_id=examiner.id
    ).first()

    if existing:
        return jsonify({
            "message": "Examiner is already assigned."
        }), 400

    assignment = ExaminationExaminer(
        examination_id=exam_id,

        # IMPORTANT:
        # Store ExaminerProfile.id here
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

    assignment = ExaminationExaminer.query.filter_by(
        examination_id=exam_id,
        examiner_id=examiner_id
    ).first()

    if not assignment:
        return jsonify({
            "message": "Examiner assignment not found"
        }), 404

    assignment.status = "inactive"

    db.session.commit()

    return jsonify({
        "message": "Examiner removed from examination"
    }), 200
# =================================================================================
# Examination API end
# ==================================================================================


# ==================================================================================================
# Examiner API
# =================================================================================================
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

    # Check existing username
    examiner_username = User.query.filter_by(username=data["username"]).first()

    if examiner_username:
        return jsonify({"error": "Examiner with this username already exists."}), 409

    # Check existing email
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
            department=data["department"])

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
                "name": examiner.name,
                "email_id": examiner.user.email,
                "department": examiner.department,
                "status": examiner.user.account_status,
                "approval_status": examiner.user.account_status,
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

    # Find examiner
    examiner = User.query.get(examiner_id)

    if not examiner:
        return jsonify({"message": "Examiner not found"}), 404

    # Find examiner profile
    profile = ExaminerProfile.query.filter_by(user_id=examiner.id).first()

    if not profile:
        return jsonify({"message": "Examiner profile not found"}), 404

    # Check whether username already exists
    username = data.get("username")

    if (
        username
        and User.query.filter(User.username == username, User.id != examiner_id).first()
    ):
        return jsonify({"message": "Username already exists"}), 409

    # Check whether email already exists
    email = data.get("email")

    if email and User.query.filter(User.email == email, User.id != examiner_id).first():
        return jsonify({"message": "Email already exists"}), 409

    # Update User details
    if username:
        examiner.username = username

    if email:
        examiner.email = email

    # Update name in ExaminerProfile
    if "name" in data:
        profile.name = data["name"]

    # Update password only if provided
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

    if not examiner:
        return jsonify({"message": "Examiner not found"}), 404

    examiner.account_status = "deactivated"

    try:
        db.session.commit()

        return jsonify({
            "message": "Examiner deactivated successfully"
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500


@admin_api.route("/examiners/<int:examiner_id>/activate", methods=["PUT"])
@role_required("admin")
def activate_examiner(examiner_id):

    examiner = User.query.get(examiner_id)

    if not examiner:
        return jsonify({"message": "Examiner not found"}), 404

    examiner.account_status = "active"

    try:
        db.session.commit()

        return jsonify({
            "message": "Examiner activated successfully"
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": str(e)}), 500



# ==================================================================================================
# Examiner API END
# =================================================================================================


# =====================================
# Adding rubrics data
# =====================================


@admin_api.route("/examinations/<int:exam_id>/rubrics", methods=["POST"])
@role_required("admin")
def create_rubric(exam_id):

    data = request.get_json()

    # Check required fields
    if not data or not data.get("name") or not data.get("max_marks"):
        return jsonify({"error": "Required fields are missing."}), 400

    # Check whether examination exists
    examination = Examination.query.get(exam_id)

    if not examination:
        return jsonify({"error": "Examination not found."}), 404

    # Create new rubric
    new_rubric = ExaminationRubric(
        examination_id=exam_id,
        criterion_name=data["name"],
        max_marks=data["max_marks"],
        weightage=data.get("weightage", 1.0),
        description=data.get("description", ""),
    )

    db.session.add(new_rubric)
    db.session.commit()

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


# ========================================
# GET – Fetch all rubrics for an examination
# ========================================


@admin_api.route("/examinations/<int:exam_id>/rubrics", methods=["GET"])
@role_required("admin")
def get_rubrics(exam_id):

    examination = Examination.query.get(exam_id)

    if not examination:
        return jsonify({"error": "Examination not found"}), 404

    rubrics = ExaminationRubric.query.filter_by(examination_id=exam_id).all()

    return (
        jsonify(
            {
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
        ),
        200,
    )


# change the rubrics


@admin_api.route("/rubrics/<int:rubric_id>", methods=["PUT"])
@role_required("admin")
def update_rubric(rubric_id):

    rubric = ExaminationRubric.query.get(rubric_id)

    if not rubric:
        return jsonify({"error": "Rubric not found"}), 404

    data = request.get_json()

    rubric.name = data.get("name", rubric.criterion_name)
    rubric.max_marks = data.get("max_marks", rubric.max_marks)
    rubric.weightage = data.get("weightage", rubric.weightage)
    rubric.description = data.get("description", rubric.description)

    db.session.commit()

    return jsonify({"message": "Rubric updated successfully"}), 200


# =====================================
# . DELETE – Delete a particular rubric
# ====================================


@admin_api.route("/rubrics/<int:rubric_id>", methods=["DELETE"])
@role_required("admin")
def delete_rubric(rubric_id):

    rubric = ExaminationRubric.query.get(rubric_id)

    if not rubric:
        return jsonify({"error": "Rubric not found"}), 404

    db.session.delete(rubric)
    db.session.commit()

    return jsonify({"message": "Rubric deleted successfully"}), 200

# ============================================================
# Admin Student API
# ============================================================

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
            "created_at": student.created_at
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


# ============================================================
# Admin - View All Slots
# ============================================================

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


# ============================================================
# Admin - View All Bookings
# ============================================================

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


# ============================================================
# Admin - Reschedule Booking (move to a different slot)
# ============================================================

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

        # Ensure same examination
        if new_slot.examination_id != booking.slot.examination_id:
            return jsonify({"error": "New slot must be for the same examination."}), 400

        # Check if slot has capacity
        if new_slot.booked_count >= new_slot.max_capacity:
            return jsonify({"error": "New slot is full."}), 400

        # Check duplicate booking
        existing = Booking.query.filter(
            Booking.student_id == booking.student_id,
            Booking.slot_id == new_slot_id,
            Booking.id != booking_id,
        ).first()

        if existing:
            return jsonify({"error": "Student already has a booking for this slot."}), 409

        # Release old slot
        old_slot = booking.slot
        old_slot.booked_count -= 1
        if old_slot.status == "full":
            old_slot.status = "available"

        # Assign new slot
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


# ============================================================
# Admin - Change Assigned Examiner for a Slot
# ============================================================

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

        # Check examiner is assigned to this examination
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


# ============================================================
# Admin - View All Examination History
# ============================================================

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
