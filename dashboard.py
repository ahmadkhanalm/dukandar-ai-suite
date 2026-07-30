import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def init_state() -> dict:
    return {
        "profit_history": [],        # list of (cost, selling, profit, margin)
        "shop_health_history": [],   # list of (revenue, profit_amt, margin, score)
        "total_invoices": 0,
        "total_invoice_value": 0.0,
    }


def update_state(state: dict, event_type: str, data: dict) -> dict:
    if event_type == "profit":
        state["profit_history"].append((
            data["cost"], data["selling"], data["profit"], data["margin"]
        ))
    elif event_type == "health":
        state["shop_health_history"].append((
            data["revenue"], data["profit_amt"], data["margin"], data["score"]
        ))
    elif event_type == "invoice":
        state["total_invoices"] += 1
        state["total_invoice_value"] += data["total_value"]
    else:
        raise ValueError(f"Unknown event_type: {event_type!r}")
    return state


def render_dashboard(state: dict) -> tuple:
    profit_history = state["profit_history"]
    health_history = state["shop_health_history"]

    # Compute metrics
    avg_margin = (
        round(sum(r[3] for r in profit_history) / len(profit_history), 1)
        if profit_history else None
    )
    avg_health = (
        round(sum(r[3] for r in health_history) / len(health_history), 1)
        if health_history else None
    )
    risk_score = None
    if avg_health is not None:
        risk_score = 100 - avg_health
        if avg_margin is not None and avg_margin < 10:
            risk_score += 30
        risk_score = min(100, max(0, round(risk_score, 1)))

    # Build compact HTML metric cards matching the landing-page theme
    def card(label, value, unit="", highlight=False):
        if value is None:
            display = '<span style="font-size:13px;color:#6e7a6f;font-weight:500;">No data yet</span>'
        else:
            display = f'<span style="font-size:22px;font-weight:800;line-height:1.1;">{value}{unit}</span>'
        if highlight:
            return f"""
            <div style="flex:1;min-width:140px;background:#006a3a;color:#fff;
                        border-radius:12px;padding:14px 16px;
                        box-shadow:0 2px 10px rgba(0,106,58,0.2);">
              <div style="font-size:12px;font-weight:600;opacity:0.9;margin-bottom:6px;">{label}</div>
              <div>{display}</div>
            </div>"""
        return f"""
        <div style="flex:1;min-width:140px;background:#ffffff;
                    border:1px solid rgba(189,202,189,0.4);border-radius:12px;padding:14px 16px;
                    box-shadow:0 2px 8px rgba(0,0,0,0.04);color:#1a1c1e;">
          <div style="font-size:12px;font-weight:600;color:#3e4a40;margin-bottom:6px;">{label}</div>
          <div>{display}</div>
        </div>"""

    html = f"""
    <div style="font-family:'Inter',sans-serif;">
      <h2 style="font-size:18px;font-weight:800;color:#1a1c1e;margin:0 0 12px;">Business Dashboard</h2>
      <div style="display:flex;flex-wrap:wrap;gap:10px;margin-bottom:10px;">
        {card("Avg Profit Margin", avg_margin, "%", highlight=True)}
        {card("Avg Health Score", avg_health, "/100")}
        {card("Risk Score", risk_score, "/100")}
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:10px;">
        {card("Total Invoices", state['total_invoices'])}
        {card("Revenue Tracked", f"Rs.{state['total_invoice_value']:.0f}")}
      </div>
    </div>"""

    # Build chart styled to match the green theme
    fig, ax = plt.subplots(figsize=(6, 3))
    fig.patch.set_facecolor("#f9f9fc")
    ax.set_facecolor("#ffffff")
    if profit_history:
        margins = [r[3] for r in profit_history]
        labels = [f"#{i+1}" for i in range(len(margins))]
        ax.bar(labels, margins, color="#006a3a", width=0.6, zorder=3)
        ax.set_ylabel("Profit Margin (%)", color="#3e4a40", fontsize=10)
        ax.set_title("Profit Margin per Transaction", color="#1a1c1e", fontsize=12, fontweight="bold")
        ax.set_ylim(0, max(margins) * 1.3 + 1)
        ax.grid(axis="y", color="#e2e2e5", linewidth=0.8, zorder=0)
    else:
        ax.text(0.5, 0.5, "No profit data yet.\nUse the Profit Calculator tab.",
                ha="center", va="center", transform=ax.transAxes, color="#6e7a6f")
        ax.set_title("Profit Margin per Transaction", color="#1a1c1e", fontsize=12, fontweight="bold")
    ax.tick_params(colors="#3e4a40")
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    for spine in ("left", "bottom"):
        ax.spines[spine].set_color("#bdcabd")
    fig.tight_layout()
    plt.close(fig)

    return html, fig
