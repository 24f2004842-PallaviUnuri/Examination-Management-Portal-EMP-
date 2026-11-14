
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta

from flask import current_app, render_template

from models import db, Booking, ExaminationSlot, User
from utils.data_time import IST

logger = logging.getLogger(__name__)

def send_email(to_email, subject, html_body):
    """
    Sends an HTML email using SMTP (Gmail by default).

    Args:
        to_email  (str): Recipient email address.
        subject   (str): Email subject line.
        html_body (str): HTML content of the email.

    Returns:
        bool: True if sent successfully, False otherwise.
    """
    try:
        mail_server   = current_app.config["MAIL_SERVER"]
        mail_port     = current_app.config["MAIL_PORT"]
        mail_username = current_app.config["MAIL_USERNAME"]
        mail_password = current_app.config["MAIL_PASSWORD"]
        mail_sender   = current_app.config["MAIL_DEFAULT_SENDER"]

        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"]    = mail_sender
        msg["To"]      = to_email

        part = MIMEText(html_body, "html")
        msg.attach(part)

        with smtplib.SMTP(mail_server, mail_port, timeout=20) as server:
            server.ehlo()
            server.starttls()          # Upgrade to TLS
            server.login(mail_username, mail_password)
            server.sendmail(mail_sender, to_email, msg.as_string())

        logger.info(f"Email sent to {to_email}: {subject}")
        return True

    except smtplib.SMTPAuthenticationError:
        logger.error(
            "SMTP Authentication failed. "
            "Check MAIL_USERNAME and MAIL_PASSWORD in config."
        )
        return False

    except smtplib.SMTPException as e:
        logger.error(f"SMTP error while sending to {to_email}: {e}")
        return False

    except Exception as e:
        logger.error(f"Unexpected error sending email to {to_email}: {e}")
        return False

def send_daily_reminders(self):
    """
    Celery task: Find all students with an exam slot booked
    for tomorrow and send them a reminder email.

    Schedule: Runs daily at 8:00 AM (configured in CELERYBEAT_SCHEDULE).

    Returns:
        dict: Summary of how many reminders were sent and how many failed.
    """
    logger.info("Daily reminder task started")

    tomorrow = datetime.now(IST).date() + timedelta(days=1)
    tomorrow = datetime.now(IST).date() + timedelta(days=1)

    logger.info(f"[send_daily_reminders] Running for date: {tomorrow}")

    upcoming_bookings = (
        Booking.query
        .join(ExaminationSlot)
        .filter(
            ExaminationSlot.date == tomorrow,
            Booking.status == "booked"
        )
        .all()
    )

    if not upcoming_bookings:
        logger.info("[send_daily_reminders] No upcoming exams tomorrow.")
        return {"sent": 0, "failed": 0, "message": "No upcoming exams tomorrow"}

    sent_count   = 0
    failed_count = 0

    for booking in upcoming_bookings:

        student     = booking.student          # User object (student)
        slot        = booking.slot             # ExaminationSlot
        examination = slot.examination         # Examination
        examiner    = slot.examiner            # ExaminerProfile

        html_body = render_template(
            "reminder_email.html",
            student_name  = student.username,
            exam_name     = examination.name,
            exam_type     = examination.exam_type,
            course_name   = examination.course.name,
            exam_date     = slot.date.strftime("%d %B %Y"),
            start_time    = slot.start_time.strftime("%I:%M %p"),
            end_time      = slot.end_time.strftime("%I:%M %p"),
            examiner_name = examiner.name,
            meeting_link  = slot.meeting_link or "Will be shared by examiner"
        )

        subject = f"[EMP] Reminder: {examination.name} is tomorrow!"

        success = send_email( current_app.config["MAIL_USERNAME"], subject, html_body)

        if success:
            sent_count += 1
        else:
            failed_count += 1

    logger.info(
        f"[send_daily_reminders] Done. Sent: {sent_count}, Failed: {failed_count}"
    )

    return {
        "sent": sent_count,
        "failed": failed_count,
        "date": str(tomorrow)
    }
