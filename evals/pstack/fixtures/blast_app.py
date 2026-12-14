def price_cents(items):
    return sum(i["cents"] for i in items)

def total_cents(items, discount_pct=0):
    subtotal = price_cents(items)
    return subtotal - subtotal * discount_pct // 100

def label(items, discount_pct=0):
    return "cheap" if total_cents(items, discount_pct) < 500 else "std"
