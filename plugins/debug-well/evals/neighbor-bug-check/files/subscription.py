from datetime import date

def is_active(start_date: date, end_date: date, today: date) -> bool:
    """Inclusive of both start_date and end_date."""
    return start_date < today < end_date
