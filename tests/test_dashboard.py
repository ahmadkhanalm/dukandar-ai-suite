import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import matplotlib
matplotlib.use('Agg')  # non-interactive backend for tests

import dashboard


def test_init_state_returns_correct_keys():
    state = dashboard.init_state()
    assert "profit_history" in state
    assert "shop_health_history" in state
    assert "total_invoices" in state
    assert "total_invoice_value" in state
    assert state["profit_history"] == []
    assert state["total_invoices"] == 0


def test_update_state_profit():
    state = dashboard.init_state()
    state = dashboard.update_state(state, "profit", {"cost": 100, "selling": 150, "profit": 50, "margin": 33.33})
    assert len(state["profit_history"]) == 1
    assert state["profit_history"][0] == (100, 150, 50, 33.33)


def test_update_state_health():
    state = dashboard.init_state()
    state = dashboard.update_state(state, "health", {"revenue": 150000, "profit_amt": 18000, "margin": 12.0, "score": 75})
    assert len(state["shop_health_history"]) == 1
    assert state["shop_health_history"][0] == (150000, 18000, 12.0, 75)


def test_update_state_invoice():
    state = dashboard.init_state()
    state = dashboard.update_state(state, "invoice", {"total_value": 460.0})
    assert state["total_invoices"] == 1
    assert state["total_invoice_value"] == 460.0


def test_update_state_invoice_accumulates():
    state = dashboard.init_state()
    state = dashboard.update_state(state, "invoice", {"total_value": 200.0})
    state = dashboard.update_state(state, "invoice", {"total_value": 300.0})
    assert state["total_invoices"] == 2
    assert state["total_invoice_value"] == 500.0


def test_render_dashboard_empty_state_returns_tuple():
    state = dashboard.init_state()
    markdown, fig = dashboard.render_dashboard(state)
    assert isinstance(markdown, str)
    assert "No data" in markdown or len(markdown) > 0


def test_render_dashboard_with_data():
    state = dashboard.init_state()
    state = dashboard.update_state(state, "profit", {"cost": 100, "selling": 150, "profit": 50, "margin": 33.33})
    state = dashboard.update_state(state, "health", {"revenue": 150000, "profit_amt": 18000, "margin": 12.0, "score": 75})
    state = dashboard.update_state(state, "invoice", {"total_value": 460.0})

    markdown, fig = dashboard.render_dashboard(state)
    assert "33.33" in markdown or "33" in markdown
    assert fig is not None


def test_risk_score_high_margin():
    state = dashboard.init_state()
    state = dashboard.update_state(state, "health", {"revenue": 100000, "profit_amt": 20000, "margin": 20.0, "score": 80})
    state = dashboard.update_state(state, "profit", {"cost": 80, "selling": 100, "profit": 20, "margin": 20.0})
    markdown, _ = dashboard.render_dashboard(state)
    assert isinstance(markdown, str)
