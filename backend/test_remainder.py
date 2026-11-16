from datetime import date, datetime, time, timedelta

from app import app
from utils.data_time import now_ist
from models import (
    db,
    User,
    Course,
    ExaminerProfile,
    Examination,
    ExaminationSlot,
    Booking
)

with app.app_context():

    student = User(
        username="test_student",
        email="YOUR_GMAIL@gmail.com",  # Replace with your Gmail
        password="dummy_password",
        role="student"
    )

    examiner_user = User(
        username="test_examiner",
        email="examiner_dummy@gmail.com",
        password="dummy_password",
        role="examiner"
    )

    db.session.add_all([student, examiner_user])
    db.session.flush()

    examiner = ExaminerProfile(
        user_id=examiner_user.id,
        name="Dr. Test Examiner",
        department="Computer Science",
        contact_details="9876543210"
    )

    course = Course(
        code="MAD101",
        name="Modern Application Development",
        description="Test course for email reminders",
        status="active"
    )

    db.session.add_all([examiner, course])
    db.session.flush()

    examination = Examination(
        course_id=course.id,
        name="MAD-1 Test Examination",
        exam_type="viva",
        duration=30,
        max_marks=100,
        slot_creation_start=now_ist(),
        slot_creation_end=now_ist() + timedelta(days=2),
        slot_booking_start=now_ist(),
        slot_booking_end=now_ist() + timedelta(days=2),
        status="booking_open"
    )

    db.session.add(examination)
    db.session.flush()

    slot = ExaminationSlot(
        examination_id=examination.id,
        examiner_id=examiner.id,
        date=date.today() + timedelta(days=1),
        start_time=time(10, 0),
        end_time=time(10, 30),
        max_capacity=1,
        available_seats=0,
        meeting_link="https://meet.google.com/test-link",
        status="full"
    )

    db.session.add(slot)
    db.session.flush()

    booking = Booking(
        student_id=student.id,
        slot_id=slot.id,
        status="booked"
    )

    db.session.add(booking)

    db.session.commit()

    print("Dummy booking created successfully!")
    print("Student email:", student.email)
    print("Exam date:", slot.date)
    print("Booking status:", booking.status)
