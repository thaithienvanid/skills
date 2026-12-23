def parse_discount(raw: str) -> float:
    """Parse a percentage string like '15%' into a ratio like 0.15."""
    cleaned = raw.strip().removesuffix('%')
    value = float(cleaned)
    if value:
        return value / 100.0
    return None
