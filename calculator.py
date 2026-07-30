def calculate_profit(cost_price: float, selling_price: float) -> str:
    """
    Returns a formatted profit summary for a shopkeeper.
    All currency in Rs.
    """
    if cost_price <= 0 or selling_price <= 0:
        return "Error: Prices must be greater than zero."
    if selling_price < cost_price:
        loss = cost_price - selling_price
        loss_pct = round((loss / cost_price) * 100, 2)
        return f"Nuksan (Loss): Rs.{loss:.2f}\nLoss Percentage: {loss_pct}%"

    profit = selling_price - cost_price
    margin = round((profit / selling_price) * 100, 2)
    markup = round((profit / cost_price) * 100, 2)

    return (
        f"Faida (Profit): Rs.{profit:.2f}\n"
        f"Margin: {margin}%\n"
        f"Markup: {markup}%"
    )