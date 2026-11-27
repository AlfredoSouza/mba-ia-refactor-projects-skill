from collections import Counter, defaultdict
from datetime import timedelta
from database import db
from domain import utc_now, is_overdue, percentage, VALID_STATUSES
from errors import ApiError
from models.task import Task
from models.user import User
from models.category import Category
from services.auth import require_role, require_owner
from validators import positive_id


def summary(actor):
    require_role(actor, "admin", "manager")
    now = utc_now()
    tasks = list(db.session.scalars(db.select(Task).order_by(Task.id)))
    users = list(db.session.scalars(db.select(User).order_by(User.id)))
    category_count = db.session.scalar(db.select(db.func.count()).select_from(Category))
    status_counts = Counter(t.status for t in tasks)
    priority_counts = Counter(t.priority for t in tasks)
    per_user = defaultdict(list)
    for task in tasks:
        per_user[task.user_id].append(task)
    stats = []
    for user in users:
        user_tasks = per_user[user.id]
        completed = sum(t.status == "done" for t in user_tasks)
        stats.append({"user_id": user.id, "user_name": user.name, "total_tasks": len(user_tasks),
                      "completed_tasks": completed, "completion_rate": percentage(completed, len(user_tasks))})
    late = [t for t in tasks if is_overdue(t, now)]
    seven_days_ago = now - timedelta(days=7)
    return {
        "generated_at": str(now),
        "overview": {"total_tasks": len(tasks), "total_users": len(users), "total_categories": category_count},
        "tasks_by_status": {status: status_counts[status] for status in VALID_STATUSES},
        "tasks_by_priority": {name: priority_counts[number] for number, name in enumerate(("critical", "high", "medium", "low", "minimal"), 1)},
        "overdue": {"count": len(late), "tasks": [{"id": t.id, "title": t.title, "due_date": str(t.due_date), "days_overdue": (now-t.due_date).days} for t in late]},
        "recent_activity": {"tasks_created_last_7_days": sum(t.created_at >= seven_days_ago for t in tasks),
                            "tasks_completed_last_7_days": sum(t.status == "done" and t.updated_at >= seven_days_ago for t in tasks)},
        "user_productivity": stats,
    }


def for_user(actor, user_id):
    positive_id(user_id, "User ID")
    if actor.role not in ("admin", "manager"):
        require_owner(actor, user_id)
    user = db.session.get(User, user_id)
    if user is None:
        raise ApiError("Usuário não encontrado", 404)
    tasks = list(db.session.scalars(db.select(Task).where(Task.user_id == user_id)))
    counts = {status: sum(t.status == status for t in tasks) for status in VALID_STATUSES}
    return {"user": {"id": user.id, "name": user.name, "email": user.email},
            "statistics": {"total_tasks": len(tasks), **counts, "overdue": sum(is_overdue(t) for t in tasks),
                           "high_priority": sum(t.priority <= 2 for t in tasks),
                           "completion_rate": percentage(counts["done"], len(tasks))}}
