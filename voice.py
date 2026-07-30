import array
import math
import os
import wave

import gradio as gr
from dotenv import load_dotenv
load_dotenv()

try:
    from groq import Groq
except Exception:
    Groq = None

from ai_functions import call_model

# Roman Urdu and Urdu are the SAME spoken language — always hint "ur" so
# Whisper does not mis-detect Pakistani/Urdu speech as Arabic.
LANGUAGE_MAP = {
    "Roman Urdu": "ur",
    "Urdu": "ur",
    "English": "en",
}

WHISPER_MODEL = "whisper-large-v3-turbo"

# Context prompt biases Whisper toward Pakistani-shop Urdu and suppresses the
# common "اشتركوا في القناة / subscribe to the channel" hallucination on short clips.
URDU_CONTEXT_PROMPT = (
    "Yeh aik Pakistani dukaandaar ki awaaz hai. "
    "Assalam o Alaikum, mera naam, kitne ka hai, stock, order, udhaar, qeemat."
)
ENGLISH_CONTEXT_PROMPT = "This is a Pakistani shopkeeper asking about stock, orders, price, and customers."

TRANSCRIPTION_FALLBACK = "Sorry, audio transcription failed. Please try again or type your question."
RESPONSE_FALLBACK = "Maafi chahta hoon, abhi service available nahi. Thori der baad try karein."


def _amplify_wav(audio_path: str, gain: float = 6.0) -> str:
    """
    Amplify a WAV file by gain factor. Returns new temp path or original on failure.
    Non-WAV files (webm etc.) are passed through unchanged — Whisper handles them directly.
    """
    if not audio_path.lower().endswith(".wav"):
        return audio_path  # non-WAV: skip amplification, Whisper handles natively
    try:
        with wave.open(audio_path, "rb") as w:
            params = w.getparams()
            if w.getsampwidth() != 2:
                return audio_path
            raw = w.readframes(w.getnframes())

        samples = array.array("h", raw)
        boosted = array.array("h", (
            max(-32768, min(32767, int(s * gain))) for s in samples
        ))

        import tempfile
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        tmp_path = tmp.name
        tmp.close()
        with wave.open(tmp_path, "wb") as w2:
            w2.setparams(params)
            w2.writeframes(boosted.tobytes())
        print(f"AMPLIFY: gain={gain}x saved to {tmp_path}")
        return tmp_path
    except Exception as e:
        print(f"AMPLIFY error: {e}")
        return audio_path


def _is_silent(audio_path: str, peak_threshold: int = 500) -> bool:
    """Return True if WAV audio is below silence threshold. Non-WAV files pass through."""
    if not audio_path.lower().endswith(".wav"):
        return False  # can't check webm/ogg samples — let Whisper decide
    try:
        with wave.open(audio_path, "rb") as w:
            if w.getsampwidth() != 2:
                return False
            raw = w.readframes(w.getnframes())
        samples = array.array("h", raw)
        peak = max(abs(s) for s in samples) if samples else 0
        print(f"AUDIO peak={peak} threshold={peak_threshold}")
        return peak < peak_threshold
    except Exception:
        return False


def transcribe_audio(audio_path: str, language: str) -> str | None:
    try:
        api_key = os.getenv("GROQ_API_KEY", "").strip()
        if Groq is None or not api_key:
            raise RuntimeError("Groq SDK or API key missing.")

        lang_code = LANGUAGE_MAP.get(language, "ur")
        context = ENGLISH_CONTEXT_PROMPT if lang_code == "en" else URDU_CONTEXT_PROMPT

        client = Groq(api_key=api_key)
        with open(audio_path, "rb") as audio_file:
            transcription = client.audio.transcriptions.create(
                model=WHISPER_MODEL,
                file=audio_file,
                language=lang_code,
                prompt=context,
                temperature=0.0,
            )
        return transcription.text.strip()

    except FileNotFoundError:
        return None
    except Exception as e:
        print("WHISPER ERROR:", e)
        return None


def handle_voice_query(audio_path: str | None, language: str, progress=gr.Progress()) -> tuple[str, str]:
    if audio_path is None:
        return "No audio recorded.", "Please record a voice message first."

    if _is_silent(audio_path):
        return (
            "Awaaz nahi aayi.",
            "Microphone check karein:\n"
            "1. Browser mein mic permission allow hai? (address bar ka lock icon)\n"
            "2. Windows Settings > Sound > Input mein sahi microphone select hai?\n"
            "3. Input volume 80%+ pe set karein.\n"
            "Phir dobara try karein.",
        )

    # Amplify the audio before transcription to handle quiet microphones
    amplified_path = _amplify_wav(audio_path, gain=6.0)
    amplified_is_temp = amplified_path != audio_path

    try:
        progress(0.2, desc="Transcribing audio...")
        transcript = transcribe_audio(amplified_path, language)
    finally:
        if amplified_is_temp:
            try:
                os.unlink(amplified_path)
            except Exception:
                pass

    if transcript is None:
        return TRANSCRIPTION_FALLBACK, RESPONSE_FALLBACK

    if not transcript.strip():
        return "Koi awaaz sunai nahi di.", "Please thori clear awaaz mein dobara bolein."

    progress(0.7, desc="Generating reply...")
    response = call_model(transcript, tone="Friendly")
    return transcript, response
