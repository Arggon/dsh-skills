def total(items):
    return sum(i["price"] * i["qty"] for i in items)

def label(items):
    return "bulk" if total(items) > 100 else "std"
