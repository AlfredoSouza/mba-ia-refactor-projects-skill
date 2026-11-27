from services import reports, categories


def summary(actor):
    return reports.summary(actor)


def for_user(actor, user_id):
    return reports.for_user(actor, user_id)


def list_categories():
    return categories.list_categories()


def create_category(actor, data):
    return categories.save(actor, data).to_dict(), 201


def update_category(actor, category_id, data):
    return categories.save(actor, data, category_id).to_dict()


def delete_category(actor, category_id):
    categories.delete(actor, category_id)
    return {"message": "Categoria deletada"}
