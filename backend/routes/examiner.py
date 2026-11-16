from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import get_jwt_identity
from models import *
from datetime import datetime
from utils.helper import role_required
from utils.cache import cache_get, cache_set
from utils.data_time import now_ist, now_utc, refresh_examination_status

examiner_api = Blueprint("examiner_api", __name__, url_prefix="/api/examiner")

def get_current_examiner():
    user_id = get_jwt_identity()

    examiner = ExaminerProfile.query.filter_by(
        user_id=user_id
    ).first()

    return examiner

@examiner_api.route("/dashboard", methods=["GET"])
@role_required("examiner", allow_deactivated_examiner=True)
def dashboard():

    try:
        examiner = get_current_examiner()

        if not examiner:
            return jsonify({
                "error": "Examiner profile not found."
            }), 404

        assigned_examinations = ExaminationExaminer.query.filter_by(
            examiner_id=examiner.id,
            status="active"
        ).count()

        created_slots = ExaminationSlot.query.filter_by(
            examiner_id=examiner.id
        ).count()

        students_booked = (
            Booking.query
            .join(ExaminationSlot)
            .filter(
                ExaminationSlot.examiner_id == examiner.id,
                Booking.status == "booked"
            )
            .count()
        )

        pending_evaluations = (
            Evaluation.query
            .filter_by(
                examiner_id=examiner.id,
                status="pending"
            )
            .count()
        )

        return jsonify({
            "name": examiner.name,
            "assigned_examinations": assigned_examinations,
            "created_slots": created_slots,
            "students_booked": students_booked,
            "pending_evaluations": pending_evaluations
        }), 200

    except Exception:
        current_app.logger.exception(
            "Examiner dashboard API failed"
        )

        return jsonify({
            "error": "Unable to fetch examiner dashboard."
        }), 500
        
        
        
@examiner_api.route("/examinations", methods=["GET"])
@role_required("examiner", allow_deactivated_examiner=True)
def get_assigned_examinations():

    examiner = get_current_examiner()

    if not examiner:
        return jsonify({
            "error": "Examiner profile not found."
        }), 404

    assignments = ExaminationExaminer.query.filter_by(
        examiner_id=examiner.id,
        status="active"
    ).all()

    examination_list = []
    status_changed = False

    for assignment in assignments:

        examination = assignment.examination
        status_changed = refresh_examination_status(examination) or status_changed

        examination_list.append({
            "id": examination.id,
            "name": examination.name,
            "course_id": examination.course_id,
            "course_name": examination.course.name,
            "exam_type": examination.exam_type,
            "duration": examination.duration,
            "max_marks": examination.max_marks,
            "status": examination.status,
            "slot_creation_start": examination.slot_creation_start.isoformat(),
            "slot_creation_end": examination.slot_creation_end.isoformat(),
            "slot_booking_start": examination.slot_booking_start.isoformat(),
            "slot_booking_end": examination.slot_booking_end.isoformat()
        })

    if status_changed:
        db.session.commit()

    return jsonify({
        "examinations": examination_list
    }), 200
    
    
@examiner_api.route(
    "/examinations/<int:exam_id>",
    methods=["GET"]
)
@role_required("examiner")
def get_examination(exam_id):

    examiner = get_current_examiner()

    if not examiner:
        return jsonify({
            "error": "Examiner profile not found."
        }), 404

    assignment = ExaminationExaminer.query.filter_by(
        examination_id=exam_id,
        examiner_id=examiner.id,
        status="active"
    ).first()

    if not assignment:
        return jsonify({
            "error": "Examination is not assigned to you."
        }), 403

    examination = assignment.examination
    if refresh_examination_status(examination):
        db.session.commit()

    return jsonify({
        "id": examination.id,
        "name": examination.name,
        "course_id": examination.course_id,
        "course_name": examination.course.name,
        "exam_type": examination.exam_type,
        "duration": examination.duration,
        "max_marks": examination.max_marks,
        "status": examination.status,
        "slot_creation_start": examination.slot_creation_start.isoformat(),
        "slot_creation_end": examination.slot_creation_end.isoformat(),
        "slot_booking_start": examination.slot_booking_start.isoformat(),
        "slot_booking_end": examination.slot_booking_end.isoformat()
    }), 200
    
    
    
@examiner_api.route("/examinations/<int:exam_id>/slots",methods=["GET"])
@role_required("examiner")
def get_slot(exam_id):

    examiner = get_current_examiner()

    if not examiner:
        return jsonify({
            "error": "Examiner profile not found."
        }), 404

    assignment = ExaminationExaminer.query.filter_by(
        examination_id=exam_id,
        examiner_id=examiner.id,
        status="active"
    ).first()

    if not assignment:
        return jsonify({
            "error": "Examination is not assigned to you."
        }), 403

    slots = ExaminationSlot.query.filter(
        ExaminationSlot.examination_id==exam_id,
        ExaminationSlot.examiner_id==examiner.id
    ).all()

    slot_list = []

    for slot in slots:

        slot_list.append({
            "id": slot.id,
            "date": slot.date.isoformat(),
            "start_time": slot.start_time.isoformat(),
            "end_time": slot.end_time.isoformat(),
            "max_capacity": slot.max_capacity,
            "available_seats": int(slot.max_capacity)-int(slot.booked_count),
            "meeting_link": slot.meeting_link,
            "status": slot.status,
            "exam_name" : slot.examination.name
        })

    return jsonify({
        "slots": slot_list
    }), 200
    
    
@examiner_api.route(
    "/examinations/<int:exam_id>/slots",
    methods=["POST"]
)
@role_required("examiner")
def create_slot(exam_id):

    examiner = get_current_examiner()

    if not examiner:
        return jsonify({
            "error": "Examiner profile not found."
        }), 404

    assignment = ExaminationExaminer.query.filter_by(
        examination_id=exam_id,
        examiner_id=examiner.id,
        status="active"
    ).first()

    if not assignment:
        return jsonify({
            "error": "Examination is not assigned to you."
        }), 403

    examination = assignment.examination

    now = now_ist()

    if not (
        examination.slot_creation_start
        <= now
        < examination.slot_creation_end
    ):
        return jsonify({
            "error": "Slot creation period is closed."
        }), 400

    data = request.get_json()

    required_fields = [
        "date",
        "start_time",
        "end_time",
        "max_capacity"
    ]

    for field in required_fields:
        if not data.get(field):
            return jsonify({
                "error": f"{field} is required."
            }), 400

    try:
        slot_date = datetime.fromisoformat(data["date"]).date()

        start_time = datetime.fromisoformat(
            f"2000-01-01T{data['start_time']}"
        ).time()

        end_time = datetime.fromisoformat(
            f"2000-01-01T{data['end_time']}"
        ).time()

        max_capacity = int(data["max_capacity"])

    except (ValueError, TypeError):
        return jsonify({
            "error": "Invalid slot data."
        }), 400

    if start_time >= end_time:
        return jsonify({
            "error": "Start time must be before end time."
        }), 400

    if max_capacity <= 0:
        return jsonify({
            "error": "Maximum capacity must be greater than zero."
        }), 400

    new_slot = ExaminationSlot(
        examination_id=exam_id,
        examiner_id=examiner.id,
        date=slot_date,
        start_time=start_time,
        end_time=end_time,
        max_capacity=max_capacity,
        booked_count=0,
        meeting_link=data.get("meeting_link"),
        status="available"
    )

    try:
        db.session.add(new_slot)
        db.session.commit()

    except Exception:
        db.session.rollback()

        return jsonify({
            "error": "Unable to create examination slot."
        }), 500

    return jsonify({
        "message": "Examination slot created successfully.",
        "slot": {
            "id": new_slot.id,
            "examination_id": new_slot.examination_id,
            "examiner_id": new_slot.examiner_id,
            "date": new_slot.date.isoformat(),
            "start_time": new_slot.start_time.isoformat(),
            "end_time": new_slot.end_time.isoformat(),
            "max_capacity": new_slot.max_capacity,
            "booked_count": 0,
            "meeting_link": new_slot.meeting_link,
            "status": new_slot.status
        }
    }), 201
    
    
@examiner_api.route(
    "/slots/<int:slot_id>",
    methods=["PUT"]
)
@role_required("examiner")
def update_slot(slot_id):

    examiner = get_current_examiner()

    if not examiner:
        return jsonify({
            "error": "Examiner profile not found."
        }), 404

    slot = ExaminationSlot.query.get(slot_id)

    if not slot:
        return jsonify({
            "error": "Examination slot not found."
        }), 404

    if slot.examiner_id != examiner.id:
        return jsonify({
            "error": "You cannot modify this slot."
        }), 403

    examination = slot.examination

    now = now_ist()

    if now >= examination.slot_booking_start:
        return jsonify({
            "error": "Slots cannot be modified after booking starts."
        }), 400

    data = request.get_json()

    try:

        slot_date = datetime.fromisoformat(
            data["date"]
        ).date()

        start_time = datetime.fromisoformat(
            f"2000-01-01T{data['start_time']}"
        ).time()

        end_time = datetime.fromisoformat(
            f"2000-01-01T{data['end_time']}"
        ).time()

        new_capacity = int(data["max_capacity"])

    except (ValueError, TypeError, KeyError):
        return jsonify({
            "error": "Invalid slot data."
        }), 400

    if start_time >= end_time:
        return jsonify({
            "error": "Start time must be before end time."
        }), 400

    if new_capacity <= 0:
        return jsonify({
            "error": "Maximum capacity must be greater than zero."
        }), 400

    booked_count = Booking.query.filter_by(
        slot_id=slot.id,
        status="booked"
    ).count()

    if new_capacity < booked_count:
        return jsonify({
            "error": "Capacity cannot be less than current bookings."
        }), 400

    slot.date = slot_date
    slot.start_time = start_time
    slot.end_time = end_time
    slot.max_capacity = new_capacity
    slot.available_seats = new_capacity - booked_count
    slot.meeting_link = data.get(
        "meeting_link",
        slot.meeting_link
    )

    try:
        db.session.commit()

    except Exception:
        db.session.rollback()

        return jsonify({
            "error": "Unable to update examination slot."
        }), 500

    return jsonify({
        "message": "Examination slot updated successfully."
    }), 200
    
    
@examiner_api.route(
    "/slots/<int:slot_id>",
    methods=["DELETE"]
)
@role_required("examiner")
def delete_slot(slot_id):

    examiner = get_current_examiner()

    if not examiner:
        return jsonify({
            "error": "Examiner profile not found."
        }), 404

    slot = ExaminationSlot.query.get(slot_id)

    if not slot:
        return jsonify({
            "error": "Examination slot not found."
        }), 404

    if slot.examiner_id != examiner.id:
        return jsonify({
            "error": "You cannot delete this slot."
        }), 403

    examination = slot.examination

    now = now_ist()

    if now >= examination.slot_booking_start:
        return jsonify({
            "error": "Slots cannot be deleted after booking starts."
        }), 400

    bookings = Booking.query.filter_by(
        slot_id=slot.id
    ).count()

    if bookings > 0:
        return jsonify({
            "error": "Cannot delete a slot that has bookings."
        }), 400

    try:
        db.session.delete(slot)
        db.session.commit()

    except Exception:
        db.session.rollback()

        return jsonify({
            "error": "Unable to delete examination slot."
        }), 500

    return jsonify({
        "message": "Examination slot deleted successfully."
    }), 200
    
    

@examiner_api.route(
    "/slots/<int:slot_id>/students",
    methods=["GET"]
)
@role_required("examiner", allow_deactivated_examiner=True)
def get_booked_students(slot_id):

    examiner = get_current_examiner()

    if not examiner:
        return jsonify({
            "error": "Examiner profile not found."
        }), 404

    slot = ExaminationSlot.query.get(slot_id)
    if not slot:
        return jsonify({
            "error": "Examination slot not found."
        }), 404

    if slot.examiner_id != examiner.id:
        return jsonify({
            "error": "You cannot view this slot."
        }), 403
        


    assignment = ExaminationExaminer.query.filter_by(
        examination_id=slot.examination_id,
        examiner_id=examiner.id,
        status="active"
    ).first()

    if not assignment:
        return jsonify({
            "error": "You are not actively assigned to this examination."
        }), 403

    bookings = (
        Booking.query
        .filter(
            Booking.slot_id == slot_id,
            Booking.status.in_(["booked", "completed"])
        )
        .order_by(Booking.booking_date.asc(), Booking.id.asc())
        .all()
    )

    students = []

    for booking in bookings:

        student = booking.student

        students.append({
            "booking_id": booking.id,
            "student_id": student.id,
            "username": student.username,
            "email": student.email,
            "account_status": student.account_status,
            "booking_date": booking.booking_date.isoformat(),
            "booking_status": booking.status
        })

    return jsonify({
        "slot_id": slot.id,
        "examination_name": slot.examination.name,
        "total_booked": len(students),
        "students": students
    }), 200

    
    

@examiner_api.route(
    "/slots",
    methods=["GET"]
)
@role_required("examiner", allow_deactivated_examiner=True)
def get_slots():

    examiner = get_current_examiner()

    if not examiner:
        return jsonify({
            "error": "Examiner profile not found."
        }), 404

    slots = ExaminationSlot.query.filter_by(
        examiner_id=examiner.id
    ).all()

    slot_list = []

    for slot in slots:

        slot_list.append({
            "id": slot.id,

            "examination_id": slot.examination_id,
            "examination_name": slot.examination.name,

            "date": slot.date.isoformat(),
            "start_time": slot.start_time.isoformat(),
            "end_time": slot.end_time.isoformat(),

            "max_capacity": slot.max_capacity,
            "booked_count": slot.booked_count,
            "available_seats": (
                slot.max_capacity - slot.booked_count
            ),

            "meeting_link": slot.meeting_link,
            "status": slot.status
        })

    return jsonify({
        "slots": slot_list
    }), 200

@examiner_api.route(
    "/bookings/<int:booking_id>/evaluate",
    methods=["POST"]
)
@role_required("examiner", allow_deactivated_examiner=True)
def evaluate_student(booking_id):
    """
    Submit or update evaluation marks for a booked student.
    Only the examiner who owns the slot can evaluate.
    """

    examiner = get_current_examiner()

    if not examiner:
        return jsonify({"error": "Examiner profile not found."}), 404

    booking = Booking.query.get(booking_id)

    if not booking:
        return jsonify({"error": "Booking not found."}), 404

    if booking.slot.examiner_id != examiner.id:
        return jsonify({
            "error": "You can only evaluate students in your own slots."
        }), 403

    data = request.get_json()

    if not data:
        return jsonify({"error": "Invalid request data."}), 400

    total_marks = data.get("total_marks")
    remarks = data.get("remarks", "")
    examination = booking.slot.examination
    rubric_rows = ExaminationRubric.query.filter_by(examination_id=examination.id).all()
    parsed_scores = []

    if rubric_rows:
        score_payload = data.get("criterion_scores")
        if not isinstance(score_payload, list):
            return jsonify({"error": "criterion_scores are required for rubric-based evaluation."}), 400
        rubric_by_id = {rubric.id: rubric for rubric in rubric_rows}
        received_ids = set()
        try:
            for item in score_payload:
                rubric_id = int(item["rubric_id"])
                marks = float(item["marks"])
                rubric = rubric_by_id.get(rubric_id)
                if not rubric or rubric_id in received_ids or marks < 0 or marks > rubric.max_marks:
                    raise ValueError
                received_ids.add(rubric_id)
                parsed_scores.append((rubric, marks))
        except (ValueError, TypeError, KeyError):
            return jsonify({"error": "Each rubric must have one valid score within its maximum marks."}), 400
        if received_ids != set(rubric_by_id):
            return jsonify({"error": "Submit a score for every rubric criterion."}), 400
        total_marks = sum(marks for _, marks in parsed_scores)
    elif total_marks is not None:
        try:
            total_marks = float(total_marks)
        except (ValueError, TypeError):
            return jsonify({"error": "total_marks must be a number."}), 400
    else:
        return jsonify({"error": "total_marks is required when no rubric is configured."}), 400

    if total_marks < 0 or total_marks > examination.max_marks:
        return jsonify({
            "error": f"Marks must be between 0 and {examination.max_marks}."
        }), 400

    try:
        if booking.evaluation:
            booking.evaluation.total_marks = total_marks
            booking.evaluation.remarks = remarks
            booking.evaluation.status = "completed"
            booking.evaluation.evaluation_date = now_utc()
            booking.evaluation.criterion_scores.clear()
            db.session.flush()
            evaluation = booking.evaluation
        else:
            evaluation = Evaluation(
                booking_id=booking.id,
                student_id=booking.student_id,
                examiner_id=examiner.id,
                total_marks=total_marks,
                remarks=remarks,
                status="completed",
            )
            db.session.add(evaluation)

        for rubric, marks in parsed_scores:
            evaluation.criterion_scores.append(
                EvaluationCriterionScore(rubric=rubric, marks=marks)
            )

        booking.status = "completed"

        db.session.commit()

        return jsonify({
            "message": "Evaluation submitted successfully.",
        }), 200

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Evaluation submission failed")
        return jsonify({"error": "Unable to submit evaluation."}), 500

@examiner_api.route(
    "/bookings/<int:booking_id>/evaluation",
    methods=["GET"]
)
@role_required("examiner", allow_deactivated_examiner=True)
def get_evaluation(booking_id):
    """
    Returns booking info + rubrics + existing evaluation (if any).
    Used to pre-populate the evaluation form in the frontend.
    """

    examiner = get_current_examiner()

    if not examiner:
        return jsonify({"error": "Examiner profile not found."}), 404

    booking = Booking.query.get(booking_id)

    if not booking:
        return jsonify({"error": "Booking not found."}), 404

    if booking.slot.examiner_id != examiner.id:
        return jsonify({"error": "Access denied."}), 403

    exam_id = booking.slot.examination_id
    rubric_cache_key = f"rubrics_exam_{exam_id}"
    cached_rubrics = cache_get(rubric_cache_key)
    if cached_rubrics is None:
        rubric_rows = ExaminationRubric.query.filter_by(examination_id=exam_id).all()
        cached_rubrics = {
            "rubrics": [
                {
                    "id": r.id,
                    "name": r.criterion_name,
                    "max_marks": r.max_marks,
                    "weightage": r.weightage,
                    "description": r.description,
                }
                for r in rubric_rows
            ]
        }
        cache_set(rubric_cache_key, cached_rubrics, ttl=600)
    evaluation = booking.evaluation

    return jsonify({
        "booking_id": booking.id,
        "student_username": booking.student.username,
        "student_email": booking.student.email,
        "examination_name": booking.slot.examination.name,
        "max_marks": booking.slot.examination.max_marks,
        "rubrics": [
            {
                "id": r["id"],
                "criterion_name": r["name"],
                "max_marks": r["max_marks"],
                "weightage": r["weightage"],
                "description": r["description"],
            }
            for r in cached_rubrics["rubrics"]
        ],
        "evaluation": {
            "total_marks": evaluation.total_marks,
            "remarks": evaluation.remarks,
            "status": evaluation.status,
            "criterion_scores": [
                {"rubric_id": score.rubric_id, "marks": score.marks}
                for score in evaluation.criterion_scores
            ],
        } if evaluation else None,
    }), 200
