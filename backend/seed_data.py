"""Seed a realistic, repeatable demo dataset for the EMP application.

Run from this directory with ``python seed_data.py``. Demo accounts use the
password ``DemoPass!2026`` and reserved ``example.com`` email addresses.
"""

from datetime import date, datetime, time, timedelta
import re

from werkzeug.security import generate_password_hash

from app import app
from utils.data_time import migrate_legacy_examination_times, now_ist
from models import (
    Booking,
    Course,
    Examination,
    ExaminationExaminer,
    ExaminationRubric,
    ExaminationSlot,
    EvaluationCriterionScore,
    ExaminerProfile,
    Evaluation,
    User,
    db,
)

DEMO_PASSWORD = "DemoPass!2026"

COURSES = [
    ("CT", "Computational Thinking", "Foundational problem solving and computational methods."),
    ("PYTHON", "Programming in Python", "Programming fundamentals using Python."),
    ("DBMS", "Database Management Systems", "Relational data modelling, SQL and database systems."),
    ("PDSA", "Programming, Data Structures and Algorithms using Python", "Data structures, algorithm design and analysis using Python."),
    ("MAD1", "Modern Application Development I", "Web application development fundamentals and architecture."),
    ("JAVA", "Programming Concepts using Java", "Object-oriented programming concepts using Java."),
    ("MAD2", "Modern Application Development II", "Full stack application development and deployment."),
    ("MATH2", "Mathematics for Data Science II", "Mathematical methods used in data science."),
    ("STATS2", "Statistics for Data Science II", "Statistical inference and modelling for data science."),
    ("MLF", "Machine Learning Foundations", "Core machine learning concepts, models and evaluation."),
]

FIRST_NAMES = [
    "Aarav", "Aadhya", "Aditya", "Aishwarya", "Akash", "Ananya", "Aniket", "Anjali",
    "Arjun", "Bhavya", "Chetan", "Deepa", "Dev", "Diya", "Gaurav", "Harini", "Ishaan",
    "Kavya", "Kiran", "Lakshmi", "Manav", "Meera", "Nikhil", "Nisha", "Pranav", "Priya",
    "Rahul", "Rhea", "Rohan", "Sahana", "Sanjay", "Shreya", "Siddharth", "Tanvi", "Varun",
    "Vidya", "Yash", "Zoya", "Abhinav", "Anushka",
]
LAST_NAMES = [
    "Agarwal", "Bansal", "Chatterjee", "Desai", "Iyer", "Joshi", "Kapoor", "Khan",
    "Krishnan", "Kulkarni", "Menon", "Mishra", "Mukherjee", "Nair", "Patel", "Pillai",
    "Rao", "Reddy", "Shah", "Sharma", "Singh", "Subramanian", "Verma", "Das", "Gupta",
]
EXAMINER_NAMES = [
    "Ananya Iyer", "Raghav Menon", "Meera Krishnan", "Siddharth Rao", "Kavita Nair",
    "Arvind Sharma", "Nandita Bose", "Vikram Desai", "Pooja Kulkarni", "Rahul Bhat",
    "Divya Reddy", "Karthik Subramanian", "Neha Kapoor", "Amitabh Sen", "Swati Mishra",
    "Pradeep Pillai", "Shalini Gupta", "Manoj Shah", "Rekha Chatterjee", "Suresh Iyer",
]

UPCOMING_SLOT_CAPACITIES = [
    (6, 5), (8, 7), (12, 6), (5, 12), (8, 6),
    (12, 8), (4, 15), (10, 5), (5, 8), (10, 10),
]
UPCOMING_SLOT_BOOKINGS = [
    (6, 2), (3, 7), (9, 4), (5, 8), (2, 6),
    (10, 3), (4, 9), (7, 2), (1, 8), (6, 10),
]
HISTORICAL_SLOT_CAPACITIES = [(10, 12), (12, 10), (10, 14), (14, 10)]
HISTORICAL_MARKS = [28, 35, 39, 42, 48, 53, 57, 62, 66, 71, 75, 80, 84, 88, 92, 96, 100, 54, 37, 68]
MONTHLY_HISTORY = [
    (6, "June", 8, 12, 8, 5),
    (7, "July", 12, 9, 7, 9),
    (8, "August", 6, 14, 3, 14),
    (9, "September", 10, 8, 10, 4),
]

def slug(value):
    return re.sub(r"[^a-z0-9]+", ".", value.lower()).strip(".")

def get_or_create_user(username, email, role):
    user = User.query.filter_by(username=username).first()
    if user:
        return user
    user = User(
        username=username,
        email=email,
        password=generate_password_hash(DEMO_PASSWORD),
        role=role,
        account_status="active",
    )
    db.session.add(user)
    db.session.flush()
    return user


def ensure_rubrics(exam):
    rubrics = ExaminationRubric.query.filter_by(examination_id=exam.id).order_by(ExaminationRubric.id).all()
    if not rubrics:
        for criterion, marks, description in [
            ("Conceptual understanding", 30, "Explains the relevant concepts and assumptions."),
            ("Technical execution", 40, "Applies methods correctly and produces a working solution."),
            ("Reasoning and communication", 30, "Interprets results and communicates decisions clearly."),
        ]:
            db.session.add(ExaminationRubric(
                examination_id=exam.id, criterion_name=criterion,
                max_marks=marks, weightage=1.0, description=description,
            ))
        db.session.flush()
        rubrics = ExaminationRubric.query.filter_by(examination_id=exam.id).order_by(ExaminationRubric.id).all()
    return rubrics


def set_completed_evaluation(booking, slot, marks, remarks, published, rubrics):
    evaluation = Evaluation.query.filter_by(booking_id=booking.id).first()
    if evaluation is None:
        evaluation = Evaluation(
            booking_id=booking.id,
            student_id=booking.student_id,
            examiner_id=slot.examiner_id,
        )
        db.session.add(evaluation)
        db.session.flush()

    evaluation.student_id = booking.student_id
    evaluation.examiner_id = slot.examiner_id
    evaluation.total_marks = marks
    evaluation.remarks = remarks
    evaluation.evaluation_date = datetime.combine(slot.date, slot.end_time) + timedelta(minutes=15)
    evaluation.status = "completed"
    evaluation.published = published

    score_values = [round(marks * 0.3), round(marks * 0.4)]
    score_values.append(marks - sum(score_values))
    for rubric, score_value in zip(rubrics, score_values):
        score = EvaluationCriterionScore.query.filter_by(
            evaluation_id=evaluation.id, rubric_id=rubric.id
        ).first()
        if score is None:
            db.session.add(EvaluationCriterionScore(
                evaluation_id=evaluation.id, rubric_id=rubric.id, marks=score_value
            ))
        else:
            score.marks = score_value

    booking.status = "completed"
    return evaluation

def seed_data():
    db.create_all()
    migrate_legacy_examination_times(db.engine)
    with db.engine.begin() as connection:
        columns = {row["name"] for row in connection.exec_driver_sql("PRAGMA table_info(evaluation)").mappings()}
        if "published" not in columns:
            connection.exec_driver_sql("ALTER TABLE evaluation ADD COLUMN published BOOLEAN NOT NULL DEFAULT 0")

    courses = {}
    for code, name, description in COURSES:
        course = Course.query.filter_by(code=code).first()
        if course is None:
            course = Course(code=code, name=name, description=description, status="active")
            db.session.add(course)
            db.session.flush()
        courses[code] = course

    students = []
    for index in range(200):
        first = FIRST_NAMES[index % len(FIRST_NAMES)]
        last = LAST_NAMES[(index * 7 + index // len(FIRST_NAMES)) % len(LAST_NAMES)]
        username = f"{slug(first)}.{slug(last)}.{index + 1:03d}"
        students.append(get_or_create_user(
            username, f"{slug(first)}.{slug(last)}.{index + 1:03d}@example.com", "student"
        ))

    examiners = []
    for index, name in enumerate(EXAMINER_NAMES, start=1):
        username = f"examiner.{slug(name)}.{index:02d}"
        user = get_or_create_user(username, f"{slug(name)}.{index:02d}@example.com", "examiner")
        profile = ExaminerProfile.query.filter_by(user_id=user.id).first()
        if profile is None:
            profile = ExaminerProfile(
                user_id=user.id,
                name=name,
                contact_details=f"+91 90000 {index:05d}",
                department="IITM BS Programme — Programming and Data Science",
            )
            db.session.add(profile)
            db.session.flush()
        examiners.append(profile)

    now = now_ist().replace(second=0, microsecond=0)
    today = date.today()
    for course_index, (code, name, _) in enumerate(COURSES):
        exam_name = f"{code} End Term Viva and Practical — Demo Term 2026"
        exam = Examination.query.filter_by(name=exam_name).first()
        if exam is None:
            exam = Examination(
                course_id=courses[code].id,
                name=exam_name,
                exam_type="practical" if code in {"PYTHON", "DBMS", "PDSA", "MAD1", "JAVA", "MAD2"} else "assessment",
                duration=30,
                max_marks=100,
                slot_creation_start=now - timedelta(days=14),
                slot_creation_end=now - timedelta(days=7),
                slot_booking_start=now - timedelta(days=6),
                slot_booking_end=now + timedelta(days=21),
                status="booking_open",
            )
            db.session.add(exam)
            db.session.flush()
        if not ExaminationRubric.query.filter_by(examination_id=exam.id).first():
            for criterion, marks, description in [
                ("Conceptual understanding", 30, "Explains the relevant concepts and assumptions."),
                ("Technical execution", 40, "Applies methods correctly and produces a working solution."),
                ("Reasoning and communication", 30, "Interprets results and communicates decisions clearly."),
            ]:
                db.session.add(ExaminationRubric(
                    examination_id=exam.id, criterion_name=criterion,
                    max_marks=marks, weightage=1.0, description=description,
                ))

        assigned = []
        for examiner in (examiners[(course_index * 2) % 20], examiners[(course_index * 2 + 1) % 20]):
            assignment = ExaminationExaminer.query.filter_by(
                examination_id=exam.id, examiner_id=examiner.id
            ).first()
            if assignment is None:
                assignment = ExaminationExaminer(
                    examination_id=exam.id, examiner_id=examiner.id, status="active"
                )
                db.session.add(assignment)
            assigned.append(examiner)

        slots = []
        for slot_index, examiner in enumerate(assigned):
            slot = ExaminationSlot.query.filter_by(
                examination_id=exam.id,
                examiner_id=examiner.id,
                start_time=time(9 + slot_index * 2, 0),
            ).order_by(ExaminationSlot.id.asc()).first()
            if slot is None:
                slot = ExaminationSlot(
                    examination_id=exam.id,
                    examiner_id=examiner.id,
                    date=today + timedelta(days=10 + course_index),
                    start_time=time(9 + slot_index * 2, 0),
                    end_time=time(10 + slot_index * 2, 0),
                    max_capacity=10,
                    booked_count=0,
                    meeting_link=f"https://meet.google.com/emp-{code.lower()}-{slot_index + 1}",
                    status="available",
                )
                db.session.add(slot)
                db.session.flush()
            slot.date = today + timedelta(days=10 + course_index)
            slot.max_capacity = UPCOMING_SLOT_CAPACITIES[course_index][slot_index]
            slots.append(slot)

        first_count, second_count = UPCOMING_SLOT_BOOKINGS[course_index]
        for local_index in range(20):
            student = students[course_index * 20 + local_index]
            desired_slot = slots[0] if local_index < first_count else (
                slots[1] if local_index < first_count + second_count else None
            )
            student_exam_bookings = (
                Booking.query.join(ExaminationSlot)
                .filter(
                    Booking.student_id == student.id,
                    ExaminationSlot.examination_id == exam.id,
                )
                .all()
            )
            existing_bookings = [booking for booking in student_exam_bookings if booking.status == "booked"]
            booking = existing_bookings[0] if existing_bookings else None

            completed_bookings = [item for item in student_exam_bookings if item.status == "completed"]
            if completed_bookings:
                rubrics = ensure_rubrics(exam)
                for completed_booking in completed_bookings:
                    evaluation = completed_booking.evaluation
                    if evaluation and evaluation.status == "completed" and evaluation.total_marks is not None and not evaluation.criterion_scores:
                        set_completed_evaluation(
                            completed_booking,
                            completed_booking.slot,
                            evaluation.total_marks,
                            evaluation.remarks or "Completed examination evaluation.",
                            evaluation.published,
                            rubrics,
                        )
                for existing in existing_bookings:
                    existing.status = "cancelled"
                    if existing.evaluation and existing.evaluation.status == "pending":
                        db.session.delete(existing.evaluation)
                continue

            if desired_slot is None:
                for existing in existing_bookings:
                    existing.status = "cancelled"
                    if existing.evaluation and existing.evaluation.status == "pending":
                        db.session.delete(existing.evaluation)
                continue

            if booking is None:
                booking = Booking(
                    student_id=student.id,
                    slot_id=desired_slot.id,
                    status="booked",
                )
                db.session.add(booking)
                db.session.flush()
            else:
                booking.slot_id = desired_slot.id

            if booking.status == "booked" and booking.evaluation is None:
                db.session.add(Evaluation(
                    booking_id=booking.id,
                    student_id=student.id,
                    examiner_id=desired_slot.examiner_id,
                    total_marks=None,
                    remarks=None,
                    status="pending",
                ))
            elif booking.evaluation and booking.evaluation.status == "pending":
                booking.evaluation.examiner_id = desired_slot.examiner_id

        for slot in slots:
            slot.booked_count = Booking.query.filter(
                Booking.slot_id == slot.id,
                Booking.status.in_(["booked", "completed"]),
            ).count()
            slot.status = "full" if slot.booked_count >= slot.max_capacity else "available"

        target_slot_ids = {slot.id for slot in slots}
        for obsolete_slot in ExaminationSlot.query.filter_by(examination_id=exam.id).all():
            if obsolete_slot.id in target_slot_ids:
                continue
            if obsolete_slot.examiner_id in {examiner.id for examiner in assigned} and obsolete_slot.start_time in (time(9, 0), time(11, 0)):
                remaining_bookings = Booking.query.filter(
                    Booking.slot_id == obsolete_slot.id,
                    Booking.status.in_(["booked", "completed"]),
                ).count()
                if remaining_bookings == 0:
                    obsolete_slot.booked_count = 0
                    obsolete_slot.status = "cancelled"

    for course_index, (code, _, _) in enumerate(COURSES[:4]):
        exam_name = f"{code} October 2026 End Term Examination — Completed Demo"
        exam = Examination.query.filter_by(name=exam_name).first()
        if exam is None:
            exam = Examination(
                course_id=courses[code].id,
                name=exam_name,
                exam_type="practical" if code in {"PYTHON", "DBMS", "PDSA"} else "assessment",
                duration=30,
                max_marks=100,
                slot_creation_start=datetime(2026, 9, 1),
                slot_creation_end=datetime(2026, 9, 10),
                slot_booking_start=datetime(2026, 9, 11),
                slot_booking_end=datetime(2026, 10, 10),
                status="closed",
            )
            db.session.add(exam)
            db.session.flush()

        if not ExaminationRubric.query.filter_by(examination_id=exam.id).first():
            for criterion, marks, description in [
                ("Conceptual understanding", 30, "Explains the relevant concepts and assumptions."),
                ("Technical execution", 40, "Applies methods correctly and produces a working solution."),
                ("Reasoning and communication", 30, "Interprets results and communicates decisions clearly."),
            ]:
                db.session.add(ExaminationRubric(
                    examination_id=exam.id, criterion_name=criterion,
                    max_marks=marks, weightage=1.0, description=description,
                ))

        historical_examiners = [examiners[course_index * 2], examiners[course_index * 2 + 1]]
        for examiner in historical_examiners:
            assignment = ExaminationExaminer.query.filter_by(
                examination_id=exam.id, examiner_id=examiner.id
            ).first()
            if assignment is None:
                db.session.add(ExaminationExaminer(
                    examination_id=exam.id, examiner_id=examiner.id, status="active"
                ))

        exam_date = date(2026, 10, 12 + course_index)
        historical_slots = []
        for slot_index, examiner in enumerate(historical_examiners):
            slot = ExaminationSlot.query.filter_by(
                examination_id=exam.id,
                examiner_id=examiner.id,
                date=exam_date,
                start_time=time(9 + slot_index * 2, 0),
            ).first()
            if slot is None:
                slot = ExaminationSlot(
                    examination_id=exam.id,
                    examiner_id=examiner.id,
                    date=exam_date,
                    start_time=time(9 + slot_index * 2, 0),
                    end_time=time(10 + slot_index * 2, 0),
                    max_capacity=10,
                    booked_count=0,
                    meeting_link=f"https://meet.google.com/emp-{code.lower()}-oct-{slot_index + 1}",
                    status="available",
                )
                db.session.add(slot)
                db.session.flush()
            historical_slots.append(slot)

        rubrics = ensure_rubrics(exam)
        slot_capacity = HISTORICAL_SLOT_CAPACITIES[course_index]
        for slot_index, slot in enumerate(historical_slots):
            slot.max_capacity = slot_capacity[slot_index]

        for local_index in range(20):
            student = students[course_index * 20 + local_index]
            slot_index = local_index // 10
            slot = historical_slots[slot_index]
            booking = Booking.query.filter_by(student_id=student.id, slot_id=slot.id).first()
            if booking is None:
                booking = Booking(
                    student_id=student.id,
                    slot_id=slot.id,
                    booking_date=datetime(2026, 9, 20 + (local_index % 10)),
                    status="completed",
                )
                db.session.add(booking)
                db.session.flush()
                slot.booked_count += 1
            else:
                booking.status = "completed"
            if local_index % 3 == 0:
                booking.booking_date = datetime(2026, 10, 1 + (local_index % 10))
            else:
                booking.booking_date = datetime(2026, 9, 20 + (local_index % 10))

            marks = HISTORICAL_MARKS[(local_index * 7 + course_index * 3) % len(HISTORICAL_MARKS)]
            set_completed_evaluation(
                booking,
                slot,
                marks,
                "Completed during the October 2026 end term examination.",
                published=course_index in (0, 2),
                rubrics=rubrics,
            )

        for slot in historical_slots:
            slot.booked_count = Booking.query.filter(
                Booking.slot_id == slot.id,
                Booking.status.in_(["booked", "completed"]),
            ).count()
            slot.status = "completed"

    for month, month_name, capacity_a, capacity_b, booked_a, booked_b in MONTHLY_HISTORY:
        course_index = month - 2
        code, _, _ = COURSES[course_index]
        exam_name = f"{code} {month_name} 2026 Assessment — Completed Demo"
        exam = Examination.query.filter_by(name=exam_name).first()
        if exam is None:
            exam = Examination(
                course_id=courses[code].id,
                name=exam_name,
                exam_type="assessment",
                duration=30,
                max_marks=100,
                slot_creation_start=datetime(2026, month, 1),
                slot_creation_end=datetime(2026, month, 4),
                slot_booking_start=datetime(2026, month, 5),
                slot_booking_end=datetime(2026, month, 20),
                status="completed",
            )
            db.session.add(exam)
            db.session.flush()

        examiner_pair = [examiners[course_index * 2], examiners[course_index * 2 + 1]]
        for examiner in examiner_pair:
            assignment = ExaminationExaminer.query.filter_by(
                examination_id=exam.id, examiner_id=examiner.id
            ).first()
            if assignment is None:
                db.session.add(ExaminationExaminer(
                    examination_id=exam.id, examiner_id=examiner.id, status="active"
                ))

        rubrics = ensure_rubrics(exam)
        exam_date = date(2026, month, 25)
        capacities = [capacity_a, capacity_b]
        bookings_per_slot = [booked_a, booked_b]
        monthly_slots = []
        for slot_index, examiner in enumerate(examiner_pair):
            slot = ExaminationSlot.query.filter_by(
                examination_id=exam.id,
                examiner_id=examiner.id,
                date=exam_date,
                start_time=time(9 + slot_index * 2, 0),
            ).first()
            if slot is None:
                slot = ExaminationSlot(
                    examination_id=exam.id,
                    examiner_id=examiner.id,
                    date=exam_date,
                    start_time=time(9 + slot_index * 2, 0),
                    end_time=time(10 + slot_index * 2, 0),
                    max_capacity=capacities[slot_index],
                    booked_count=0,
                    meeting_link=f"https://meet.google.com/emp-{code.lower()}-{month_name.lower()}-{slot_index + 1}",
                    status="available",
                )
                db.session.add(slot)
                db.session.flush()
            slot.max_capacity = capacities[slot_index]
            monthly_slots.append(slot)

        local_index = 0
        for slot_index, slot in enumerate(monthly_slots):
            for _ in range(bookings_per_slot[slot_index]):
                student = students[(course_index * 20 + local_index) % len(students)]
                local_index += 1
                booking = Booking.query.filter_by(student_id=student.id, slot_id=slot.id).first()
                if booking is None:
                    booking = Booking(
                        student_id=student.id,
                        slot_id=slot.id,
                        booking_date=datetime(2026, month, 5 + (local_index % 15)),
                        status="completed",
                    )
                    db.session.add(booking)
                    db.session.flush()
                else:
                    booking.booking_date = datetime(2026, month, 5 + (local_index % 15))
                    booking.status = "completed"

                marks = HISTORICAL_MARKS[(local_index * 7 + month) % len(HISTORICAL_MARKS)]
                set_completed_evaluation(
                    booking,
                    slot,
                    marks,
                    f"Completed during the {month_name} 2026 assessment.",
                    published=month in (6, 8),
                    rubrics=rubrics,
                )

        for slot_index, slot in enumerate(monthly_slots):
            slot.booked_count = Booking.query.filter(
                Booking.slot_id == slot.id,
                Booking.status.in_(["booked", "completed"]),
            ).count()
            slot.status = "completed"

    current_time = now_ist()
    for slot in ExaminationSlot.query.all():
        slot.booked_count = Booking.query.filter(
            Booking.slot_id == slot.id,
            Booking.status.in_(["booked", "completed"]),
        ).count()
        if slot.status == "cancelled":
            continue
        if datetime.combine(slot.date, slot.end_time) <= current_time:
            slot.status = "completed"
        elif slot.booked_count >= slot.max_capacity:
            slot.status = "full"
        else:
            slot.status = "available"

    db.session.commit()
    print("Seeded demo data for 200 students, 10 courses, 20 examiners and 18 demo examinations.")
    print("Upcoming slots have mixed capacity use; June through October results include passes and fails.")
    print(f"Demo password for seeded accounts: {DEMO_PASSWORD}")

if __name__ == "__main__":
    with app.app_context():
        seed_data()
