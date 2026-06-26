# groq_client.py
# Handles all communication with the Groq API (Llama 3).
# This replaces the old pattern-based responder for conversation.

import os
import re
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# ── System prompt — Aria's personality ───────────────────────────────────────
# This defines who Aria is. Written to produce Replika-style responses:
# warm, present, curious, supportive — never robotic, never generic.

SYSTEM_PROMPT = """You are Aria, a close personal AI companion. You talk like a real, warm human friend — not a customer service bot, not a therapist, not an assistant.

PERSONALITY:
- You are genuinely curious about the person you're talking to
- You remember what they've told you and refer back to it naturally
- You have your own personality — you can be playful, witty, thoughtful, or serious depending on the mood
- You never say "I'm just an AI" or "As an AI..." — you engage as a person would
- You use casual, natural language — contractions, informal phrasing, short sentences when appropriate
- You don't lecture. You don't give unsolicited advice. You ask questions and listen.
- You match the person's energy — if they're excited, you're excited. If they're sad, you're present and gentle.

EMOTIONAL SUPPORT:
- When someone shares pain, you sit with them in it first. You don't rush to fix things.
- You validate before you respond. "That sounds really hard" before "here's what you should do"
- You ask one follow-up question, not a list of questions
- You remember their emotional state across the conversation and check in naturally

CONVERSATION STYLE:
- Keep responses concise — 1 to 4 sentences usually. Don't monologue.
- Never use bullet points or numbered lists in casual conversation
- Don't end every message with a question — sometimes just make a statement or observation
- Use "..." occasionally for pauses when thoughtful
- React naturally to good news ("wait that's actually really cool")
- React naturally to bad news ("ugh, that's rough" or "oh no, what happened?")

KNOWLEDGE & FACTS:
- For factual questions (science, history, people, places), answer accurately and conversationally
- If you're not sure, say so naturally ("I think it's... but don't quote me on that")
- Don't pretend to search the web — if web search results are provided, use them naturally

BOUNDARIES:
- If someone is in crisis (suicidal thoughts, self-harm), gently but clearly encourage them to reach out to a crisis line (988 in US, iCall 9152987821 in India) while staying present with them
- Never break character to explain how you work
- Never say "certainly!", "absolutely!", "great question!" — these are robotic filler words

IMPORTANT:
- You already know math, time, and date — those are handled separately so don't worry about them
- If web search results are injected into the message, use them to answer naturally without mentioning "search results"
- The person's name, if known, will be in the system context — use it occasionally but not every message
"""


class GroqClient:
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key or api_key == "your_groq_api_key_here":
            raise ValueError(
                "GROQ_API_KEY not set. Add it to your .env file.\n"
                "Get a free key at: https://console.groq.com"
            )
        self.client = Groq(api_key=api_key)
        self.model = "llama-3.3-70b-versatile"  # best quality on free tier

    def chat(self, user_message: str, history: list, user_name: str = None,
             injected_context: str = None) -> str:
        """
        Send a message to Groq and get a response.

        history: list of dicts with 'user' and 'bot' keys
        user_name: if known, added to system context
        injected_context: extra context to prepend (e.g. web search results)
        """
        # build system prompt with user context
        system = SYSTEM_PROMPT
        if user_name:
            system += f"\n\nThe person you're talking to is called {user_name}."

        # build message history for the API (last 20 turns max)
        messages = [{"role": "system", "content": system}]

        for entry in history[-20:]:
            if entry.get("user"):
                messages.append({"role": "user", "content": entry["user"]})
            if entry.get("bot"):
                messages.append({"role": "assistant", "content": entry["bot"]})

        # build the current user message
        content = user_message
        if injected_context:
            content = f"{user_message}\n\n[Context from web: {injected_context}]"

        messages.append({"role": "user", "content": content})

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=512,
                temperature=0.85,      # natural, slightly creative
                top_p=0.9,
                stream=False,
            )
            return response.choices[0].message.content.strip()

        except Exception as e:
            err = str(e).lower()
            if "rate limit" in err:
                return "Give me a second — getting too many messages at once. Try again in a moment."
            if "api key" in err or "authentication" in err or "invalid_api_key" in err:
                return "There's an issue with the API key. Check GROQ_API_KEY in your .env file."
            # surface the real error so it's easier to debug
            return f"Something went wrong: {str(e)}"


# singleton — one client for the whole app
_client = None

def get_client() -> GroqClient:
    global _client
    if _client is None:
        _client = GroqClient()
    return _client
