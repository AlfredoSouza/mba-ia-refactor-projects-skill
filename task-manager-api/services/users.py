from sqlalchemy import func, delete as sql_delete
from database import db, unit_of_work
from errors import ApiError
from models.user import User
from models.task import Task
from services.auth import require_owner, require_role
from validators import user_input, positive_id


def find(user_id, actor):
    positive_id(user_id, "User ID")
    require_owner(actor, user_id)
    user = db.session.get(User, user_id)
    if user is None:
        raise ApiError("Usuário não encontrado", 404)
    return user


def list_users(actor):
    statement = db.select(User, func.count(Task.id)).outerjoin(Task, Task.user_id == User.id).group_by(User.id).order_by(User.id)
    if actor.role != "admin":
        statement = statement.where(User.id == actor.id)
    return [{**user.to_dict(), "task_count": count} for user, count in db.session.execute(statement)]


def tasks_for(user_id, actor):
    find(user_id, actor)
    return list(db.session.scalars(db.select(Task).where(Task.user_id == user_id).order_by(Task.id)))


def save(data, actor=None, user_id=None):
    values = user_input(data, partial=user_id is not None)
    if actor is None or actor.role != "admin":
        if values.get("role", "user") != "user" or (user_id is not None and ("role" in values or "active" in values)):
            raise ApiError("Alteração de privilégios não permitida", 403)
        if "active" in values:
            raise ApiError("Alteração de privilégios não permitida", 403)
    user = find(user_id, actor) if user_id is not None else User(role="user")
    if "email" in values:
        existing = db.session.scalar(db.select(User).where(User.email == values["email"]))
        if existing and existing.id != user_id:
            raise ApiError("Email já cadastrado", 409)
    with unit_of_work():
        for key, value in values.items():
            if key == "password":
                user.set_password(value)
            else:
                setattr(user, key, value)
        db.session.add(user)
    return user


def delete(actor, user_id):
    require_role(actor, "admin")
    user = find(user_id, actor)
    with unit_of_work():
        db.session.execute(sql_delete(Task).where(Task.user_id == user_id))
        db.session.delete(user)
