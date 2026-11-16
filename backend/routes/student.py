from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import get_jwt_identity
from werkzeug.security import generate_password_hash
from models import *
from datetime import datetime
from utils.helper import role_required
from utils.cache import cache_get, cache_set, cache_delete
from utils.data_time import IST, now_ist, refresh_examination_status
from sqlalchemy.exc import IntegrityError

student_api = Blueprint("student_api", __name__, url_prefix="/api/student")

@student_api.route("/profile", methods=["GET"])
@role_required("student")
def get_profile():

    try:
        user = User.query.get(int(get_jwt_identity()))

        return (
            jsonify(
                {
                    "id": user.id,
                    "username": user.username,
                    "email": user.email,
                    "role": user.role,
                    "account_status": user.account_status,
                }
            ),
            200,
        )

    except Exception:
        current_app.logger.exception("Student profile fetch failed")

        return jsonify({"error": "Unable to fetch profile."}), 500

@student_api.route("/profile", methods=["PUT"])
@role_required("student")
def update_profile():

    try:
        user = User.query.get(int(get_jwt_identity()))

        data = request.get_json()

        if "email" in data:
            user.email = data["email"]

        if "username" in data:
            user.username = data["username"]

        if "password" in data:
            user.password = generate_password_hash(data["password"])

        db.session.commit()

        return jsonify({"message": "Profile updated successfully."}), 200

    except Exception:
        db.session.rollback()

        current_app.logger.exception("Student profile update failed")

        return jsonify({"error": "Unable to update profile."}), 500

@student_api.route("/examinations", methods=["GET"])
@role_required("student")
def get_available_examinations():

    try:

        search = request.args.get("search", "").strip()

        exam_type = request.args.get("exam_type")

        course_id = request.args.get("course_id", type=int)

        use_cache = not search and not exam_type and not course_id
        cache_key = "student_available_exams"

        if use_cache:
            cached = cache_get(cache_key)
            if cached is not None:
                return jsonify(cached), 200

        examinations = Examination.query.join(Course).filter(
            Course.status == "active"
        ).order_by(Examination.slot_booking_end.asc()).all()

        status_changed = False
        for examination in examinations:
            status_changed = refresh_examination_status(examination) or status_changed
        if status_changed:
            db.session.commit()
            cache_delete(cache_key)

        examinations = [e for e in examinations if e.status == "booking_open"]

        if search:
            search_lower = search.casefold()
            examinations = [e for e in examinations if search_lower in e.name.casefold()]

        if exam_type:
            examinations = [e for e in examinations if e.exam_type == exam_type]

        if course_id:
            examinations = [e for e in examinations if e.course_id == course_id]

        result = []

        for examination in examinations:

            result.append(
                {
                    "id": examination.id,
                    "name": examination.name,
                    "exam_type": examination.exam_type,
                    "duration": examination.duration,
                    "max_marks": examination.max_marks,
                    "course": {
                        "id": examination.course.id,
                        "code": examination.course.code,
                        "name": examination.course.name,
                    },
                    "slot_booking_start": examination.slot_booking_start.isoformat(),
                    "slot_booking_end": examination.slot_booking_end.isoformat(),
                    "status": examination.status,
                }
            )

        response_data = {"examinations": result}

        if use_cache:
            cache_set(cache_key, response_data, ttl=30)  # Keep status transitions fresh.

        return jsonify(response_data), 200

    except Exception:
        current_app.logger.exception("Available examinations API failed")

        return jsonify({"error": "Unable to fetch examinations."}), 500

@student_api.route("/examinations/<int:exam_id>/slots", methods=["GET"])
@role_required("student")
def get_available_slots(exam_id):

    try:

        examination = Examination.query.get(exam_id)

        if not examination:
            return jsonify({"error": "Examination not found."}), 404

        if refresh_examination_status(examination):
            db.session.commit()
            cache_delete("student_available_exams")

        if examination.status != "booking_open":
            return jsonify({"error": "Booking is not open for this examination."}), 400

        user_id = int(get_jwt_identity())
        active_booking = (
            Booking.query.join(ExaminationSlot)
            .filter(
                Booking.student_id == user_id,
                ExaminationSlot.examination_id == exam_id,
                Booking.status == "booked",
            )
            .first()
        )
        booked_slot_id = active_booking.slot_id if active_booking else None

        slots = (
            ExaminationSlot.query.join(
                ExaminationExaminer,
                (ExaminationExaminer.examination_id == ExaminationSlot.examination_id)
                & (ExaminationExaminer.examiner_id == ExaminationSlot.examiner_id),
            )
            .join(ExaminerProfile, ExaminationSlot.examiner_id == ExaminerProfile.id)
            .join(User, ExaminerProfile.user_id == User.id)
            .filter(
                ExaminationSlot.examination_id == exam_id,
                ExaminationExaminer.status == "active",
                User.account_status == "active",
            )
            .order_by(ExaminationSlot.date.asc(), ExaminationSlot.start_time.asc())
            .all()
        )

        result = []

        for slot in slots:
            is_booked_by_student = slot.id == booked_slot_id
            available_seats = int(slot.max_capacity) - int(slot.booked_count)
            if not is_booked_by_student and (
                slot.status != "available" or available_seats <= 0
            ):
                continue

            result.append(
                {
                    "id": slot.id,
                    "date": slot.date.isoformat(),
                    "start_time": slot.start_time.isoformat(),
                    "end_time": slot.end_time.isoformat(),
                    "max_capacity": slot.max_capacity,
                    "available_seats": available_seats,
                    "is_booked_by_student": is_booked_by_student,
                    "meeting_link": slot.meeting_link,
                    "status": slot.status,
                    "examiner": {"id": slot.examiner.id, "name": slot.examiner.name},
                }
            )

        return (
            jsonify(
                {
                    "examination": {
                        "id": examination.id,
                        "name": examination.name,
                        "exam_type": examination.exam_type,
                        "code": examination.course.code,
                        "exam_name": examination.course.name,
                    },
                    "slots": result,
                }
            ),
            200,
        )

    except Exception:
        current_app.logger.exception("Available slots API failed")

        return jsonify({"error": "Unable to fetch examination slots."}), 500

@student_api.route("/slots/<int:slot_id>/book", methods=["POST"])
@role_required("student")
def book_slot(slot_id):

    try:

        user = User.query.get(int(get_jwt_identity()))

        slot = ExaminationSlot.query.get(slot_id)

        if not slot:
            return jsonify({"error": "Examination slot not found."}), 404

        if slot.examiner.user.account_status != "active":
            return jsonify({"error": "This examiner is not currently accepting bookings."}), 400

        available_seats = slot.max_capacity - slot.booked_count
        examination = slot.examination

        active_assignment = ExaminationExaminer.query.filter_by(
            examination_id=slot.examination_id,
            examiner_id=slot.examiner_id,
            status="active",
        ).first()

        if active_assignment is None:
            return jsonify({"error": "This slot is no longer available."}), 400

        if refresh_examination_status(examination):
            db.session.commit()
            cache_delete("student_available_exams")

        if examination.status != "booking_open":
            return jsonify({"error": "Student slot booking is closed."}), 400

        now = now_ist()
        booking_end = examination.slot_booking_end

        if now >= booking_end:
            return jsonify({"error": "The booking deadline has passed."}), 400

        if slot.status != "available":
            return jsonify({"error": "This examination slot is not available."}), 400

        if available_seats <= 0:
            return jsonify({"error": "This examination slot is full."}), 400

        existing_booking = (
            Booking.query.join(ExaminationSlot)
            .filter(
                Booking.student_id == user.id,
                ExaminationSlot.examination_id == examination.id,
                Booking.status == "booked",
            )
            .first()
        )

        if existing_booking:
            return (
                jsonify({"error": "You already have a booking for this examination."}),
                409,
            )

        booking = Booking(
        student_id=user.id,
        slot_id=slot.id,
        status="booked"
        )

        slot.booked_count += 1

        if slot.booked_count >= slot.max_capacity:
            slot.status = "full"

        db.session.add(booking)
        db.session.commit()

        return (
            jsonify(
                {
                    "message": "Examination slot booked successfully.",
                    "booking": {
                        "id": booking.id,
                        "slot_id": booking.slot_id,
                        "status": booking.status,
                    },
                }
            ),
            201,
        )

    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "You already have an active booking for this examination."}), 409

    except Exception:
        db.session.rollback()

        current_app.logger.exception("Examination booking failed")

        return jsonify({"error": "Unable to book examination slot."}), 500

@student_api.route("/bookings/<int:booking_id>", methods=["DELETE"])
@role_required("student")
def cancel_booking(booking_id):

    try:

        user = User.query.get(int(get_jwt_identity()))

        booking = Booking.query.get(booking_id)

        if not booking:
            return jsonify({"error": "Booking not found."}), 404

        if booking.student_id != user.id:
            return jsonify({"error": "Access denied."}), 403

        examination = booking.slot.examination

        now = now_ist()

        booking_end = examination.slot_booking_end

        if now > booking_end:
            return (
                jsonify({"error": "Booking cannot be cancelled after the deadline."}),
                400,
            )

        if booking.status != "booked":
            return jsonify({"error": "Booking is not active."}), 400

        booking.status = "cancelled"

        slot = booking.slot

        slot.booked_count -= 1

        if slot.status == "full":
            slot.status = "available"

        db.session.commit()

        return jsonify({"message": "Booking cancelled successfully."}), 200

    except Exception:
        db.session.rollback()

        current_app.logger.exception("Booking cancellation failed")

        return jsonify({"error": "Unable to cancel booking."}), 500

@student_api.route("/bookings", methods=["GET"])
@role_required("student")
def get_bookings():

    try:

        user = User.query.get(int(get_jwt_identity()))

        bookings = (
            Booking.query.filter_by(student_id=user.id)
            .order_by(Booking.booking_date.desc())
            .all()
        )

        result = []

        for booking in bookings:

            slot = booking.slot
            examination = slot.examination

            result.append(
                {
                    "booking_id": booking.id,
                    "status": booking.status,
                    "course_name" : examination.course.name,
                    "examiner": slot.examiner.name,
                    "examination": {
                        "id": examination.id,
                        "name": examination.name,
                        "exam_type": examination.exam_type,
                    },
                    "slot": {
                        "id": slot.id,
                        "date": slot.date.isoformat(),
                        "start_time": slot.start_time.isoformat(),
                        "end_time": slot.end_time.isoformat(),
                    },
                    "booking_date": booking.booking_date.isoformat(),
                }
            )

        return jsonify({"bookings": result}), 200

    except Exception:
        current_app.logger.exception("Student bookings API failed")

        return jsonify({"error": "Unable to fetch bookings."}), 500

@student_api.route("/upcoming", methods=["GET"])
@role_required("student")
def upcoming_examinations():

    try:

        user = User.query.get(int(get_jwt_identity()))

        today = datetime.now(IST).date()

        bookings = (
            Booking.query.join(ExaminationSlot)
            .filter(
                Booking.student_id == user.id,
                Booking.status == "booked",
                ExaminationSlot.date >= today,
            )
            .order_by(ExaminationSlot.date.asc(), ExaminationSlot.start_time.asc())
            .all()
        )

        result = []

        for booking in bookings:

            slot = booking.slot
            examination = slot.examination

            result.append(
                {
                    "booking_id": booking.id,
                    "examination": examination.name,
                    "exam_type": examination.exam_type,
                    "course": examination.course.name,
                    "date": slot.date.isoformat(),
                    "start_time": slot.start_time.isoformat(),
                    "end_time": slot.end_time.isoformat(),
                    "examiner": slot.examiner.name,
                    "meeting_link": slot.meeting_link,
                }
            )

        return jsonify({"upcoming_examinations": result}), 200

    except Exception:
        current_app.logger.exception("Upcoming examinations API failed")

        return jsonify({"error": "Unable to fetch upcoming examinations."}), 500

@student_api.route("/results", methods=["GET"])
@role_required("student")
def get_results():

    try:

        user = User.query.get(int(get_jwt_identity()))

        evaluations = (
            Evaluation.query.filter(
                Evaluation.student_id == user.id,
                Evaluation.status == "completed",
                Evaluation.published.is_(True),
            )
            .order_by(Evaluation.evaluation_date.desc())
            .all()
        )

        result = []

        for evaluation in evaluations:

            booking = evaluation.booking
            slot = booking.slot
            examination = slot.examination

            result.append(
                {
                    "evaluation_id": evaluation.id,
                    "examination": {
                        "id": examination.id,
                        "name": examination.name,
                        "course": examination.course.name,
                        "exam_type": examination.exam_type,
                    },
                    "date": slot.date.isoformat(),
                    "total_marks": evaluation.total_marks,
                    "remarks": evaluation.remarks,
                    "evaluation_date": evaluation.evaluation_date.isoformat(),
                    "status": evaluation.status,
                    "criterion_scores": [
                        {
                            "criterion": score.rubric.criterion_name,
                            "marks": score.marks,
                            "max_marks": score.rubric.max_marks,
                        }
                        for score in evaluation.criterion_scores
                    ],
                }
            )

        return jsonify({"results": result}), 200

    except Exception:
        current_app.logger.exception("Student results API failed")

        return jsonify({"error": "Unable to fetch examination results."}), 500

@student_api.route("/dashboard", methods=["GET"])
@role_required("student")
def student_dashboard():

    try:

        user = User.query.get(int(get_jwt_identity()))

        today = datetime.now(IST).date()

        total_bookings = Booking.query.filter_by(student_id=user.id).count()

        upcoming = (
            Booking.query.join(ExaminationSlot)
            .filter(
                Booking.student_id == user.id,
                Booking.status == "booked",
                ExaminationSlot.date >= today,
            )
            .count()
        )

        completed = (
            Booking.query.join(ExaminationSlot)
            .filter(
                Booking.student_id == user.id,
                ExaminationSlot.date < today,
            )
            .count()
        )

        active_bookings = Booking.query.filter_by(
            student_id=user.id, status="booked"
        ).count()

        return jsonify({
            "name": user.username,
            "total_examinations": total_bookings,
            "upcoming_examinations": upcoming,
            "completed_examinations": completed,
            "active_bookings": active_bookings,
        }), 200

    except Exception:
        current_app.logger.exception("Student dashboard API failed")

        return jsonify({"error": "Unable to fetch dashboard data."}), 500
