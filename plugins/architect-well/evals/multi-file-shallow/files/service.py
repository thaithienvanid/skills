from repository import OrderRepository


class OrderService:
    def __init__(self, repo: OrderRepository):
        self.repo = repo

    def create_order(self, customer_id: str, items: list[dict], customer_tier: str) -> str:
        return self.repo.insert_order(customer_id, items, customer_tier)

    def get_order(self, order_id: str) -> dict:
        return self.repo.find_order(order_id)

    def cancel_order(self, order_id: str) -> None:
        self.repo.mark_cancelled(order_id)
