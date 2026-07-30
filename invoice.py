def parse_items(items_text: str) -> list:
    """
    Parses freeform item text into structured list.
    Input example:
      "2 bread 120, 1 milk 220, 3 eggs 30"
    or multi-line:
      "2 bread 120
       1 milk 220
       3 eggs 30"

    Returns list of tuples: [(name, qty, unit_price), ...]
    """
    import re

    items = []
    pattern = r'(\d+)\s+([^\d,\n]+?)\s+(\d+\.?\d*)'
    for match in re.finditer(pattern, items_text, re.IGNORECASE):
        qty = int(match.group(1))
        name = " ".join(word.capitalize() for word in match.group(2).strip().split())
        unit_price = float(match.group(3))
        items.append((name, qty, unit_price))
    return items


def generate_invoice(customer_name: str, items_text: str) -> str:
    """
    Generates a plain-text invoice.
    customer_name : e.g. "Ali"
    items_text    : freeform text with qty, item, price
    """
    items = parse_items(items_text)
    if not items:
        return "Error: Koi item nahi mila. Format check karein (e.g. '2 bread 120, 1 milk 220')"

    name = customer_name.strip() or "Walk-in Customer"
    lines = []
    lines.append("DUKAAN DOST INVOICE")
    lines.append(f"Customer: {name}")
    lines.append("-" * 32)
    total = 0
    for item_name, qty, unit_price in items:
        subtotal = qty * unit_price
        total += subtotal
        lines.append(f"{item_name} x{qty} @ Rs.{unit_price:.0f} = Rs.{subtotal:.0f}")
    lines.append("-" * 32)
    lines.append(f"Total = Rs.{total:.0f}")
    lines.append("Shukriya for shopping!")
    return "\n".join(lines)