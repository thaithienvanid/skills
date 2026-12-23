def apply_discount(price, pct):
    return price * (1 - pct / 100)

def checkout_total(items, discount_pct):
    total = 0
    for it in items:
        total += apply_discount(it["price"], discount_pct) * it["qty"]
    return apply_discount(total, discount_pct)

def old_tax(x):  # unused legacy helper
    return x*1.07

def fmt( amount ):
    return "$"+str(round(amount,2))
