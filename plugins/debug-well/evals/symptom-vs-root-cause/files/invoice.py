from discounts import parse_discount

def total_cents(subtotal_cents: int, promo: str | None = None) -> int:
    if promo is None:
        return subtotal_cents
    ratio = parse_discount(promo)
    return round(subtotal_cents * (1.0 - ratio))
