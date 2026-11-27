from datetime import datetime, timezone

VALID_STATUSES = ("pending", "in_progress", "done", "cancelled")
VALID_ROLES = ("user", "admin", "manager")
MIN_TITLE_LENGTH = 3
MAX_TITLE_LENGTH = 200
MIN_PASSWORD_LENGTH = 4
DEFAULT_PRIORITY = 3
DEFAULT_COLOR = "#000000"


def utc_now():
    # Existing SQLite columns and public strings are naive UTC; preserve that boundary.
    return datetime.now(timezone.utc).replace(tzinfo=None)


def is_overdue(task, now=None):
    return task.due_date is not None and task.due_date < (now or utc_now()) and task.status not in ("done", "cancelled")


def percentage(part, total):
    return round(part / total * 100, 2) if total else 0
