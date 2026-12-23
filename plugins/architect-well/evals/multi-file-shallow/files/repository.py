class OrderRepository:
    def __init__(self, db):
        self.db = db

    def insert_order(self, customer_id: str, items: list[dict], customer_tier: str) -> str:
        subtotal = sum(item["price_cents"] * item["qty"] for item in items)
        total = int(subtotal * 0.9) if customer_tier == "vip" else subtotal
        return self.db.execute(
            "INSERT INTO orders (customer_id, total_cents, status) VALUES (?, ?, 'open') RETURNING id",
            (customer_id, total),
        )

    def find_order(self, order_id: str) -> dict:
        return self.db.query_one("SELECT * FROM orders WHERE id = ?", (order_id,))

    def mark_cancelled(self, order_id: str) -> None:
        self.db.execute("UPDATE orders SET status = 'cancelled' WHERE id = ?", (order_id,))
