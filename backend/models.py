from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from utils.data_time import get_utc_now

db = SQLAlchemy()


# ============================================================
# 1. USER MODEL
# ============================================================

class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student")
    account_status = db.Column(db.String(20), nullable=False, default="active")
    created_at = db.Column(db.DateTime, default=get_utc_now, nullable=False)
    updated_at = db.Column(db.DateTime, default=get_utc_now, onupdate=get_utc_now, nullable=False)

    # --------------------------------------------------------
    # Relationships
    # --------------------------------------------------------

    examiner_profile = db.relationship("ExaminerProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    bookings = db.relationship("Booking", back_populates="student", cascade="all, delete-orphan", lazy=True)
    evaluations = db.relationship("Evaluation", back_populates="student", cascade="all, delete-orphan", lazy=True)
    notifications = db.relationship("Notification", back_populates="user", cascade="all, delete-orphan", lazy=True)


# ============================================================
# 2. COURSE MODEL
# ============================================================

class Course(db.Model):
    __tablename__ = "course"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), default="active", nullable=False)

    # --------------------------------------------------------
    # Relationships
    # --------------------------------------------------------

    examinations = db.relationship("Examination", back_populates="course", cascade="all, delete-orphan", lazy=True)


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

    # --------------------------------------------------------
    # Relationships
    # --------------------------------------------------------

    user = db.relationship("User", back_populates="examiner_profile")
    slots = db.relationship("ExaminationSlot", back_populates="examiner", cascade="all, delete-orphan", lazy=True)
    evaluations = db.relationship("Evaluation", back_populates="examiner", cascade="all, delete-orphan", lazy=True)
    assigned_examinations = db.relationship("ExaminationExaminer", back_populates="examiner", lazy=True)


# ============================================================
# 4. EXAMINATION MODEL
# ============================================================

class Examination(db.Model):
    __tablename__ = "examination"

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey("course.id"), nullable=False)
    name = db.Column(db.String(100), unique=True, nullable=False)
    exam_type = db.Column(db.String(30), nullable=False)
    duration = db.Column(db.Integer, nullable=False)
    max_marks = db.Column(db.Integer, nullable=False)
    slot_creation_start = db.Column(db.DateTime, nullable=False)
    slot_creation_end = db.Column(db.DateTime, nullable=False)
    slot_booking_start = db.Column(db.DateTime, nullable=False)
    slot_booking_end = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), default="draft", nullable=False)
    created_at = db.Column(db.DateTime, default=get_utc_now, nullable=False)

    # --------------------------------------------------------
    # Relationships
    # --------------------------------------------------------

    course = db.relationship("Course", back_populates="examinations")
    rubrics = db.relationship("ExaminationRubric", back_populates="examination", cascade="all, delete-orphan", lazy=True)
    slots = db.relationship("ExaminationSlot", back_populates="examination", cascade="all, delete-orphan", lazy=True)
    assigned_examiners = db.relationship("ExaminationExaminer", back_populates="examination", cascade="all, delete-orphan", lazy=True)


# ============================================================
# 5. EXAMINATION EXAMINER MODEL
# ============================================================

class ExaminationExaminer(db.Model):
    __tablename__ = "examination_examiner"

    id = db.Column(db.Integer, primary_key=True)
    examination_id = db.Column(db.Integer, db.ForeignKey("examination.id"), nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey("examiner_profile.id"), nullable=False)
    assigned_at = db.Column(db.DateTime, default=get_utc_now, nullable=False)
    status = db.Column(db.String(20), default="active", nullable=False)

    # --------------------------------------------------------
    # Relationships
    # --------------------------------------------------------

    examination = db.relationship("Examination", back_populates="assigned_examiners")
    examiner = db.relationship("ExaminerProfile", back_populates="assigned_examinations")

    __table_args__ = (
        db.UniqueConstraint("examination_id", "examiner_id", name="uq_examination_examiner"),
    )


# ============================================================
# 6. EXAMINATION RUBRIC MODEL
# ============================================================

class ExaminationRubric(db.Model):
    __tablename__ = "examination_rubric"

    id = db.Column(db.Integer, primary_key=True)
    examination_id = db.Column(db.Integer, db.ForeignKey("examination.id"), nullable=False)
    criterion_name = db.Column(db.String(120), nullable=False)
    max_marks = db.Column(db.Integer, nullable=False)
    weightage = db.Column(db.Float, default=1.0, nullable=False)
    description = db.Column(db.Text)

    # --------------------------------------------------------
    # Relationships
    # --------------------------------------------------------

    examination = db.relationship("Examination", back_populates="rubrics")


# ============================================================
# 7. EXAMINATION SLOT MODEL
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
    booked_count = db.Column(db.Integer, nullable=False)
    meeting_link = db.Column(db.String(255))
    status = db.Column(db.String(20), default="available", nullable=False)
    created_at = db.Column(db.DateTime, default=get_utc_now, nullable=False)

    # --------------------------------------------------------
    # Relationships
    # --------------------------------------------------------

    examination = db.relationship("Examination", back_populates="slots")
    examiner = db.relationship("ExaminerProfile", back_populates="slots")
    bookings = db.relationship("Booking", back_populates="slot", cascade="all, delete-orphan", lazy=True)

    __table_args__ = (
        db.UniqueConstraint("examination_id", "examiner_id", "date", "start_time", "end_time", name="uq_examination_examiner_slot"),
    )


# ============================================================
# 8. BOOKING MODEL
# ============================================================

class Booking(db.Model):
    __tablename__ = "booking"

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    slot_id = db.Column(db.Integer, db.ForeignKey("examination_slot.id"), nullable=False)
    booking_date = db.Column(db.DateTime, default=get_utc_now, nullable=False)
    status = db.Column(db.String(20), default="booked", nullable=False)

    # --------------------------------------------------------
    # Relationships
    # --------------------------------------------------------

    student = db.relationship("User", back_populates="bookings")
    slot = db.relationship("ExaminationSlot", back_populates="bookings")
    evaluation = db.relationship("Evaluation", back_populates="booking", uselist=False, cascade="all, delete-orphan")

    __table_args__ = (
        db.UniqueConstraint("student_id", "slot_id", name="uq_student_slot"),
    )


# ============================================================
# 9. EVALUATION MODEL
# ============================================================

class Evaluation(db.Model):
    __tablename__ = "evaluation"

    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey("booking.id"), unique=True, nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey("examiner_profile.id"), nullable=False)
    total_marks = db.Column(db.Float)
    remarks = db.Column(db.Text)
    evaluation_date = db.Column(db.DateTime, default=get_utc_now, nullable=False)
    status = db.Column(db.String(20), default="pending", nullable=False)

    # --------------------------------------------------------
    # Relationships
    # --------------------------------------------------------

    booking = db.relationship("Booking", back_populates="evaluation")
    student = db.relationship("User", back_populates="evaluations")
    examiner = db.relationship("ExaminerProfile", back_populates="evaluations")


# ============================================================
# 10. NOTIFICATION MODEL
# ============================================================

class Notification(db.Model):
    __tablename__ = "notification"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=get_utc_now, nullable=False)

    # --------------------------------------------------------
    # Relationships
    # --------------------------------------------------------

    user = db.relationship("User", back_populates="notifications")