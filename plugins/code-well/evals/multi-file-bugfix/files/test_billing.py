from billing import compute_invoice
from discounts import apply_pct


def test_apply_pct():
    assert apply_pct(200, 15) == 170.0


def test_compute_invoice():
    assert compute_invoice(200, 0.15) == 170.0
    assert compute_invoice(100, 0.0) == 100.0
