
from celery.schedules import crontab

def register_tasks(celery):
    """
    Wraps task functions as Celery tasks and attaches the
    Beat schedule to the Celery instance.

    Args:
        celery: The Celery instance from make_celery().
    """

    from tasks.reminders import send_daily_reminders
    from tasks.reports   import generate_monthly_report
    from tasks.exports   import export_student_results, export_exam_bookings

    celery.task(
        name="tasks.reminders.send_daily_reminders",
        bind=True
    )(send_daily_reminders)

    celery.task(
        name="tasks.reports.generate_monthly_report"
    )(generate_monthly_report)

    celery.task(name="tasks.exports.export_student_results")(export_student_results)

    celery.task(
        name="tasks.exports.export_exam_bookings"
    )(export_exam_bookings)

    celery.conf.beat_schedule = {

        "daily-exam-reminder": {
            "task": "tasks.reminders.send_daily_reminders",
            "schedule": crontab(hour=8, minute=00),
        },

        "monthly-examination-report": {
            "task": "tasks.reports.generate_monthly_report",
            "schedule": crontab(hour=6, minute=0, day_of_month=1),
        },

    }

    celery.conf.timezone = "Asia/Kolkata"
    celery.conf.enable_utc = True

    return celery
