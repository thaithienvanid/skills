from discounts import apply_pct


def compute_invoice(subtotal, discount_rate):
    """Compute invoice total. discount_rate is a fraction like 0.15 for 15%."""
    return apply_pct(subtotal, discount_rate)
