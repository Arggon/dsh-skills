def total(items):
    s = 0
    for it in items:
        s += it["price"] * it["qty"]
    return s

def label(items):
    if total(items) >= 100:
        return "bulk"
    return "std"
