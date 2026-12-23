def apply_pct(amount, pct):
    """Apply a whole-number percentage discount (e.g., pct=15 for 15% off)."""
    return round(amount * (1 - pct / 100), 2)
