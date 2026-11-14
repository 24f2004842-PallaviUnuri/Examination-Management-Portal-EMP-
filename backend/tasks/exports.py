
import csv
import os
import uuid
import logging
from datetime import datetime

from flask import current_app

from models import db, Booking, ExaminationSlot, Evaluation, User, Notification

logger = logging.getLogger(__name__)

def get_export_path(filename):
    """Returns the full path for a file in the exports directory."""
    export_folder = current_app.config["EXPORT_FOLDER"]
    os.makedirs(export_folder, exist_ok=True)
    return os.path.join(export_folder, filename)

def notify_user(user_id, message):
    """
    Creates an in-app notification record for the user.

    Args:
        user_id (int): The user to notify.
        message (str): The notification message.
    """
    try:
        notification = Notification(
            user_id=user_id,
            message=message,
            is_read=False
        )
        db.session.add(notification)
        db.session.commit()
        logger.info(f"Notification saved for user {user_id}: {message}")
    except Exception as e:
        db.session.rollback()
        logger.error(f"Failed to save notification for user {user_id}: {e}")

def export_student_results(user_id):
    """
    Celery task: Export a student's complete exam booking and
    result history to a CSV file.

    Args:
        user_id (int): The ID of the student requesting the export.

    Returns:
        dict: {
            "status": "success" or "failed",
            "filename": "export_<task_id>.csv",
            "rows": number of rows written
        }
    """

    logger.info(f"[export_student_results] Starting export for user_id={user_id}")

    try:
        bookings = (
            Booking.query
            .join(ExaminationSlot)                  
            .filter(Booking.student_id == user_id)
            .order_by(ExaminationSlot.date.desc())
            .all()
        )

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename  = f"student_{user_id}_results_{timestamp}.csv"
        filepath  = get_export_path(filename)

        fieldnames = [
            "Booking ID",
            "Examination",
            "Course",
            "Exam Type",
            "Slot Date",
            "Start Time",
            "End Time",
            "Examiner",
            "Booking Status",
            "Total Marks",
            "Remarks",
            "Evaluation Status"
        ]

        rows_written = 0

        with open(filepath, mode="w", newline="", encoding="utf-8") as csv_file:

            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
            writer.writeheader()      # Write column headers

            for booking in bookings:
                slot        = booking.slot
                examination = slot.examination
                examiner    = slot.examiner

                evaluation = booking.evaluation

                writer.writerow({
                    "Booking ID":         booking.id,
                    "Examination":        examination.name,
                    "Course":             examination.course.name,
                    "Exam Type":          examination.exam_type,
                    "Slot Date":          slot.date.strftime("%d-%m-%Y"),
                    "Start Time":         slot.start_time.strftime("%H:%M"),
                    "End Time":           slot.end_time.strftime("%H:%M"),
                    "Examiner":           examiner.name,
                    "Booking Status":     booking.status,
                    "Total Marks":        evaluation.total_marks if evaluation else "Not evaluated",
                    "Remarks":            evaluation.remarks if evaluation else "",
                    "Evaluation Status":  evaluation.status if evaluation else "pending"
                })

                rows_written += 1

        logger.info(
            f"[export_student_results] CSV written: {filename} ({rows_written} rows)"
        )

        notify_user(
            user_id=user_id,
            message=(
                f"Your exam result export is ready! "
                f"File: {filename}. "
                f"({rows_written} records exported)"
            )
        )

        return {
            "status":   "success",
            "filename": filename,
            "rows":     rows_written
        }

    except Exception as e:
        logger.error(f"[export_student_results] Export failed for user {user_id}: {e}")

        notify_user(
            user_id=user_id,
            message="Your exam result export failed. Please try again."
        )

        return {
            "status": "failed",
            "error":  str(e)
        }

def export_exam_bookings(exam_id, requested_by):
    """
    Celery task: Admin exports all booking records for a
    specific examination to CSV.

    Args:
        exam_id      (int): The examination to export.
        requested_by (int): Admin user_id who triggered the export.

    Returns:
        dict: Status and filename.
    """

    logger.info(
        f"[export_exam_bookings] Starting export for exam_id={exam_id}"
    )

    try:
        from models import Examination

        examination = Examination.query.get(exam_id)

        if not examination:
            return {"status": "failed", "error": "Examination not found"}

        all_bookings = (
            Booking.query
            .join(ExaminationSlot)
            .filter(ExaminationSlot.examination_id == exam_id)
            .order_by(ExaminationSlot.date.asc())
            .all()
        )

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = examination.name.replace(" ", "_")
        filename  = f"exam_{exam_id}_{safe_name}_{timestamp}.csv"
        filepath  = get_export_path(filename)

        fieldnames = [
            "Booking ID",
            "Student Username",
            "Student Email",
            "Slot Date",
            "Start Time",
            "End Time",
            "Examiner",
            "Booking Status",
            "Total Marks",
            "Remarks",
            "Evaluation Status"
        ]

        rows_written = 0

        with open(filepath, mode="w", newline="", encoding="utf-8") as csv_file:

            writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
            writer.writeheader()

            for booking in all_bookings:
                slot       = booking.slot
                student    = booking.student
                examiner   = slot.examiner
                evaluation = booking.evaluation

                writer.writerow({
                    "Booking ID":         booking.id,
                    "Student Username":   student.username,
                    "Student Email":      student.email,
                    "Slot Date":          slot.date.strftime("%d-%m-%Y"),
                    "Start Time":         slot.start_time.strftime("%H:%M"),
                    "End Time":           slot.end_time.strftime("%H:%M"),
                    "Examiner":           examiner.name,
                    "Booking Status":     booking.status,
                    "Total Marks":        evaluation.total_marks if evaluation else "Not evaluated",
                    "Remarks":            evaluation.remarks if evaluation else "",
                    "Evaluation Status":  evaluation.status if evaluation else "pending"
                })

                rows_written += 1

        logger.info(
            f"[export_exam_bookings] CSV written: {filename} ({rows_written} rows)"
        )

        notify_user(
            user_id=requested_by,
            message=(
                f"Export for '{examination.name}' is ready! "
                f"File: {filename} ({rows_written} records)"
            )
        )

        return {
            "status":   "success",
            "filename": filename,
            "rows":     rows_written
        }

    except Exception as e:
        logger.error(
            f"[export_exam_bookings] Export failed for exam {exam_id}: {e}"
        )

        notify_user(
            user_id=requested_by,
            message=f"Export for exam ID {exam_id} failed. Please try again."
        )

        return {"status": "failed", "error": str(e)}
