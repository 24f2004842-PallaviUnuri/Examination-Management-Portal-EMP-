"""Seed a realistic, repeatable demo dataset for the EMP application.

Run from this directory with ``python seed_data.py``. Demo accounts use the
password ``DemoPass!2026`` and reserved ``example.com`` email addresses.
"""

from datetime import date, datetime, time, timedelta
import re

from werkzeug.security import generate_password_hash

from app import app
from models import (
    Booking,
    Course,
    Examination,
    ExaminationExaminer,
    ExaminationRubric,
    ExaminationSlot,
    ExaminerProfile,
    Evaluation,
    User,
    db,
)


DEMO_PASSWORD = "DemoPass!2026"

# Course titles and codes follow IIT Madras Diploma programme academics.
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


def seed_data():
    db.create_all()

    # Keep this seed safe to rerun: only create our named demo records when absent.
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

    now = datetime.utcnow().replace(second=0, microsecond=0)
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

        # Two examiners and two daily slots per course; capacity totals 20 students.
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
                examination_id=exam.id, examiner_id=examiner.id,
                date=today + timedelta(days=10 + course_index),
                start_time=time(9 + slot_index * 2, 0),
            ).first()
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
            slots.append(slot)

        # Twenty students per course, split across two ten-seat slots.
        for local_index in range(20):
            student = students[course_index * 20 + local_index]
            slot = slots[local_index // 10]
            booking = Booking.query.filter_by(student_id=student.id, slot_id=slot.id).first()
            if booking is None:
                booking = Booking(student_id=student.id, slot_id=slot.id, status="booked")
                db.session.add(booking)
                db.session.flush()
                slot.booked_count += 1
            if booking.status == "booked" and booking.evaluation is None:
                db.session.add(Evaluation(
                    booking_id=booking.id,
                    student_id=student.id,
                    examiner_id=slot.examiner_id,
                    total_marks=None,
                    remarks=None,
                    status="pending",
                ))

        for slot in slots:
            slot.status = "full" if slot.booked_count >= slot.max_capacity else "available"

    # Add a small historical batch so the dashboard and reports include completed
    # October exams alongside the upcoming booking period above.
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

        # Twenty completed candidates per historical course, split into 10-seat slots.
        for local_index in range(20):
            student = students[course_index * 20 + local_index]
            slot = historical_slots[local_index // 10]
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

            marks = 58 + ((course_index * 11 + local_index * 7) % 41)
            evaluation = Evaluation.query.filter_by(booking_id=booking.id).first()
            if evaluation is None:
                evaluation = Evaluation(
                    booking_id=booking.id,
                    student_id=student.id,
                    examiner_id=slot.examiner_id,
                    total_marks=marks,
                    remarks="Completed during the October 2026 end term examination.",
                    evaluation_date=datetime.combine(slot.date, slot.end_time) + timedelta(minutes=15),
                    status="completed",
                )
                db.session.add(evaluation)
            else:
                evaluation.student_id = student.id
                evaluation.examiner_id = slot.examiner_id
                evaluation.total_marks = marks
                evaluation.remarks = "Completed during the October 2026 end term examination."
                evaluation.evaluation_date = datetime.combine(slot.date, slot.end_time) + timedelta(minutes=15)
                evaluation.status = "completed"

        for slot in historical_slots:
            slot.status = "full" if slot.booked_count >= slot.max_capacity else "available"

    db.session.commit()
    print("Seed complete: 200 students, 10 courses, 14 examinations, 20 examiners.")
    print("Upcoming exams include booked slots and pending evaluations; four October 2026 exams are completed.")
    print(f"Demo password for seeded accounts: {DEMO_PASSWORD}")


if __name__ == "__main__":
    with app.app_context():
        seed_data()
