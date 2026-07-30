# Dukaan Dost — New Features Design
**Date:** 2026-06-05
**Status:** Approved

---

## Overview

Three new features added to the existing Gradio-based Dukaan Dost app for Pakistani shopkeepers. All features integrate with the existing architecture (single Python app, Groq API, tab-based UI). No new API keys required.

---

## Feature 1: Inventory Scanner

### Purpose
Allow a shopkeeper to upload a photo of their shelf/stock and receive an AI-generated inventory report — detected products, estimated quantities, low-stock flags, and reorder suggestions.

### New Files
- `inventory.py` — vision API call + offline fallback

### New Tab
- "Inventory Scanner" tab added to `app.py`

### Tech
- **Model:** `meta-llama/llama-4-scout-17b-16e-instruct` (Groq vision model, existing API key)
- **Input:** Image file (uploaded via Gradio `Image` component, type="filepath")
- **Output:** Formatted text report in a Gradio `Textbox`

### Functions
- `analyze_inventory(image_path: str) -> str`
  - Reads image from path, base64-encodes it
  - Sends to Groq vision API with structured prompt
  - Prompt asks for: numbered product list, estimated quantity per product, low-stock flags, reorder recommendations
  - Returns formatted text report
  - Falls back to a generic offline message if API fails

### Prompt Strategy
Request output in a consistent format:
```
Products Detected:
1. [Product Name] — Qty: ~[N] — Status: OK/LOW
2. ...

Recommendations:
- Reorder [X] soon
- ...
```

### UI Layout
- Image upload component
- "Scan Inventory" button
- Output textbox with report

---

## Feature 2: Voice Assistant

### Purpose
Allow shopkeeper to ask questions by voice. Audio is transcribed via Groq Whisper, then answered by the existing Dukaan Dost AI.

### New Files
- `voice.py` — transcription + query handling

### New Tab
- "Voice Assistant" tab added to `app.py`

### Tech
- **Transcription:** Groq Whisper API (`whisper-large-v3`), existing `GROQ_API_KEY`
- **AI Response:** Existing `call_model()` from `ai_functions.py` — no duplication
- **Input:** Gradio `Audio` component (microphone mode, type="filepath")
- **Language selector:** Roman Urdu / Urdu / English (Radio) — passed to Whisper as language hint for better Urdu accuracy

### Functions
- `transcribe_audio(audio_path: str, language: str) -> str`
  - Calls Groq Whisper with audio file and language hint
  - Returns transcript string
  - Falls back to error message if transcription fails

- `handle_voice_query(audio_path: str, language: str) -> tuple[str, str]`
  - Calls `transcribe_audio()` to get transcript
  - Passes transcript to existing `call_model()` from `ai_functions.py`
  - Returns `(transcript, ai_response)`

### Language Hint Mapping
| UI Label | Whisper language code |
|---|---|
| Roman Urdu | `ur` |
| Urdu | `ur` |
| English | `en` |

### UI Layout
- Language selector (Radio)
- Microphone audio input
- "Transcribed Text" output textbox
- "AI Response" output textbox

---

## Feature 3: Dashboard & Analytics

### Purpose
Show live business metrics accumulated during the session — profit history, health scores, invoice totals. Gives judges and users a real-time view of shop performance.

### New Files
- `dashboard.py` — state management + rendering

### New Tab
- "Dashboard" tab added to `app.py`

### Tech
- **State:** Gradio `gr.State` object (in-memory, lost on page refresh)
- **Charts:** matplotlib (`gr.Plot`)
- **Metric cards:** Formatted Markdown

### Session State Schema
```python
{
  "profit_history": [(cost, selling, profit, margin), ...],  # from Profit Calculator
  "shop_health_history": [(revenue, profit_amt, margin, score), ...],  # from Shop Doctor
  "total_invoices": int,  # from Invoice Maker
  "total_invoice_value": float  # from Invoice Maker
}
```

### Functions
- `init_state() -> dict`
  - Returns empty session dict with correct keys

- `update_state(state: dict, event_type: str, data: dict) -> dict`
  - Pure function — takes current state + event type + new data, returns updated state
  - `event_type` values: `"profit"`, `"health"`, `"invoice"`

- `render_dashboard(state: dict) -> tuple[str, matplotlib.figure.Figure]`
  - Computes derived metrics (avg margin, avg health score, risk score)
  - Returns formatted Markdown string (metric cards) + matplotlib bar chart figure
  - Risk Score formula: `100 - avg_health_score + (30 if avg_margin < 10 else 0)`

### Dashboard Display
**Metric Cards (Markdown):**
- Avg Profit Margin %
- Avg Health Score
- Risk Score
- Total Invoices + Total Revenue tracked

**Chart:** Bar chart of profit margin across last N profit calculator uses (matplotlib)

### Integration Points in `app.py`
The following existing button handlers are updated to also call `update_state()` and return updated state:
- Profit Calculator → `"profit"` event
- Shop Doctor → `"health"` event
- Invoice Maker → `"invoice"` event

### UI Layout
- "Refresh Dashboard" button
- Markdown component (metric cards)
- Plot component (bar chart)

---

## Integration Summary

| Feature | New File | New Tab | Existing File Changes |
|---|---|---|---|
| Inventory Scanner | `inventory.py` | Yes | `app.py` (new tab) |
| Voice Assistant | `voice.py` | Yes | `app.py` (new tab) |
| Dashboard & Analytics | `dashboard.py` | Yes | `app.py` (new tab + 3 handler updates) |

## Dependencies to Add
- `matplotlib` — for dashboard charts
- `groq` already supports vision and audio APIs — no new package needed

## Environment Variables
- `GROQ_API_KEY` — already present, covers all three features
- No new keys required
