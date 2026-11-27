from models.orders import summary
from policies import DISCOUNT_BRACKETS


def discount_for(revenue):
    return next((revenue * rate for minimum, rate in DISCOUNT_BRACKETS if revenue > minimum), 0)


def sales():
    row = summary()
    revenue, count = row["revenue"], row["total"]
    discount = discount_for(revenue)
    return {"total_pedidos": count, "faturamento_bruto": round(revenue, 2),
            "desconto_aplicavel": round(discount, 2), "faturamento_liquido": round(revenue - discount, 2),
            "pedidos_pendentes": row["pending"], "pedidos_aprovados": row["approved"],
            "pedidos_cancelados": row["cancelled"], "ticket_medio": round(revenue / count, 2) if count else 0}
