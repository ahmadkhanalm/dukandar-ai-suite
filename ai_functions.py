from dotenv import load_dotenv
load_dotenv()

import os

try:
    from groq import Groq
except Exception:
    Groq = None

from prompts import SYSTEM_PROMPT, TONE_CASUAL, TONE_FORMAL, TONE_FRIENDLY



AI_FEATURE_FALLBACK = "Maafi chahta hoon, abhi service available nahi. Thori der baad try karein."

TONE_MAP = {
    "Friendly": TONE_FRIENDLY,
    "Formal": TONE_FORMAL,
    "Casual": TONE_CASUAL,
}

LANGUAGE_INSTRUCTION = {
    "English": (
        "Write the ENTIRE reply in English only. "
        "Do not use Urdu script or Roman Urdu words. Use normal English."
    ),
    "Urdu": (
        "Write the ENTIRE reply in Urdu using Urdu script (Nastaliq), e.g. السلام علیکم. "
        "Do NOT use English sentences or Roman/Latin letters for the main text. "
        "Numbers and 'Rs.' may stay in Latin form."
    ),
    "Roman Urdu": (
        "Write the ENTIRE reply in Roman Urdu — Urdu language written using English/Latin letters "
        "(e.g. 'Assalamualaikum, aap ka order jald aa jayega'). "
        "Do NOT use Urdu script. Do NOT write in pure English."
    ),
}


def language_directive(language: str) -> str:
    return LANGUAGE_INSTRUCTION.get(language, LANGUAGE_INSTRUCTION["Roman Urdu"])
def call_model(user_prompt: str, tone: str = "Friendly", extra_system: str = "") -> str:
    tone_addition = TONE_MAP.get(tone, TONE_FRIENDLY)

    system_message = "\n".join(
        part for part in [SYSTEM_PROMPT, tone_addition, extra_system]
        if part
    )

    try:
        api_key = os.getenv("GROQ_API_KEY", "").strip()

        if Groq is None or not api_key:
            raise RuntimeError("Groq SDK or API key missing.")

        client = Groq(api_key=api_key)

        response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.4,
            max_tokens=180,
        )

        return response.choices[0].message.content.strip()

    except Exception as e:
        print("GROQ ERROR:", e)
        return AI_FEATURE_FALLBACK


def _offline_whatsapp_reply(message: str, tone: str, language: str) -> str:
    text = message.lower()

    if language == "English":
        greeting = "Assalamualaikum," if tone != "Formal" else "Dear Customer,"
        if "discount" in text:
            return f"{greeting}\nWe can offer our best possible rate on your order.\nPlease visit/send quantity and I will confirm the final Rs. price.\nThank you."
        if "delivery" in text or "order" in text:
            return f"{greeting}\nYour order will be delivered as soon as possible.\nI will confirm the exact time shortly.\nThank you."
        if "stock" in text:
            return f"{greeting}\nI will check stock and confirm availability shortly.\nIf available, I can reserve it for you.\nThank you."
        return f"{greeting}\nThank you for your message.\nI will check and reply with details shortly."

    if language == "Urdu":
        if "discount" in text:
            return "السلام علیکم،\nہم آپ کو بہترین مناسب ریٹ دے دیں گے۔\nبراہ کرم مقدار بتا دیں تاکہ فائنل قیمت کنفرم کر دوں۔\nشکریہ۔"
        if "delivery" in text or "order" in text:
            return "السلام علیکم،\nآپ کا آرڈر جلد ڈیلیور کر دیا جائے گا۔\nمیں تھوڑی دیر میں exact وقت کنفرم کر دیتا ہوں۔\nشکریہ۔"
        if "stock" in text:
            return "السلام علیکم،\nمیں اسٹاک چیک کر کے ابھی کنفرم کر دیتا ہوں۔\nاگر دستیاب ہوا تو آپ کے لیے رکھ دوں گا۔\nشکریہ۔"
        return "السلام علیکم،\nآپ کے میسج کا شکریہ۔\nمیں چیک کر کے جلد تفصیل بھیجتا ہوں۔"

    if "discount" in text:
        return "Assalamualaikum,\nAap ke liye best possible rate laga dein ge.\nQuantity bata dein, final Rs. price confirm kar deta hoon.\nShukriya."
    if "delivery" in text or "order" in text:
        return "Assalamualaikum,\nAap ka order jald deliver ho jayega.\nMain thori der mein exact time confirm kar deta hoon.\nShukriya."
    if "stock" in text:
        return "Assalamualaikum,\nMain stock check kar ke abhi confirm kar deta hoon.\nAvailable hua to aap ke liye reserve kar dunga.\nShukriya."
    return "Assalamualaikum,\nAap ke message ka shukriya.\nMain check kar ke jald details bhejta hoon."


def _offline_supplier_message(request: str, language: str) -> str:
    if language == "English":
        return (
            "Dear Supplier,\n"
            f"Please arrange this stock: {request}.\n"
            "Kindly confirm availability and best Rs. rate.\n"
            "Thank you."
        )
    if language == "Urdu":
        return (
            "السلام علیکم،\n"
            f"براہ کرم یہ اسٹاک ارینج کر دیں: {request}\n"
            "Availability اور بہترین Rs. ریٹ کنفرم کر دیں۔\n"
            "شکریہ۔"
        )
    return (
        "Assalamualaikum,\n"
        f"Ye stock arrange kar dein: {request}.\n"
        "Availability aur best Rs. rate confirm kar dein.\n"
        "Shukriya."
    )


def generate_whatsapp_reply(message: str, tone: str, language: str) -> str:
    """
    Generates a professional WhatsApp reply for a shopkeeper.
    message  : the customer's incoming message
    tone     : "Friendly" | "Formal" | "Casual"
    language : "Roman Urdu" | "Urdu" | "English"
    """
    try:
        if not message or len(message.strip()) < 3:
            return "Please kuch type karein pehle."

        extra = f"""
        The shopkeeper received this customer message:
        "{message}"

        Write a reply the shopkeeper can send back on WhatsApp.

        OUTPUT LANGUAGE (must follow strictly): {language_directive(language)}

        Keep it under 4 lines.
        Start with a greeting if appropriate.
        Do not ask for clarification - give a helpful, complete reply.
        Mention Rs. only if price is discussed.
        """
        response = call_model(extra, tone=tone)
        if response == AI_FEATURE_FALLBACK:
            return _offline_whatsapp_reply(message, tone, language)
        return response
    except Exception:
        return AI_FEATURE_FALLBACK


def generate_supplier_message(request: str, language: str) -> str:
    """
    Turns a rough shopkeeper note into a professional supplier order message.
    request  : freeform text like "Need 10 cartons milk urgently"
    language : "Roman Urdu" | "Urdu" | "English"
    """
    try:
        if not request or len(request.strip()) < 3:
            return "Please kuch type karein pehle."

        extra = f"""
        The shopkeeper wants to send this order/request to their supplier:
        "{request}"

        Write a short, polite, professional WhatsApp message to the supplier.

        OUTPUT LANGUAGE (must follow strictly): {language_directive(language)}

        Format:
          - Start with a greeting (Assalamualaikum, or Dear Supplier if English)
          - State the requirement clearly (quantity + item)
          - Ask for availability and rate
          - End with a closing (Shukriya / Thank you)

        Keep it under 6 lines. No extra explanations.
        """
        response = call_model(extra, tone="Formal")
        if response == AI_FEATURE_FALLBACK:
            return _offline_supplier_message(request, language)
        return response
    except Exception:
        return AI_FEATURE_FALLBACK

def analyze_shop_health(revenue, profit, problem):
    """
    AI Shop Doctor
    Provides a business health analysis for small shopkeepers.
    """

    try:
        revenue = float(revenue)
        profit = float(profit)

        if revenue <= 0:
            return "Please enter a valid monthly revenue."

        margin = (profit / revenue) * 100

        extra = f"""
        You are an expert retail business consultant helping small shopkeepers.

        Business Data:
        Monthly Revenue: Rs.{revenue}
        Monthly Profit: Rs.{profit}
        Profit Margin: {margin:.2f}%
        Main Problem: {problem}

        Generate:

        Business Health Score (0-100)

        Sections:
        1. Health Score
        2. Key Issues
        3. Recommendations
        4. Potential Monthly Improvement

        Keep under 10 lines.
        Use bullet points.
        """

        response = call_model(
            extra,
            tone="Formal"
        )

        if response == AI_FEATURE_FALLBACK:

            if margin < 5:
                score = 35
            elif margin < 10:
                score = 55
            elif margin < 20:
                score = 75
            else:
                score = 90

            return f"""
Business Health Score: {score}/100

Key Issues:
• {problem}

Recommendations:
• Reduce wastage
• Focus on fast-moving inventory
• Improve supplier negotiations

Potential Monthly Improvement:
+Rs.5,000 to Rs.10,000
"""

        return response

    except Exception:
        return AI_FEATURE_FALLBACK

if __name__ == "__main__":
    print(call_model("Say hello in one sentence"))