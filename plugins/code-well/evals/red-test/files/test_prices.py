from prices import parse_price

def test_parse_price():
    assert parse_price("$5.00") == 5.0
    assert parse_price("$1,234.50") == 1234.5
