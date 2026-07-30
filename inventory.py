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
