import io
import re
import tempfile
import uuid
import os
from pathlib import Path

from fastapi import FastAPI, Form, File, UploadFile, Request
from fastapi.responses import JSONResponse, HTMLResponse, StreamingResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from ai_functions import (
    analyze_shop_health,
    generate_supplier_message,
    generate_whatsapp_reply,
)
from calculator import calculate_profit
from invoice import generate_invoice, parse_items
from inventory import analyze_inventory, VISION_MODEL
from voice import handle_voice_query
from dashboard import init_state, update_state

import base64

import gradio as gr
from app import demo as gradio_demo, THEME as gradio_theme, CUSTOM_CSS as gradio_css

app = FastAPI(title="Dukaan Dost API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

STATIC_DIR = Path(__file__).parent / "static"
STATIC_DIR.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# In-memory session state (keyed by session_id cookie)
_sessions: dict[str, dict] = {}


def _get_session(request: Request) -> dict:
    sid = request.cookies.get("dd_session")
    if sid and sid in _sessions:
        return _sessions[sid]
    return init_state()


def _set_session(response: JSONResponse, state: dict) -> str:
    sid = str(uuid.uuid4())
    _sessions[sid] = state
    response.set_cookie("dd_session", sid, max_age=86400, samesite="lax")
    return sid


@app.get("/", response_class=HTMLResponse)
async def root():
    html_path = STATIC_DIR / "landing.html"
    return HTMLResponse(html_path.read_text(encoding="utf-8"))


@app.get("/app")
async def app_redirect():
    # Force Gradio into light mode so it matches the landing-page theme
    return RedirectResponse(url="/app/?__theme=light")


@app.get("/app-html", response_class=HTMLResponse)
async def app_html_page():
    html_path = STATIC_DIR / "index.html"
    return HTMLResponse(html_path.read_text(encoding="utf-8"))


@app.post("/api/whatsapp")
async def api_whatsapp(
    message: str = Form(...),
    tone: str = Form("Friendly"),
    language: str = Form("Roman Urdu"),
):
    result = generate_whatsapp_reply(message, tone, language)
    return {"result": result}


@app.post("/api/supplier")
async def api_supplier(
    request_text: str = Form(...),
    language: str = Form("Roman Urdu"),
):
    result = generate_supplier_message(request_text, language)
    return {"result": result}


@app.post("/api/profit")
async def api_profit(
    request: Request,
    cost_price: float = Form(...),
    selling_price: float = Form(...),
):
    result = calculate_profit(cost_price, selling_price)
    state = _get_session(request)
    if cost_price > 0 and selling_price > 0 and selling_price >= cost_price:
        profit = selling_price - cost_price
        margin = round((profit / selling_price) * 100, 2)
        state = update_state(state, "profit", {
            "cost": cost_price, "selling": selling_price,
            "profit": profit, "margin": margin,
        })
    resp = JSONResponse({"result": result})
    _set_session(resp, state)
    return resp


@app.post("/api/health")
async def api_health(
    request: Request,
    monthly_revenue: float = Form(...),
    monthly_profit: float = Form(...),
    business_problem: str = Form(""),
):
    result = analyze_shop_health(monthly_revenue, monthly_profit, business_problem)
    state = _get_session(request)
    try:
        rev, prof = float(monthly_revenue), float(monthly_profit)
        if rev > 0:
            margin = round((prof / rev) * 100, 2)
            score_match = re.search(r'(\d+)/100', result)
            score = int(score_match.group(1)) if score_match else 50
            state = update_state(state, "health", {
                "revenue": rev, "profit_amt": prof,
                "margin": margin, "score": score,
            })
    except Exception:
        pass
    resp = JSONResponse({"result": result})
    _set_session(resp, state)
    return resp


@app.post("/api/invoice")
async def api_invoice(
    request: Request,
    customer_name: str = Form(""),
    items_text: str = Form(...),
):
    result = generate_invoice(customer_name, items_text)
    state = _get_session(request)
    items = parse_items(items_text)
    if items:
        total = sum(qty * price for _, qty, price in items)
        state = update_state(state, "invoice", {"total_value": total})
    resp = JSONResponse({"result": result})
    _set_session(resp, state)
    return resp


@app.post("/api/product-desc")
async def api_product_desc(
    image: UploadFile = File(...),
    language: str = Form("Roman Urdu"),
):
    suffix = Path(image.filename).suffix or ".jpg"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await image.read())
        tmp_path = tmp.name
    try:
        with open(tmp_path, "rb") as f:
            image_data = base64.b64encode(f.read()).decode("utf-8")
        ext = suffix.lstrip(".")
        mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
        api_key = os.getenv("GROQ_API_KEY", "").strip()
        from groq import Groq as _Groq
        client = _Groq(api_key=api_key)
        prompt = f"""You are a marketing assistant for a Pakistani retail shopkeeper.
Look at this product image and write a short, catchy social media post to advertise it.
Language: {language}
Format:
- 2-3 exciting lines describing the product
- Price placeholder like "Sirf Rs. [price] mein!" (or English/Urdu equivalent)
- A call to action like "WhatsApp karein" or "Aaj hi lein"
- 3-4 relevant emojis
Keep it under 5 lines. Make it sound like a local dukaan owner posting on Facebook/WhatsApp."""
        response = client.chat.completions.create(
            model=VISION_MODEL,
            messages=[{"role": "user", "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{image_data}"}},
            ]}],
            temperature=0.7, max_tokens=200,
        )
        result = response.choices[0].message.content.strip()
    except Exception as e:
        print("PRODUCT DESC ERROR:", e)
        result = "Maafi chahta hoon, abhi service available nahi. Thori der baad try karein."
    finally:
        os.unlink(tmp_path)
    return {"result": result}


@app.post("/api/inventory")
async def api_inventory(image: UploadFile = File(...)):
    suffix = Path(image.filename).suffix or ".jpg"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await image.read())
        tmp_path = tmp.name
    try:
        result = analyze_inventory(tmp_path)
    finally:
        os.unlink(tmp_path)
    return {"result": result}


@app.post("/api/voice")
async def api_voice(
    audio: UploadFile = File(...),
    language: str = Form("Roman Urdu"),
):
    suffix = Path(audio.filename).suffix or ".wav"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await audio.read())
        tmp_path = tmp.name
    try:
        transcript, response = handle_voice_query(tmp_path, language)
    finally:
        os.unlink(tmp_path)
    return {"transcript": transcript, "response": response}


@app.get("/api/dashboard")
async def api_dashboard(request: Request):
    state = _get_session(request)
    profit_history = state["profit_history"]
    health_history = state["shop_health_history"]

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

    return {
        "avg_margin": avg_margin,
        "avg_health": avg_health,
        "risk_score": risk_score,
        "total_invoices": state["total_invoices"],
        "total_invoice_value": state["total_invoice_value"],
        "profit_history": [list(r) for r in profit_history],
        "health_history": [list(r) for r in health_history],
    }


# Mount Gradio AFTER all FastAPI routes are registered.
# In Gradio 6, theme/css/js must be passed here (not to Blocks()).
app = gr.mount_gradio_app(
    app,
    gradio_demo,
    path="/app",
    theme=gradio_theme,
    css=gradio_css,
    js="() => { document.documentElement.classList.remove('dark'); }",
)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=False)
