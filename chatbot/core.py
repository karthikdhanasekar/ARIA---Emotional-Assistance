# core.py
# Main chatbot class.
# Groq (Llama 3) handles all conversation and understanding.
# Local modules handle math, time/date, weather search, and crisis detection.

import re
import random

from chatbot.brain.groq_client import get_client
from chatbot.brain.calculator import handle_math, handle_time_date
from chatbot.brain.searcher import search_and_answer
from chatbot.brain.emotion_engine import detect_emotion, extract_name, should_checkin, get_checkin


# Patterns for things we handle locally (fast, no API call needed)
MATH_RE = re.compile(r'(\d+\.?\d*\s*[\+\-\*\/\^%]\s*\d+\.?\d*|\d+\.?\d*\s*%\s*of\s*\d+)', re.IGNORECASE)
SQRT_RE = re.compile(r'\b(sqrt|square root)\b', re.IGNORECASE)
FACTORIAL_RE = re.compile(r'\bfactorial\b', re.IGNORECASE)

TIME_RE = re.compile(
    r"\b(what time is it|what's the time|current time|time right now)\b", re.IGNORECASE
)
DATE_RE = re.compile(
    r"\b(what day is (it|today)|what's today's date|current date|what is the date|today's date|what year is it|what month is it)\b",
    re.IGNORECASE
)

WEATHER_RE = re.compile(
    r"\b(weather|temperature|forecast|is it (raining|sunny|hot|cold|cloudy)|how's the weather|will it rain|going to rain)\b",
    re.IGNORECASE
)

CRISIS_RE = re.compile(
    r"\b(want to die|want to (hurt|kill) myself|don't want to (be here|live|exist)|end (my life|it all)|suicidal|no reason to live|better off (dead|without me))\b",
    re.IGNORECASE
)

CRISIS_RESPONSE = (
    "Hey — I'm really glad you told me that, and I'm not going to brush past it. "
    "Please reach out to a crisis line right now. In India: iCall at 9152987821. "
    "In the US: call or text 988. You matter, and there are people trained to help "
    "in this exact moment. Are you safe right now?"
)

SEARCH_RE = re.compile(
    r'\b(search for|look up|what is the latest|news about|current news|google)\b',
    re.IGNORECASE
)


class ChatBot:

    def __init__(self, name: str = "Aria"):
        self.name = name
        self.conversation_history = []  # [{user, bot, emotion}]
        self.user_name = None
        self.current_mood = None
        self._groq = None   # lazy init

    @property
    def groq(self):
        if self._groq is None:
            self._groq = get_client()
        return self._groq

    def respond(self, user_input: str) -> str:
        if not user_input or not user_input.strip():
            return "You didn't type anything."

        raw = user_input.strip()

        # pick up name from short explicit introductions only
        if len(raw.split()) <= 7:
            name = extract_name(raw)
            if name and not self.user_name:
                self.user_name = name
                # let Groq handle the greeting naturally
                intro_msg = f"The user just told me their name is {name}. Greet them warmly."
                response = self.groq.chat(intro_msg, [], user_name=self.user_name)
                self._store(raw, response, None)
                return response

        # detect emotion for dashboard (runs regardless of response path)
        emotion = detect_emotion(raw)
        if emotion:
            self.current_mood = emotion

        # ── Local fast-path handlers ─────────────────────────────────────────

        # crisis — never send to LLM alone
        if CRISIS_RE.search(raw):
            self._store(raw, CRISIS_RESPONSE, "crisis")
            return CRISIS_RESPONSE

        # math
        if MATH_RE.search(raw) or SQRT_RE.search(raw) or FACTORIAL_RE.search(raw):
            from chatbot.brain.preprocessor import preprocess
            processed = preprocess(raw)
            result = handle_math(processed["cleaned"])
            self._store(raw, result, emotion)
            return result

        # time
        if TIME_RE.search(raw):
            result = handle_time_date(raw)
            self._store(raw, result, emotion)
            return result

        # date
        if DATE_RE.search(raw):
            result = handle_time_date(raw)
            self._store(raw, result, emotion)
            return result

        # weather — search then inject into Groq for natural answer
        if WEATHER_RE.search(raw):
            city_match = re.search(
                r'\b(?:in|at|for)\s+([A-Za-z][A-Za-z\s]{1,25}?)(?:\s*\?|$|\.|\,)',
                raw, re.IGNORECASE
            )
            query = f"weather in {city_match.group(1).strip()} today" if city_match else "current weather"
            search_context = search_and_answer(query)
            response = self.groq.chat(raw, self.conversation_history,
                                      user_name=self.user_name,
                                      injected_context=search_context)
            self._store(raw, response, emotion)
            return response

        # explicit search request — search and inject
        if SEARCH_RE.search(raw):
            from chatbot.brain.preprocessor import preprocess
            from chatbot.brain.searcher import extract_search_query
            processed = preprocess(raw)
            query = extract_search_query(processed)
            search_context = search_and_answer(query)
            response = self.groq.chat(raw, self.conversation_history,
                                      user_name=self.user_name,
                                      injected_context=search_context)
            self._store(raw, response, emotion)
            return response

        # ── Groq handles everything else ─────────────────────────────────────
        response = self.groq.chat(
            raw,
            self.conversation_history,
            user_name=self.user_name,
        )

        self._store(raw, response, emotion)
        return response

    def _store(self, user: str, bot: str, emotion):
        self.conversation_history.append({
            "user": user,
            "bot": bot,
            "emotion": emotion,
            "intent": "groq",   # kept for dashboard compatibility
        })

    def get_history(self) -> list:
        return self.conversation_history

    def clear_history(self):
        self.conversation_history = []
        self.current_mood = None
        return "Done. Fresh start."

    def get_context_summary(self) -> str:
        if not self.conversation_history:
            return "No conversation yet."
        moods = [e["emotion"] for e in self.conversation_history if e.get("emotion")]
        return f"{len(self.conversation_history)} messages. Recent moods: {', '.join(moods[-3:])}" if moods else f"{len(self.conversation_history)} messages."
