from services import tasks
from serializers import task_dict, task_detail, task_list_item


def list_all(actor):
    return [task_list_item(task) for task in tasks.list_tasks(actor, relations=True)]


def get(actor, task_id):
    return task_detail(tasks.find(task_id, actor))


def create(actor, data):
    return task_dict(tasks.save(actor, data)), 201


def update(actor, task_id, data):
    return task_dict(tasks.save(actor, data, task_id))


def delete(actor, task_id):
    tasks.delete(actor, task_id)
    return {"message": "Task deletada com sucesso"}


def search(actor, filters):
    return [task_dict(task) for task in tasks.list_tasks(actor, filters)]


def stats(actor):
    return tasks.stats(actor)
