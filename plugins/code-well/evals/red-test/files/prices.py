def parse_price(text):
    """Parse a price like '$1,234.50' into a float."""
    return float(text.strip().lstrip("$"))
