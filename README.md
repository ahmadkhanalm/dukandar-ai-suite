# Dukandar AI Suite: Smart Retail & Kiryana Assistant for Pakistan

A comprehensive, AI-powered store management and automation suite built specifically for small Pakistani retail shopkeepers (Kiryana store owners, wholesalers, and local merchants). Optimized for Roman Urdu, Urdu script, and English business workflows.

![Dukandar AI Interface Banner](assets/interface.png)

---

## Executive Summary

Small retail merchants across Pakistan handle dozens of daily operational tasks: responding to customer inquiries on WhatsApp, managing supplier stock orders, calculating thin profit margins, managing customer credit (*Udhaar*), creating receipts, and tracking store health.

**Dukandar AI Suite** unifies these critical shopkeeping functions into a fast, multi-interface web platform powered by Groq LLaMA 3.1 LLMs, LLaMA 3.2 Vision models, and Whisper Large v3 Turbo speech recognition.

The system features complete offline fallback capabilities, ensuring that key store tools (Profit Calculator, Invoice Maker, Udhaar Ledger, and offline business reply templates) function reliably even without active cloud API connectivity.

---

## Key Features

### 1. WhatsApp Customer Reply Engine
Generates clear, culturally appropriate customer responses for WhatsApp:
* **Multi-Language Support**: Roman Urdu (e.g., *"Assalamualaikum, aap ka order jald aa jayega"*), native Urdu script (Nastaliq), or English.
* **Tone Control**: Friendly, Formal, or Casual tone selection depending on customer relationship.
* **Offline Fallback**: Automatic instant offline templates for delivery, stock inquiries, and price discount queries when offline.

### 2. Supplier Purchase Order Generator
Transforms quick shopkeeper notes (e.g., *"Need 10 cartons milk urgently"*) into structured, professional WhatsApp purchase orders ready to send to distributors and suppliers.

### 3. Voice-Powered Store Query Assistant
Voice query engine designed for hands-free operation behind the counter:
* Accepts direct microphone audio input or recorded voice clips.
* Powered by Whisper Large v3 Turbo with custom Pakistani speech context biasing.
* Includes dynamic audio amplification (`6.0x` gain boosting) and peak silence detection for low-cost microphones.

### 4. Vision AI Shelf & Inventory Scanner
Automates visual inventory checks using Groq LLaMA 3.2 Vision models:
* Upload a photograph of store shelves, stock boxes, or product display racks.
* Automatically counts estimated stock quantities, detects missing/empty shelf spaces, and flags low-stock warnings.

### 5. Product Ad & Marketing Content Creator
Generates catchy social media promotional copy for Facebook and WhatsApp status updates directly from product photos.

### 6. Profit Margin & Markup Calculator
Pure mathematical calculation engine (no API dependent) to evaluate:
* Profit amount in Pakistani Rupees (Rs.).
* Profit Margin percentage (`Profit / Selling Price`).
* Recommended selling price based on target margin thresholds.

### 7. Digital Invoice & Receipt Maker
Natural language receipt parser:
* Input items in natural text (e.g., *"2 bread 120, 1 milk 220, 3 eggs 30"*).
* Computes subtotal, tax/discount breakdowns, and outputs itemized printable receipt layouts.

### 8. Udhaar (Customer Debt & Credit) Ledger
Integrated customer credit tracker to record pending customer debts, payment installments, customer ledger histories, and total outstanding store receivables.

### 9. AI Shop Doctor (Business Health Diagnostic)
Evaluates monthly revenue, net profit, and reported operational challenges to produce:
* Business Health Score (0 to 100).
* Risk Score assessment based on margin vulnerabilities.
* Actionable, step-by-step profit improvement recommendations (+Rs. 5,000 to Rs. 10,000 estimated monthly upside).

### 10. Real-Time Store Analytics Dashboard
Interactive analytics dashboard generating live visual charts (profit history trends, margin comparisons, shop health progression) rendered via Matplotlib and Gradio Plot components.

---

## Audio & Video Speech Transcription Engine

The voice assistant architecture is engineered specifically for Urdu and Pakistani English phonetic structures, addressing common speech-to-text challenges in retail environments:

1. **Context Biasing**: Injects domain-specific lexical prompts (*Assalamualaikum, stock, order, udhaar, qeemat*) into the Whisper decoding pipeline, preventing transcription drift.
2. **Gain Amplification**: Applies a 16-bit linear PCM signal booster to faint microphone recordings before spectral analysis.
3. **Hallucination Prevention**: Suppresses generic YouTube/Arabic speech artifacts on short voice snippets by locking transcription language tags to `ur` (Urdu).

---

## Technology Stack

* **Backend Framework**: Python 3.11, FastAPI, Uvicorn
* **User Interface**: Gradio 6, Tailwind CSS, HTML5, JavaScript
* **AI Models (via Groq Cloud API)**:
  * Text Generation: `llama-3.1-8b-instant`
  * Vision Analytics: `llama-3.2-11b-vision-preview`
  * Audio Transcription: `whisper-large-v3-turbo`
* **Data Visualization & Math**: Matplotlib, NumPy
* **Testing & QA**: Pytest, Asyncio, UnitTest Mock

---

## Project Structure

```text
dukandar-ai-suite/
├── .env.example              # Template for environment configuration
├── .gitignore                # Production git exclusion rules
├── LICENSE                   # MIT Open Source License
├── README.md                 # Complete repository documentation
├── requirements.txt          # Python dependency list
├── start_server.bat          # Windows server launcher script
├── app.py                    # Gradio standalone app & UI tabs layout
├── server.py                 # FastAPI production server & API routes
├── ai_functions.py           # Core Groq LLM integration & offline fallbacks
├── calculator.py             # Profit and margin financial math engine
├── dashboard.py              # State management & Matplotlib chart generator
├── examples.py               # Pre-populated demonstration dataset
├── inventory.py              # Vision AI shelf analysis pipeline
├── invoice.py                # Natural language item parsing & receipt formatter
├── prompts.py                # System prompts & cultural directive rules
├── voice.py                  # Audio gain boosting & Whisper transcription engine
├── assets/
│   └── interface.png         # Platform screenshot & banner graphic
├── docs/                     # Design specs and architectural plans
│   └── superpowers/
│       ├── plans/
│       └── specs/
├── static/                   # Production HTML landing page & assets
│   ├── index.html
│   ├── landing.html
│   └── test_shelf.jpg
└── tests/                    # Automated test suite
    ├── test_dashboard.py
    ├── test_inventory.py
    └── test_voice.py
```

---

## Installation & Setup Guide

### System Requirements
* Python 3.10 or higher
* Pip package manager
* (Optional) Groq API Key for live AI generation

### Step 1: Clone Repository
```bash
git clone https://github.com/your-username/dukandar-ai-suite.git
cd dukandar-ai-suite
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Configure Environment
Create a `.env` file from the provided template:
```bash
cp .env.example .env
```
Edit `.env` and insert your Groq API key:
```ini
GROQ_API_KEY=gsk_your_groq_api_key_here
```
*(Note: If no API key is provided, the platform automatically switches to offline mode for core features).*

---

## Running the Application

### Production Server (FastAPI + Embedded Gradio + Landing Page)
Run the launcher script or command:
```bash
start_server.bat
```
Or via command line:
```bash
python -m uvicorn server:app --host 127.0.0.1 --port 8000
```
Then open your web browser at:
* **Landing Page**: `http://127.0.0.1:8000/`
* **Full Application Suite**: `http://127.0.0.1:8000/app`

### Standalone Gradio Interface
To run the Gradio interface directly:
```bash
python app.py
```
App will launch at: `http://127.0.0.1:7860`

---

## API Endpoints Reference

The FastAPI server exposes clean REST endpoints for headless integration with mobile apps or WhatsApp bots:

| Endpoint | Method | Description | Parameters |
| :--- | :--- | :--- | :--- |
| `/` | `GET` | Serves main HTML landing page | None |
| `/app` | `GET` | Redirects to light-themed Gradio app | None |
| `/api/whatsapp` | `POST` | Generates WhatsApp customer reply | `message`, `tone`, `language` |
| `/api/supplier` | `POST` | Generates supplier order message | `request_text`, `language` |
| `/api/profit` | `POST` | Calculates margin & profit math | `cost_price`, `selling_price` |
| `/api/health` | `POST` | Generates business health diagnosis | `revenue`, `profit`, `problem` |

---

## Running Automated Tests

Run the full Pytest verification suite:
```bash
python -m pytest
```

Expected output:
```text
tests/test_dashboard.py ........
tests/test_inventory.py ...
tests/test_voice.py .....
16 passed in 11.41s
```

---

## Security & Secrets Management

This repository adheres to strict security standards:
* Secrets, API keys, and environment files (`.env`, `*.key`) are permanently excluded via `.gitignore`.
* No hardcoded credentials or access keys are present in any source code file.

---

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for complete details.