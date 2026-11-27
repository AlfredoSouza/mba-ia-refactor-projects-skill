from sqlalchemy.orm import joinedload
from database import db, unit_of_work
from domain import VALID_STATUSES, utc_now, is_overdue, percentage
from errors import ApiError
from models.task import Task
from models.user import User
from models.category import Category
from services.auth import require_owner
from validators import task_input, query_integer, positive_id


def find(task_id, actor):
    positive_id(task_id, "Task ID")
    task = db.session.get(Task, task_id)
    if task is None:
        raise ApiError("Task não encontrada", 404)
    require_owner(actor, task.user_id)
    return task


def list_tasks(actor, filters=None, relations=False):
    statement = db.select(Task).order_by(Task.id)
    if actor.role != "admin":
        statement = statement.where(Task.user_id == actor.id)
    if relations:
        statement = statement.options(joinedload(Task.user), joinedload(Task.category))
    filters = filters or {}
    if filters.get("q"):
        term = "%" + filters["q"] + "%"
        statement = statement.where(db.or_(Task.title.like(term), Task.description.like(term)))
    if filters.get("status"):
        if filters["status"] not in VALID_STATUSES:
            raise ApiError("Status inválido")
        statement = statement.where(Task.status == filters["status"])
    if filters.get("priority"):
        priority = query_integer(filters["priority"], "Prioridade")
        if priority > 5:
            raise ApiError("Prioridade inválida")
        statement = statement.where(Task.priority == priority)
    if filters.get("user_id"):
        statement = statement.where(Task.user_id == query_integer(filters["user_id"], "User ID"))
    return list(db.session.scalars(statement))


def save(actor, data, task_id=None):
    task = find(task_id, actor) if task_id is not None else Task()
    values = task_input(data, partial=task_id is not None)
    if task_id is None and actor.role != "admin" and values.get("user_id") is None:
        values["user_id"] = actor.id
    if "user_id" in values:
        require_owner(actor, values["user_id"])
    for field, model, message in (("user_id", User, "Usuário não encontrado"), ("category_id", Category, "Categoria não encontrada")):
        if values.get(field) is not None and db.session.get(model, values[field]) is None:
            raise ApiError(message, 404)
    with unit_of_work():
        for key, value in values.items():
            setattr(task, key, value)
        if task_id is not None:
            task.updated_at = utc_now()
        db.session.add(task)
    return task


def delete(actor, task_id):
    task = find(task_id, actor)
    with unit_of_work():
        db.session.delete(task)


def stats(actor):
    tasks = list_tasks(actor)
    counts = {status: sum(t.status == status for t in tasks) for status in VALID_STATUSES}
    return {"total": len(tasks), **counts, "overdue": sum(is_overdue(t) for t in tasks),
            "completion_rate": percentage(counts["done"], len(tasks))}
