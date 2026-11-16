from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")

def now_ist():
    """Current Indian time as a naive value for SQLite DateTime columns."""
    return datetime.now(IST).replace(tzinfo=None)

def now_utc():
    """Current UTC as naive for existing audit/event timestamp columns."""
    return datetime.now(timezone.utc).replace(tzinfo=None)

def parse_datetime(value):
    """Read an ISO datetime; timezone-less values represent IST wall time."""
    value = datetime.fromisoformat(value.replace("Z", "+00:00")) if isinstance(value, str) else value
    if value.tzinfo is not None:
        value = value.astimezone(IST).replace(tzinfo=None)
    return value

def examination_status(examination, now=None):
    """Return the current milestone using naive IST throughout."""
    now = now or now_ist()

    if now < examination.slot_creation_start:
        return "draft"
    if now < examination.slot_creation_end:
        return "slot_creation"
    if now < examination.slot_booking_start:
        return "closed"
    if now < examination.slot_booking_end:
        return "booking_open"

    slots = examination.slots or []
    if slots and all(
        now >= datetime.combine(slot.date, slot.end_time) for slot in slots
    ):
        return "completed"
    return "closed"

def refresh_examination_status(examination, now=None):
    status = examination_status(examination, now=now)
    changed = examination.status != status
    examination.status = status
    return changed

def migrate_legacy_examination_times(engine):
    """Migrate examination times and allow cancelled slot bookings in history."""
    from sqlalchemy import text

    with engine.begin() as connection:
        version = connection.exec_driver_sql("PRAGMA user_version").scalar_one()
        if version >= 3:
            return False

        if version == 1:
            columns = (
                "slot_creation_start",
                "slot_creation_end",
                "slot_booking_start",
                "slot_booking_end",
            )
            rows = connection.execute(text(
                "SELECT id, slot_creation_start, slot_creation_end, "
                "slot_booking_start, slot_booking_end FROM examination"
            )).mappings()
            for row in rows:
                values = {
                    column: (datetime.fromisoformat(row[column]) + timedelta(hours=5, minutes=30)).isoformat(sep=" ")
                    for column in columns
                }
                connection.execute(text(
                    "UPDATE examination SET slot_creation_start=:slot_creation_start, "
                    "slot_creation_end=:slot_creation_end, slot_booking_start=:slot_booking_start, "
                    "slot_booking_end=:slot_booking_end WHERE id=:id"
                ), {**values, "id": row["id"]})

        if version < 3:
            connection.exec_driver_sql(
                "CREATE TABLE booking_new ("
                "id INTEGER NOT NULL PRIMARY KEY, "
                "student_id INTEGER NOT NULL REFERENCES users(id), "
                "slot_id INTEGER NOT NULL REFERENCES examination_slot(id), "
                "booking_date DATETIME, "
                "status VARCHAR(20))"
            )
            connection.exec_driver_sql(
                "INSERT INTO booking_new (id, student_id, slot_id, booking_date, status) "
                "SELECT id, student_id, slot_id, booking_date, status FROM booking"
            )
            connection.exec_driver_sql("DROP TABLE booking")
            connection.exec_driver_sql("ALTER TABLE booking_new RENAME TO booking")
            connection.exec_driver_sql(
                "CREATE UNIQUE INDEX uq_active_student_slot "
                "ON booking (student_id, slot_id) WHERE status = 'booked'"
            )

        connection.exec_driver_sql("PRAGMA user_version = 3")
        return True
