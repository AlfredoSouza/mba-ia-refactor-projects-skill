from services import users
from serializers import task_dict, user_task


def list_all(actor):
    return users.list_users(actor)


def get(actor, user_id):
    return {**users.find(user_id, actor).to_dict(), "tasks": [task_dict(t) for t in users.tasks_for(user_id, actor)]}


def create(actor, data):
    return users.save(data, actor).to_dict(), 201


def update(actor, user_id, data):
    return users.save(data, actor, user_id).to_dict()


def delete(actor, user_id):
    users.delete(actor, user_id)
    return {"message": "Usuário deletado com sucesso"}


def tasks(actor, user_id):
    return [user_task(t) for t in users.tasks_for(user_id, actor)]
