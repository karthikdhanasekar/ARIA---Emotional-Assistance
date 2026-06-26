# voice.py
# CLI voice I/O — text-to-speech (pyttsx3) and speech-to-text (SpeechRecognition).
# Gracefully degrades if audio libraries aren't available.

import re
import threading

# ── TTS setup ────────────────────────────────────────────────────────────────

try:
    import pyttsx3
    _tts_engine = pyttsx3.init()

    # find a female-sounding voice
    voices = _tts_engine.getProperty("voices")
    female_voice = None
    for v in voices:
        name = v.name.lower()
        if any(w in name for w in ("zira", "hazel", "female", "woman", "girl", "karen", "victoria", "samantha")):
            female_voice = v.id
            break
    if female_voice:
        _tts_engine.setProperty("voice", female_voice)
    elif voices:
        # try second voice — on Windows the second is usually female
        _tts_engine.setProperty("voice", voices[1].id if len(voices) > 1 else voices[0].id)

    TTS_AVAILABLE = True
except Exception:
    TTS_AVAILABLE = False

# emotion → speech rate/volume mapping for CLI TTS
EMOTION_PROFILES = {
    "sadness":      {"rate": 130, "volume": 0.85},
    "grief":        {"rate": 120, "volume": 0.80},
    "loneliness":   {"rate": 135, "volume": 0.85},
    "anxiety":      {"rate": 165, "volume": 0.95},
    "anger":        {"rate": 170, "volume": 1.00},
    "frustration":  {"rate": 160, "volume": 0.95},
    "happiness":    {"rate": 170, "volume": 1.00},
    "pride":        {"rate": 165, "volume": 1.00},
    "burnout":      {"rate": 125, "volume": 0.80},
    "heartbreak":   {"rate": 128, "volume": 0.83},
    "crisis":       {"rate": 140, "volume": 0.90},
    "neutral":      {"rate": 150, "volume": 1.00},
}

DEFAULT_PROFILE = {"rate": 150, "volume": 1.00}


def strip_markdown(text: str) -> str:
    """Remove markdown formatting before speaking."""
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'__(.+?)__', r'\1', text)
    text = re.sub(r'\*(.+?)\*', r'\1', text)
    text = re.sub(r'#\w+', '', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def speak(text: str, emotion: str = None, blocking: bool = False):
    """
    Speak text aloud using TTS. Non-blocking by default.
    emotion: maps to a voice profile for expressive speech.
    """
    if not TTS_AVAILABLE:
        return

    clean = strip_markdown(text)
    if not clean:
        return

    profile = EMOTION_PROFILES.get(emotion or "neutral", DEFAULT_PROFILE)

    def _speak():
        try:
            _tts_engine.setProperty("rate", profile["rate"])
            _tts_engine.setProperty("volume", profile["volume"])
            _tts_engine.say(clean)
            _tts_engine.runAndWait()
        except Exception:
            pass

    if blocking:
        _speak()
    else:
        t = threading.Thread(target=_speak, daemon=True)
        t.start()


def stop_speaking():
    """Interrupt current speech."""
    if TTS_AVAILABLE:
        try:
            _tts_engine.stop()
        except Exception:
            pass


# ── STT setup ─────────────────────────────────────────────────────────────────

try:
    import speech_recognition as sr
    _recognizer = sr.Recognizer()
    _recognizer.energy_threshold = 300
    _recognizer.dynamic_energy_threshold = True
    STT_AVAILABLE = True
except Exception:
    STT_AVAILABLE = False


def listen(timeout: int = 8, phrase_limit: int = 15) -> str:
    """
    Listen via microphone and return transcribed text.
    Returns empty string if nothing captured or on error.
    """
    if not STT_AVAILABLE:
        print("  [voice input not available — SpeechRecognition/PyAudio not installed]")
        return ""

    import speech_recognition as sr
    print("  🎤 Listening... (speak now)", flush=True)
    try:
        with sr.Microphone() as source:
            _recognizer.adjust_for_ambient_noise(source, duration=0.4)
            audio = _recognizer.listen(source, timeout=timeout, phrase_time_limit=phrase_limit)
        text = _recognizer.recognize_google(audio)
        print(f"  ✓ Heard: {text}", flush=True)
        return text
    except sr.WaitTimeoutError:
        print("  (no speech detected)", flush=True)
        return ""
    except sr.UnknownValueError:
        print("  (couldn't understand — please try again)", flush=True)
        return ""
    except sr.RequestError as e:
        print(f"  (speech service error: {e})", flush=True)
        return ""
    except Exception as e:
        print(f"  (voice error: {e})", flush=True)
        return ""
