from domain import is_overdue


def user_dict(user):
    return {"id": user.id, "name": user.name, "email": user.email, "role": user.role,
            "active": user.active, "created_at": str(user.created_at)}


def task_dict(task):
    return {"id": task.id, "title": task.title, "description": task.description, "status": task.status,
            "priority": task.priority, "user_id": task.user_id, "category_id": task.category_id,
            "created_at": str(task.created_at), "updated_at": str(task.updated_at),
            "due_date": str(task.due_date) if task.due_date else None, "tags": task.tags.split(",") if task.tags else []}


def task_detail(task):
    return {**task_dict(task), "overdue": is_overdue(task)}


def task_list_item(task):
    return {**task_detail(task), "user_name": task.user.name if task.user else None,
            "category_name": task.category.name if task.category else None}


def user_task(task):
    return {key: value for key, value in task_detail(task).items()
            if key in ("id", "title", "description", "status", "priority", "created_at", "due_date", "overdue")}


def category_dict(category):
    return {"id": category.id, "name": category.name, "description": category.description,
            "color": category.color, "created_at": str(category.created_at)}
