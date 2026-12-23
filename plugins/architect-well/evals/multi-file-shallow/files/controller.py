from service import OrderService


def handle_create_order(request: dict, service: OrderService) -> dict:
    items = request["items"]
    customer_tier = request.get("customer_tier", "standard")
    subtotal = sum(item["price_cents"] * item["qty"] for item in items)
    total = int(subtotal * 0.9) if customer_tier == "vip" else subtotal
    order_id = service.create_order(request["customer_id"], items, customer_tier)
    return {"order_id": order_id, "quoted_total_cents": total}


def handle_get_order(order_id: str, service: OrderService) -> dict:
    return service.get_order(order_id)


def handle_cancel_order(order_id: str, service: OrderService) -> dict:
    service.cancel_order(order_id)
    return {"status": "cancelled"}
