from utils.money import format_usd

def receipt_subtotal(items: list[int]) -> str:
    return format_usd(sum(items))
