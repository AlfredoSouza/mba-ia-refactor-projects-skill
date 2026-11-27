from flask import Blueprint, g, current_app
from controllers import users
from routes.security import body

user_bp = Blueprint("users", __name__)


@user_bp.get("/users")
def get_users():
    return users.list_all(g.actor)


@user_bp.get("/users/<int:user_id>")
def get_user(user_id):
    return users.get(g.actor, user_id)


@user_bp.post("/users")
def create_user():
    return users.create(g.actor, body())


@user_bp.put("/users/<int:user_id>")
def update_user(user_id):
    return users.update(g.actor, user_id, body())


@user_bp.delete("/users/<int:user_id>")
def delete_user(user_id):
    return users.delete(g.actor, user_id)


@user_bp.get("/users/<int:user_id>/tasks")
def get_user_tasks(user_id):
    return users.tasks(g.actor, user_id)


@user_bp.post("/login")
def login():
    return current_app.extensions["auth_service"].login(body())
