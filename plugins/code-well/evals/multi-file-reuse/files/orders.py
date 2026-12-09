ORDERS = []


def record_order(order_id, cents, currency="USD"):
    order = {"id": order_id, "cents": cents, "currency": currency}
    ORDERS.append(order)
    return order
