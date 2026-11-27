"""Optional adapter; HTTP routes do not send notifications."""
from collections import deque
from domain import utc_now


class NotificationService:
    def __init__(self, transport, max_history=1000):
        self.transport = transport
        self.notifications = deque(maxlen=max_history)

    def send_email(self, to, subject, body):
        return self.transport.send(to, subject, body)

    def notify_task_assigned(self, user, task):
        sent = self.send_email(user.email, f"Nova task atribuída: {task.title}", f"Olá {user.name}, a task '{task.title}' foi atribuída a você.")
        if sent:
            self.notifications.append({"type": "task_assigned", "user_id": user.id, "task_id": task.id, "timestamp": utc_now()})
        return sent

    def notify_task_overdue(self, user, task):
        return self.send_email(user.email, f"Task atrasada: {task.title}", f"Data limite: {task.due_date}")

    def get_notifications(self, user_id):
        return [event for event in self.notifications if event["user_id"] == user_id]
