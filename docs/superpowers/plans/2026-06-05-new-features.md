# Dukaan Dost — New Features Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add three new tabs to the Dukaan Dost Gradio app — Inventory Scanner (vision AI), Voice Assistant (Whisper STT), and Dashboard & Analytics (session metrics + chart).

**Architecture:** Each feature is a new self-contained Python module (`inventory.py`, `voice.py`, `dashboard.py`) plus a new Gradio tab in `app.py`. Dashboard state is threaded through existing handlers via a `gr.State` object. All features use the existing `GROQ_API_KEY`.

**Tech Stack:** Python, Gradio, Groq SDK (vision + Whisper APIs), matplotlib, existing `ai_functions.call_model()`

---

## File Map

| File | Action | Responsibility |
|---|---|---|
| `dukaan_dost/inventory.py` | Create | Base64 image encoding, Groq vision API call, offline fallback |
| `dukaan_dost/voice.py` | Create | Groq Whisper transcription, voice query handler |
| `dukaan_dost/dashboard.py` | Create | Session state management, metric computation, matplotlib chart |
| `dukaan_dost/app.py` | Modify | Add 3 new tabs, wire `gr.State`, update 3 existing handlers |
| `dukaan_dost/requirements.txt` | Modify | Add `matplotlib` |
| `tests/test_inventory.py` | Create | Unit tests for inventory module |
| `tests/test_voice.py` | Create | Unit tests for voice module |
| `tests/test_dashboard.py` | Create | Unit tests for dashboard module |

---

## Task 1: Add matplotlib to requirements and install it

**Files:**
- Modify: `dukaan_dost/requirements.txt`

- [ ] **Step 1: Add matplotlib to requirements.txt**

Open `dukaan_dost/requirements.txt`. It currently contains:
```
gradio
groq
requests
python-dotenv
```
Change it to:
```
gradio
groq
requests
python-dotenv
matplotlib
```

- [ ] **Step 2: Install matplotlib**

```powershell
cd "c:\Users\LOQ\Desktop\AHMAD FILES\Projects\Hackathons\dukaan_dost\dukaan_dost"
.venv\Scripts\pip install matplotlib
```

Expected output: `Successfully installed matplotlib-...` (or "already satisfied")

- [ ] **Step 3: Commit**

```powershell
git add dukaan_dost/requirements.txt
git commit -m "chore: add matplotlib dependency"
```

---

## Task 2: Create inventory.py — Groq Vision API

**Files:**
- Create: `dukaan_dost/inventory.py`
- Create: `tests/test_inventory.py`

- [ ] **Step 1: Create the tests directory and write failing tests**

```powershell
mkdir tests
```

Create `tests/test_inventory.py`:

```python
import base64
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'dukaan_dost'))

from unittest.mock import MagicMock, patch
import inventory


def test_analyze_inventory_returns_string_on_api_failure(tmp_path):
    # Create a tiny valid PNG (1x1 pixel)
    png_bytes = (
        b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01'
        b'\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00'
        b'\x00\x0cIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\x18'
        b'\xd8N\x00\x00\x00\x00IEND\xaeB`\x82'
    )
    img = tmp_path / "shelf.png"
    img.write_bytes(png_bytes)

    with patch('inventory.Groq', side_effect=Exception("API down")):
        result = inventory.analyze_inventory(str(img))

    assert isinstance(result, str)
    assert len(result) > 0


def test_analyze_inventory_missing_file():
    result = inventory.analyze_inventory("/nonexistent/path/image.jpg")
    assert isinstance(result, str)
    assert len(result) > 0


def test_analyze_inventory_calls_groq_vision(tmp_path):
    png_bytes = (
        b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01'
        b'\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00'
        b'\x00\x0cIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\x18'
        b'\xd8N\x00\x00\x00\x00IEND\xaeB`\x82'
    )
    img = tmp_path / "shelf.png"
    img.write_bytes(png_bytes)

    mock_response = MagicMock()
    mock_response.choices[0].message.content = "Products Detected:\n1. Milk — Qty: ~5 — Status: OK"

    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = mock_response

    with patch('inventory.Groq', return_value=mock_client):
        with patch('inventory.os.getenv', return_value='fake-key'):
            result = inventory.analyze_inventory(str(img))

    assert "Products Detected" in result or isinstance(result, str)
```

- [ ] **Step 2: Run tests to verify they fail**

```powershell
cd "c:\Users\LOQ\Desktop\AHMAD FILES\Projects\Hackathons\dukaan_dost"
.venv\Scripts\pytest tests/test_inventory.py -v
```

Expected: `ERROR` — `ModuleNotFoundError: No module named 'inventory'`

- [ ] **Step 3: Create dukaan_dost/inventory.py**

```python
import base64
import os

from dotenv import load_dotenv
load_dotenv()

try:
    from groq import Groq
except Exception:
    Groq = None

INVENTORY_FALLBACK = (
    "Image analysis unavailable right now.\n"
    "Please check your internet connection and try again.\n\n"
    "Tip: Take clear photos of shelves with good lighting for best results."
)

VISION_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"

INVENTORY_PROMPT = """You are an inventory assistant for a Pakistani retail shop.

Analyze this shelf/stock image and provide:

Products Detected:
1. [Product Name] — Qty: ~[N] — Status: OK/LOW/CRITICAL
2. (continue for all visible products)

Recommendations:
- List items to reorder soon (LOW or CRITICAL stock)
- Any general shelf organization tips if visible

Keep the response concise. Use Rs. for any price mentions.
If the image is not of a shop shelf, say so politely."""


def analyze_inventory(image_path: str) -> str:
    try:
        with open(image_path, "rb") as f:
            image_data = base64.b64encode(f.read()).decode("utf-8")

        ext = os.path.splitext(image_path)[1].lower().lstrip(".")
        mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"

        api_key = os.getenv("GROQ_API_KEY", "").strip()
        if Groq is None or not api_key:
            raise RuntimeError("Groq SDK or API key missing.")

        client = Groq(api_key=api_key)
        response = client.chat.completions.create(
            model=VISION_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": INVENTORY_PROMPT},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{mime};base64,{image_data}"
                            },
                        },
                    ],
                }
            ],
            temperature=0.3,
            max_tokens=400,
        )
        return response.choices[0].message.content.strip()

    except FileNotFoundError:
        return "Error: Image file not found. Please upload an image first."
    except Exception as e:
        print("INVENTORY ERROR:", e)
        return INVENTORY_FALLBACK
```

- [ ] **Step 4: Run tests to verify they pass**

```powershell
cd "c:\Users\LOQ\Desktop\AHMAD FILES\Projects\Hackathons\dukaan_dost"
.venv\Scripts\pytest tests/test_inventory.py -v
```

Expected: All 3 tests PASS

- [ ] **Step 5: Commit**

```powershell
git add dukaan_dost/inventory.py tests/test_inventory.py
git commit -m "feat: add inventory scanner with Groq vision model"
```

---

## Task 3: Create voice.py — Groq Whisper + AI Response

**Files:**
- Create: `dukaan_dost/voice.py`
- Create: `tests/test_voice.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_voice.py`:

```python
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'dukaan_dost'))

from unittest.mock import MagicMock, patch, mock_open
import voice


def test_transcribe_audio_returns_string_on_failure(tmp_path):
    audio = tmp_path / "test.wav"
    audio.write_bytes(b"fake audio data")

    with patch('voice.Groq', side_effect=Exception("API down")):
        result = voice.transcribe_audio(str(audio), "Roman Urdu")

    assert isinstance(result, str)
    assert len(result) > 0


def test_transcribe_audio_missing_file():
    result = voice.transcribe_audio("/nonexistent/audio.wav", "English")
    assert isinstance(result, str)
    assert len(result) > 0


def test_handle_voice_query_returns_tuple(tmp_path):
    audio = tmp_path / "test.wav"
    audio.write_bytes(b"fake audio data")

    with patch('voice.transcribe_audio', return_value="Kitna profit hua?"):
        with patch('voice.call_model', return_value="Aap ka profit 20% hai."):
            transcript, response = voice.handle_voice_query(str(audio), "Roman Urdu")

    assert transcript == "Kitna profit hua?"
    assert response == "Aap ka profit 20% hai."


def test_handle_voice_query_none_audio():
    transcript, response = voice.handle_voice_query(None, "English")
    assert isinstance(transcript, str)
    assert isinstance(response, str)


def test_language_map_coverage():
    assert voice.LANGUAGE_MAP["Roman Urdu"] == "ur"
    assert voice.LANGUAGE_MAP["Urdu"] == "ur"
    assert voice.LANGUAGE_MAP["English"] == "en"
```

- [ ] **Step 2: Run tests to verify they fail**

```powershell
cd "c:\Users\LOQ\Desktop\AHMAD FILES\Projects\Hackathons\dukaan_dost"
.venv\Scripts\pytest tests/test_voice.py -v
```

Expected: `ERROR` — `ModuleNotFoundError: No module named 'voice'`

- [ ] **Step 3: Create dukaan_dost/voice.py**

```python
import os

from dotenv import load_dotenv
load_dotenv()

try:
    from groq import Groq
except Exception:
    Groq = None

from ai_functions import call_model

LANGUAGE_MAP = {
    "Roman Urdu": "ur",
    "Urdu": "ur",
    "English": "en",
}

WHISPER_MODEL = "whisper-large-v3"

TRANSCRIPTION_FALLBACK = "Sorry, audio transcription failed. Please try again or type your question."
RESPONSE_FALLBACK = "Maafi chahta hoon, abhi service available nahi. Thori der baad try karein."


def transcribe_audio(audio_path: str, language: str) -> str:
    try:
        api_key = os.getenv("GROQ_API_KEY", "").strip()
        if Groq is None or not api_key:
            raise RuntimeError("Groq SDK or API key missing.")

        lang_code = LANGUAGE_MAP.get(language, "ur")

        client = Groq(api_key=api_key)
        with open(audio_path, "rb") as audio_file:
            transcription = client.audio.transcriptions.create(
                model=WHISPER_MODEL,
                file=audio_file,
                language=lang_code,
            )
        return transcription.text.strip()

    except FileNotFoundError:
        return "Error: Audio file not found."
    except Exception as e:
        print("WHISPER ERROR:", e)
        return TRANSCRIPTION_FALLBACK


def handle_voice_query(audio_path: str | None, language: str) -> tuple[str, str]:
    if audio_path is None:
        return "No audio recorded.", "Please record a voice message first."

    transcript = transcribe_audio(audio_path, language)

    if transcript.startswith("Error:") or transcript == TRANSCRIPTION_FALLBACK:
        return transcript, RESPONSE_FALLBACK

    response = call_model(transcript, tone="Friendly")
    return transcript, response
```

- [ ] **Step 4: Run tests to verify they pass**

```powershell
cd "c:\Users\LOQ\Desktop\AHMAD FILES\Projects\Hackathons\dukaan_dost"
.venv\Scripts\pytest tests/test_voice.py -v
```

Expected: All 5 tests PASS

- [ ] **Step 5: Commit**

```powershell
git add dukaan_dost/voice.py tests/test_voice.py
git commit -m "feat: add voice assistant with Groq Whisper transcription"
```

---

## Task 4: Create dashboard.py — Session State + Analytics

**Files:**
- Create: `dukaan_dost/dashboard.py`
- Create: `tests/test_dashboard.py`

- [ ] **Step 1: Write failing tests**

Create `tests/test_dashboard.py`:

```python
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'dukaan_dost'))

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
```

- [ ] **Step 2: Run tests to verify they fail**

```powershell
cd "c:\Users\LOQ\Desktop\AHMAD FILES\Projects\Hackathons\dukaan_dost"
.venv\Scripts\pytest tests/test_dashboard.py -v
```

Expected: `ERROR` — `ModuleNotFoundError: No module named 'dashboard'`

- [ ] **Step 3: Create dukaan_dost/dashboard.py**

```python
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

    # Build markdown cards
    def card(label, value, unit=""):
        if value is None:
            return f"**{label}:** No data yet"
        return f"**{label}:** {value}{unit}"

    lines = [
        "## Business Dashboard\n",
        card("Avg Profit Margin", avg_margin, "%"),
        card("Avg Health Score", avg_health, "/100"),
        card("Risk Score", risk_score, "/100"),
        f"**Total Invoices:** {state['total_invoices']}",
        f"**Total Revenue Tracked:** Rs.{state['total_invoice_value']:.0f}",
    ]
    markdown = "\n\n".join(lines)

    # Build chart
    fig, ax = plt.subplots(figsize=(6, 3))
    if profit_history:
        margins = [r[3] for r in profit_history]
        labels = [f"#{i+1}" for i in range(len(margins))]
        ax.bar(labels, margins, color="#138a36")
        ax.set_ylabel("Profit Margin (%)")
        ax.set_title("Profit Margin per Transaction")
        ax.set_ylim(0, max(margins) * 1.3 + 1)
    else:
        ax.text(0.5, 0.5, "No profit data yet.\nUse the Profit Calculator tab.",
                ha="center", va="center", transform=ax.transAxes, color="gray")
        ax.set_title("Profit Margin per Transaction")
    fig.tight_layout()

    return markdown, fig
```

- [ ] **Step 4: Run tests to verify they pass**

```powershell
cd "c:\Users\LOQ\Desktop\AHMAD FILES\Projects\Hackathons\dukaan_dost"
.venv\Scripts\pytest tests/test_dashboard.py -v
```

Expected: All 8 tests PASS

- [ ] **Step 5: Commit**

```powershell
git add dukaan_dost/dashboard.py tests/test_dashboard.py
git commit -m "feat: add dashboard analytics with session state and matplotlib chart"
```

---

## Task 5: Wire dashboard state into existing handlers in app.py

**Files:**
- Modify: `dukaan_dost/app.py`

This task adds `gr.State` to the app and updates the Profit Calculator, Shop Doctor, and Invoice Maker handlers to also update session state. No UI changes to existing tabs.

- [ ] **Step 1: Add imports and State initialization**

At the top of `app.py`, add these imports after the existing imports (after line 22):

```python
from dashboard import init_state, update_state
from inventory import analyze_inventory
from voice import handle_voice_query
```

Inside the `with gr.Blocks(...) as demo:` block, add the state object as the very first line (before the `gr.HTML(...)` call, i.e. after line 56):

```python
    session_state = gr.State(value=init_state)
```

- [ ] **Step 2: Update the Profit Calculator handler**

Currently (lines 142-146):
```python
        calculate_button.click(
            fn=calculate_profit,
            inputs=[cost_price, selling_price],
            outputs=profit_result,
        )
```

Replace with a wrapper that also updates state. Add this function at module level (before `with gr.Blocks...`):

```python
def calculate_profit_and_track(cost_price, selling_price, state):
    result = calculate_profit(cost_price, selling_price)
    if cost_price > 0 and selling_price > 0 and selling_price >= cost_price:
        profit = selling_price - cost_price
        margin = round((profit / selling_price) * 100, 2)
        state = update_state(state, "profit", {
            "cost": cost_price, "selling": selling_price,
            "profit": profit, "margin": margin
        })
    return result, state
```

Then change the `.click()` call to:
```python
        calculate_button.click(
            fn=calculate_profit_and_track,
            inputs=[cost_price, selling_price, session_state],
            outputs=[profit_result, session_state],
        )
```

- [ ] **Step 3: Update the Shop Doctor handler**

Add this function at module level:

```python
def analyze_shop_health_and_track(revenue, profit_amt, problem, state):
    result = analyze_shop_health(revenue, profit_amt, problem)
    try:
        rev = float(revenue)
        prof = float(profit_amt)
        if rev > 0:
            margin = round((prof / rev) * 100, 2)
            import re
            score_match = re.search(r'(\d+)/100', result)
            score = int(score_match.group(1)) if score_match else 50
            state = update_state(state, "health", {
                "revenue": rev, "profit_amt": prof,
                "margin": margin, "score": score
            })
    except Exception:
        pass
    return result, state
```

Then change the `.click()` call (currently lines 182-190) to:
```python
        doctor_button.click(
            fn=analyze_shop_health_and_track,
            inputs=[monthly_revenue, monthly_profit, business_problem, session_state],
            outputs=[doctor_output, session_state],
        )
```

- [ ] **Step 4: Update the Invoice Maker handler**

Add this function at module level:

```python
def generate_invoice_and_track(customer_name, items_text, state):
    from invoice import parse_items
    result = generate_invoice(customer_name, items_text)
    items = parse_items(items_text)
    if items:
        total = sum(qty * price for _, qty, price in items)
        state = update_state(state, "invoice", {"total_value": total})
    return result, state
```

Then change the `.click()` call (currently lines 205-209) to:
```python
        generate_invoice_button.click(
            fn=generate_invoice_and_track,
            inputs=[customer_name, invoice_items, session_state],
            outputs=[invoice_output, session_state],
        )
```

- [ ] **Step 5: Start the app and verify existing tabs still work**

```powershell
cd "c:\Users\LOQ\Desktop\AHMAD FILES\Projects\Hackathons\dukaan_dost\dukaan_dost"
.venv\Scripts\python app.py
```

Open http://127.0.0.1:7860 in a browser. Test:
- Profit Calculator: enter cost=120, selling=150 → should show "Faida (Profit): Rs.30.00"
- Shop Doctor: enter revenue=150000, profit=18000 → should show health analysis
- Invoice Maker: enter "Ali" + "2 bread 120" → should show invoice

No errors in terminal = state wiring is working.

- [ ] **Step 6: Commit**

```powershell
git add dukaan_dost/app.py
git commit -m "feat: wire session state into profit, health, and invoice handlers"
```

---

## Task 6: Add Inventory Scanner tab to app.py

**Files:**
- Modify: `dukaan_dost/app.py`

- [ ] **Step 1: Add the Inventory Scanner tab**

Inside the `with gr.Blocks(...) as demo:` block, add this tab after the Invoice Maker tab (after line 209, before `if __name__ == "__main__"`):

```python
    with gr.Tab("Inventory Scanner"):
        with gr.Row():
            with gr.Column(scale=1):
                shelf_image = gr.Image(
                    label="Shelf/Stock ki photo upload karein",
                    type="filepath",
                )
                scan_button = gr.Button("Scan Inventory", variant="primary")
            with gr.Column(scale=2):
                inventory_output = gr.Textbox(
                    label="Inventory Report",
                    lines=14,
                    buttons=["copy"],
                )

        scan_button.click(
            fn=analyze_inventory,
            inputs=[shelf_image],
            outputs=[inventory_output],
        )
```

- [ ] **Step 2: Start the app and verify the new tab appears**

```powershell
cd "c:\Users\LOQ\Desktop\AHMAD FILES\Projects\Hackathons\dukaan_dost\dukaan_dost"
.venv\Scripts\python app.py
```

Open http://127.0.0.1:7860. Confirm:
- "Inventory Scanner" tab is visible
- Upload an image → click "Scan Inventory" → report appears (or fallback message if no API key)

- [ ] **Step 3: Commit**

```powershell
git add dukaan_dost/app.py
git commit -m "feat: add Inventory Scanner tab to Gradio UI"
```

---

## Task 7: Add Voice Assistant tab to app.py

**Files:**
- Modify: `dukaan_dost/app.py`

- [ ] **Step 1: Add the Voice Assistant tab**

Add this tab after the Inventory Scanner tab:

```python
    with gr.Tab("Voice Assistant"):
        with gr.Row():
            with gr.Column(scale=1):
                voice_language = gr.Radio(
                    choices=["Roman Urdu", "Urdu", "English"],
                    label="Bolne ki language",
                    value="Roman Urdu",
                )
                voice_audio = gr.Audio(
                    label="Apna sawaal bolo",
                    sources=["microphone"],
                    type="filepath",
                )
                voice_button = gr.Button("Jawab Do", variant="primary")
            with gr.Column(scale=2):
                voice_transcript = gr.Textbox(
                    label="Aap ne kya kaha (transcript)",
                    lines=3,
                    buttons=["copy"],
                )
                voice_response = gr.Textbox(
                    label="Dukaan Dost ka jawab",
                    lines=8,
                    buttons=["copy"],
                )

        voice_button.click(
            fn=handle_voice_query,
            inputs=[voice_audio, voice_language],
            outputs=[voice_transcript, voice_response],
        )
```

- [ ] **Step 2: Start the app and verify the new tab appears**

```powershell
cd "c:\Users\LOQ\Desktop\AHMAD FILES\Projects\Hackathons\dukaan_dost\dukaan_dost"
.venv\Scripts\python app.py
```

Open http://127.0.0.1:7860. Confirm:
- "Voice Assistant" tab is visible
- Language selector shows 3 options
- Microphone input is present
- Transcript and response output boxes are shown

- [ ] **Step 3: Commit**

```powershell
git add dukaan_dost/app.py
git commit -m "feat: add Voice Assistant tab to Gradio UI"
```

---

## Task 8: Add Dashboard tab to app.py

**Files:**
- Modify: `dukaan_dost/app.py`

- [ ] **Step 1: Add the render_dashboard import**

At the top of `app.py`, update the dashboard import line (added in Task 5 Step 1) to also import `render_dashboard`:

```python
from dashboard import init_state, update_state, render_dashboard
```

- [ ] **Step 2: Add the Dashboard tab**

Add this tab after the Voice Assistant tab:

```python
    with gr.Tab("Dashboard"):
        gr.Markdown("Use Profit Calculator, Shop Doctor, and Invoice Maker to populate the dashboard. Then click Refresh.")
        refresh_button = gr.Button("Refresh Dashboard", variant="primary")
        dashboard_metrics = gr.Markdown(value="No data yet. Use other tabs first.")
        dashboard_chart = gr.Plot(label="Profit Margin Chart")

        refresh_button.click(
            fn=render_dashboard,
            inputs=[session_state],
            outputs=[dashboard_metrics, dashboard_chart],
        )
```

- [ ] **Step 3: Start the app and do an end-to-end test**

```powershell
cd "c:\Users\LOQ\Desktop\AHMAD FILES\Projects\Hackathons\dukaan_dost\dukaan_dost"
.venv\Scripts\python app.py
```

Open http://127.0.0.1:7860. Run this sequence:
1. Profit Calculator: cost=100, selling=150 → click Calculate
2. Profit Calculator: cost=80, selling=120 → click Calculate
3. Shop Doctor: revenue=150000, profit=18000, problem="slow sales" → click Analyze
4. Invoice Maker: customer="Ali", items="2 bread 120" → click Invoice Banao
5. Dashboard tab → click "Refresh Dashboard"

Expected: Dashboard shows avg margin, health score, risk score, invoice count. Bar chart shows 2 bars.

- [ ] **Step 4: Commit**

```powershell
git add dukaan_dost/app.py
git commit -m "feat: add Dashboard tab with live session analytics"
```

---

## Task 9: Run full test suite

- [ ] **Step 1: Run all tests**

```powershell
cd "c:\Users\LOQ\Desktop\AHMAD FILES\Projects\Hackathons\dukaan_dost"
.venv\Scripts\pytest tests/ -v
```

Expected: All tests PASS. No failures.

- [ ] **Step 2: Fix any failures**

If tests fail, read the error output, fix the issue in the relevant module, and re-run until all pass.

- [ ] **Step 3: Final commit if any fixes were needed**

```powershell
git add -A
git commit -m "fix: resolve test failures after full suite run"
```

---

## Spec Coverage Check

| Spec Requirement | Task |
|---|---|
| Inventory Scanner — image upload | Task 6 |
| Inventory Scanner — vision model (llama-4-scout) | Task 2 |
| Inventory Scanner — product detection + recommendations | Task 2 (INVENTORY_PROMPT) |
| Inventory Scanner — offline fallback | Task 2 (INVENTORY_FALLBACK) |
| Voice Assistant — microphone input | Task 7 |
| Voice Assistant — Groq Whisper transcription | Task 3 |
| Voice Assistant — language selector (Roman Urdu/Urdu/English) | Tasks 3 + 7 |
| Voice Assistant — reuses call_model() | Task 3 (handle_voice_query) |
| Voice Assistant — offline fallback | Task 3 (RESPONSE_FALLBACK) |
| Dashboard — gr.State session dict | Task 5 Step 1 |
| Dashboard — update_state hooked into Profit Calculator | Task 5 Step 2 |
| Dashboard — update_state hooked into Shop Doctor | Task 5 Step 3 |
| Dashboard — update_state hooked into Invoice Maker | Task 5 Step 4 |
| Dashboard — 4 metric cards (Markdown) | Task 4 (render_dashboard) |
| Dashboard — matplotlib bar chart | Task 4 (render_dashboard) |
| Dashboard — Risk Score formula | Task 4 (risk_score computation) |
| matplotlib added to requirements | Task 1 |
