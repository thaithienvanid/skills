SYMBOLS = {"USD": "$", "EUR": "€", "GBP": "£"}


def format_currency(cents, currency="USD"):
    symbol = SYMBOLS.get(currency, f"{currency} ")
    return f"{symbol}{cents / 100:,.2f}"
