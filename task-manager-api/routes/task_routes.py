from flask import Blueprint, g, request
from controllers import tasks
from routes.security import body

task_bp = Blueprint("tasks", __name__)


@task_bp.get("/tasks")
def get_tasks():
    return tasks.list_all(g.actor)


@task_bp.get("/tasks/<int:task_id>")
def get_task(task_id):
    return tasks.get(g.actor, task_id)


@task_bp.post("/tasks")
def create_task():
    return tasks.create(g.actor, body())


@task_bp.put("/tasks/<int:task_id>")
def update_task(task_id):
    return tasks.update(g.actor, task_id, body())


@task_bp.delete("/tasks/<int:task_id>")
def delete_task(task_id):
    return tasks.delete(g.actor, task_id)


@task_bp.get("/tasks/search")
def search_tasks():
    return tasks.search(g.actor, request.args)


@task_bp.get("/tasks/stats")
def task_stats():
    return tasks.stats(g.actor)
