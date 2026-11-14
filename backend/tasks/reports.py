
import logging
from datetime import date, timedelta
from calendar import monthrange

from flask import current_app, render_template

from models import db, Examination, ExaminationSlot, Booking, ExaminerProfile, User
from .reminders import send_email

logger = logging.getLogger(__name__)

def generate_monthly_report():

    today = date.today()

    first_of_this_month = today.replace(day=1)

    report_month_end = first_of_this_month - timedelta(days=1)

    report_month_start = report_month_end.replace(day=1)

    month_label = report_month_start.strftime("%B %Y")

    logger.info(f"[generate_monthly_report] Generating report for {month_label}")

    slots_in_month = (
        ExaminationSlot.query
        .filter(
            ExaminationSlot.date >= report_month_start,
            ExaminationSlot.date <= report_month_end
        )
        .all()
    )

    exam_ids_in_month = list({slot.examination_id for slot in slots_in_month})

    total_exams = len(exam_ids_in_month)

    slot_ids_in_month = [slot.id for slot in slots_in_month]

    total_participants = (
        Booking.query
        .filter(
            Booking.slot_id.in_(slot_ids_in_month),
            Booking.status.in_(["booked", "completed"])
        )
        .count()
    )

    unique_examiner_ids = {slot.examiner_id for slot in slots_in_month}
    total_examiners = len(unique_examiner_ids)

    exam_breakdown = []

    for exam_id in exam_ids_in_month:

        examination = Examination.query.get(exam_id)

        if not examination:
            continue

        exam_slots = [s for s in slots_in_month if s.examination_id == exam_id]
        exam_slot_ids = [s.id for s in exam_slots]

        exam_bookings = Booking.query.filter(
            Booking.slot_id.in_(exam_slot_ids),
            Booking.status.in_(["booked", "completed"])
        ).count()

        exam_examiner_ids = {s.examiner_id for s in exam_slots}

        exam_breakdown.append({
            "exam_name":    examination.name,
            "course":       examination.course.name,
            "exam_type":    examination.exam_type,
            "total_slots":  len(exam_slots),
            "participants": exam_bookings,
            "examiners":    len(exam_examiner_ids)
        })

    exam_breakdown.sort(key=lambda x: x["participants"], reverse=True)

    current_app.jinja_env.cache.clear()

    html_body = render_template(
        "monthly_report.html",
        month_label        = month_label,
        report_start       = report_month_start.strftime("%d %B %Y"),
        report_end         = report_month_end.strftime("%d %B %Y"),
        total_exams        = total_exams,
        total_participants = total_participants,
        total_examiners    = total_examiners,
        exam_breakdown     = exam_breakdown,
        generated_on       = date.today().strftime("%d %B %Y")
    )

    recipient_email = current_app.config["MAIL_USERNAME"]
    subject     = f"[EMP] Monthly Examination Report — {month_label}"

    success = send_email(recipient_email, subject, html_body)

    if success:
        logger.info(f"[generate_monthly_report] Report emailed to {recipient_email}")
        return {
            "status": "success",
            "month": month_label,
            "total_exams": total_exams,
            "total_participants": total_participants,
            "total_examiners": total_examiners
        }
    else:
        logger.error("[generate_monthly_report] Failed to send report email.")
        return {"status": "failed", "month": month_label}
