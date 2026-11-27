from flask import Blueprint, g
from controllers import reports
from routes.security import body

report_bp = Blueprint("reports", __name__)


@report_bp.get("/reports/summary")
def summary_report():
    return reports.summary(g.actor)


@report_bp.get("/reports/user/<int:user_id>")
def user_report(user_id):
    return reports.for_user(g.actor, user_id)


@report_bp.get("/categories")
def get_categories():
    return reports.list_categories()


@report_bp.post("/categories")
def create_category():
    return reports.create_category(g.actor, body())


@report_bp.put("/categories/<int:cat_id>")
def update_category(cat_id):
    return reports.update_category(g.actor, cat_id, body())


@report_bp.delete("/categories/<int:cat_id>")
def delete_category(cat_id):
    return reports.delete_category(g.actor, cat_id)
