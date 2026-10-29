from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def get_utc_now():
    return datetime.now(timezone.utc)


# ============================================================
# 1. USER MODEL
# ============================================================

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student")  # admin, examiner, student
    account_status = db.Column(db.String(20), nullable=False, default="active")  # active, suspended, deactivated
    created_at = db.Column(db.DateTime(timezone=True), default=get_utc_now, nullable=False)
    updated_at = db.Column(db.DateTime(timezone=True), default=get_utc_now, onupdate=get_utc_now, nullable=False)


# ============================================================
# 2. COURSE MODEL
# ============================================================

class Course(db.Model):
    __tablename__ = "course"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default="active")  # active, inactive

    examinations = db.relationship("Examination", backref="course", cascade="all, delete-orphan", lazy=True)


# ============================================================
# 3. EXAMINER PROFILE MODEL
# ============================================================

class ExaminerProfile(db.Model):
    __tablename__ = "examiner_profile"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    contact_details = db.Column(db.String(120))
    department = db.Column(db.String(120))

    user = db.relationship("User", backref=db.backref("examiner_profile", uselist=False))
    slots = db.relationship("ExaminationSlot", backref="examiner", cascade="all, delete-orphan", lazy=True)
    evaluations = db.relationship("Evaluation", backref="examiner", cascade="all, delete-orphan", lazy=True)


# ============================================================
# 4. EXAMINATION MODEL
# ============================================================

class Examination(db.Model):
    __tablename__ = "examination"

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id"), nullable=False)
    name = db.Column(db.String(100), unique=True, nullable=False)
    exam_type = db.Column(db.String(30), nullable=False)  # viva, practical, project_demo, assessment
    duration = db.Column(db.Integer, nullable=False)
    max_marks = db.Column(db.Integer, nullable=False)
    slot_creation_start = db.Column(db.DateTime, nullable=False)
    slot_creation_end = db.Column(db.DateTime, nullable=False)
    slot_booking_start = db.Column(db.DateTime, nullable=False)
    slot_booking_end = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default="draft")  # draft, slot_creation, booking_open, closed, completed
    created_at = db.Column(db.DateTime(timezone=True), default=get_utc_now)

    rubrics = db.relationship("ExaminationRubric", backref="examination", cascade="all, delete-orphan", lazy=True)
    slots = db.relationship("ExaminationSlot", backref="examination", cascade="all, delete-orphan", lazy=True)


# ============================================================
# 5. EXAMINATION RUBRIC MODEL
# ============================================================

class ExaminationRubric(db.Model):
    __tablename__ = "examination_rubric"

    id = db.Column(db.Integer, primary_key=True)
    examination_id = db.Column(db.Integer, db.ForeignKey("examination.id"), nullable=False)
    criterion_name = db.Column(db.String(120), nullable=False)
    max_marks = db.Column(db.Integer, nullable=False)
    weightage = db.Column(db.Float, default=1.0)
    description = db.Column(db.Text)


# ============================================================
# 6. EXAMINATION SLOT MODEL
# ============================================================

class ExaminationSlot(db.Model):
    __tablename__ = "examination_slot"

    id = db.Column(db.Integer, primary_key=True)
    examination_id = db.Column(db.Integer, db.ForeignKey("examination.id"), nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey("examiner_profile.id"), nullable=False)
    date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.Time, nullable=False)
    end_time = db.Column(db.Time, nullable=False)
    max_capacity = db.Column(db.Integer, nullable=False)
    available_seats = db.Column(db.Integer, nullable=False)
    meeting_link = db.Column(db.String(255))
    status = db.Column(db.String(20), default="available")  # available, full, cancelled, completed
    created_at = db.Column(db.DateTime(timezone=True), default=get_utc_now)

    bookings = db.relationship("Booking", backref="slot", cascade="all, delete-orphan", lazy=True)


# ============================================================
# 7. BOOKING MODEL
# ============================================================

class Booking(db.Model):
    __tablename__ = "booking"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    slot_id = db.Column(db.Integer, db.ForeignKey("examination_slot.id"), nullable=False)
    booking_date = db.Column(db.DateTime(timezone=True), default=get_utc_now)
    status = db.Column(db.String(20), default="booked")  # booked, cancelled, completed

    student = db.relationship("User", backref=db.backref("bookings", cascade="all, delete-orphan"))
    evaluation = db.relationship("Evaluation", backref="booking", uselist=False, cascade="all, delete-orphan")

    __table_args__ = (
        db.UniqueConstraint("student_id", "slot_id", name="uq_student_slot"),
    )


# ============================================================
# 8. EVALUATION MODEL
# ============================================================

class Evaluation(db.Model):
    __tablename__ = "evaluation"

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey("booking.id"), unique=True, nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey("examiner_profile.id"), nullable=False)
    total_marks = db.Column(db.Float)
    remarks = db.Column(db.Text)
    evaluation_date = db.Column(db.DateTime(timezone=True), default=get_utc_now)
    status = db.Column(db.String(20), default="pending")  # pending, completed

    student = db.relationship("User", backref=db.backref("evaluations", cascade="all, delete-orphan"))


# ============================================================
# 9. NOTIFICATION MODEL
# ============================================================

class Notification(db.Model):
    __tablename__ = "notification"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime(timezone=True), default=get_utc_now)

    user = db.relationship("User", backref="notifications")