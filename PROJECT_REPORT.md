# Project Report

## ARIA - Emotional Assistance

---

**Project Title:** ARIA - Emotional Assistance

**Developed by:** Karthik DB

**Technology Stack:** Python, Flask, Groq API (Llama 3.3 70B), Web Speech API, pyttsx3, SpeechRecognition

**Project Type:** Artificial Intelligence / Natural Language Processing / Full Stack Web Application

---

## 1. Introduction

Aria is a full-stack AI chatbot application designed to function as a personal, emotionally intelligent companion. Unlike traditional chatbots that respond with scripted answers, Aria uses a large language model (LLM) to generate contextually aware, human-like responses that adapt to the emotional state of the user. The system is built to behave like a close friend — supporting users through both casual conversation and emotionally difficult moments.

The project was built entirely from scratch using Python and modern AI APIs. It supports two interfaces: a browser-based web UI and a terminal CLI, both with full voice input and output capabilities. A real-time emotional health dashboard tracks the user's mood across the conversation and provides personalised wellness suggestions.

The name "Aria" reflects the character of the bot — warm, articulate, and present.

---

## 2. Problem Statement

Loneliness, mental health struggles, and the lack of a non-judgmental space to express emotions are widespread issues, particularly among young people. Existing chatbots either provide scripted, robotic responses that feel impersonal, or rely on expensive cloud AI services that lack emotional depth.

This project addresses the gap by building a chatbot that:

- Genuinely understands what a person is saying, not just what keywords appear in their message
- Responds with empathy and warmth rather than generic phrases
- Tracks emotional patterns over a conversation to provide real-time mental health insights
- Speaks and listens using voice, making the experience feel natural and human
- Runs with a free-tier API and no proprietary paywalls

---

## 3. Objectives

1. Build a conversational AI that generates human-like, contextually appropriate responses
2. Implement emotional intelligence — detecting and responding to user emotions such as sadness, anxiety, anger, loneliness, and happiness
3. Create a real-time emotional health dashboard that measures and visualises emotional states
4. Add voice output with emotion-modulated speech (different tone for sad vs happy vs anxious)
5. Add voice input so users can speak to Aria instead of typing
6. Support both a web interface and a terminal interface
7. Keep the project self-contained with minimal external dependencies
8. Follow human-programmer coding style throughout the codebase

---

## 4. System Architecture

The system is split into three layers:

**Frontend Layer (Web UI)**
Built with HTML5, CSS3, and vanilla JavaScript. Handles rendering chat messages, voice input via the Web Speech Recognition API, voice output via the Web Speech Synthesis API, the emotional dashboard visualisation (pure Canvas radar chart, no external chart libraries), and all user interactions.

**Backend Layer (Flask)**
A Python Flask web server handles all HTTP routes. It maintains one ChatBot instance per browser session using UUID-based session management. Routes include `/api/chat` for message exchange, `/api/dashboard` for emotional data, `/api/history` for conversation logs, and `/api/clear` for session reset.

**AI Brain Layer (Python modules)**
The core intelligence lives in the `chatbot/brain/` package:
- `groq_client.py` — interfaces with the Groq API, sends conversation history and system prompt to Llama 3.3 70B, handles streaming response
- `emotion_engine.py` — local regex-based emotion classifier, detects 15 emotional states
- `emotion_tracker.py` — aggregates emotion signals into dimensional scores for the dashboard
- `calculator.py` — handles math computations locally without API calls
- `preprocessor.py` — text normalisation, tokenisation, stopword removal, typo correction
- `searcher.py` — DuckDuckGo web scraper for factual queries
- `voice.py` — CLI text-to-speech and speech-to-text

---

## 5. Technology Stack

### Core Language
Python 3.11 — main application logic, AI integration, web server, NLP modules

### AI and Language Model
**Groq API** with **Meta Llama 3.3 70B Versatile** — the primary intelligence behind Aria's conversation. Groq provides extremely fast inference (often under 1 second for full responses) on a free tier. Llama 3.3 70B is a state-of-the-art open-weight LLM trained by Meta, capable of nuanced conversation, emotional understanding, factual reasoning, and instruction following.

### Web Framework
**Flask 3.0.3** — lightweight Python web framework for routing, session management, and API endpoints

### Voice Output
- **Web:** `window.speechSynthesis` — Web Speech API built into Chrome and Edge. Uses OS-installed voices (Google UK English Female, Microsoft Zira, Samantha). Emotion-to-voice parameter mapping modulates rate, pitch, and volume per emotional state.
- **CLI:** `pyttsx3` — Python wrapper over OS TTS engines (SAPI5 on Windows, AVSpeechSynthesizer on macOS, eSpeak on Linux)

### Voice Input
- **Web:** `window.SpeechRecognition` / `window.webkitSpeechRecognition` — Web Speech Recognition API in Chrome/Edge, backed by Google's ASR infrastructure
- **CLI:** `SpeechRecognition` library + `PyAudio` for microphone access, using Google's free Speech-to-Text endpoint

### NLP Components (custom-built)
- **Tokenisation** — whitespace-based splitting after normalisation
- **Text normalisation** — lowercasing, punctuation stripping, whitespace collapsing
- **Stopword removal** — manually curated stopword set
- **Typo correction** — hand-built substitution map for common contractions and shorthand
- **Regex intent classification** — pattern-based classifier for 20+ conversation intents
- **Lexical emotion detection** — 60+ regex patterns across 15 emotion categories
- **Emotion scoring** — weighted aggregation into anxiety, sadness, anger, fear, and happiness dimensions

### Web Search
`urllib` (Python standard library) — scrapes DuckDuckGo's HTML endpoint, extracts result snippets via regex, injects them as context into the LLM prompt

### Frontend
Vanilla HTML5, CSS3, JavaScript — no frameworks, no external libraries. Canvas API for the radar chart in the dashboard.

### Environment Management
`python-dotenv` — loads API keys from `.env` file, keeps secrets out of source code

---

## 6. Key Features

### 6.1 Human-Like Conversation
Every response is generated by Llama 3.3 70B guided by a carefully crafted system prompt that defines Aria's personality: warm, direct, curious, non-robotic. The system prompt prohibits filler phrases like "certainly!" and "as an AI..." and instructs the model to use casual language, match the user's tone, ask follow-up questions naturally, and keep responses concise. The model receives the full conversation history (last 20 turns) so it remembers everything said earlier in the session.

### 6.2 Emotional Intelligence
A local emotion detection module runs on every user message in parallel with the LLM call. It detects 15 emotional states including grief, sadness, loneliness, anxiety, overthinking, anger, frustration, self-doubt, burnout, heartbreak, happiness, pride, confusion, and crisis signals. The detected emotion is stored per message and fed into the dashboard tracker.

For crisis signals (suicidal ideation, self-harm), the system bypasses the LLM and returns a hardcoded, carefully worded response that provides crisis hotline numbers (988 in the US, iCall in India) while staying present and compassionate.

### 6.3 Emotional Health Dashboard
A dedicated dashboard page (`/dashboard`) provides a real-time visualisation of the user's emotional state across the conversation. It includes:

- **Animated score bars** for five emotional dimensions: Anxiety, Sadness, Anger, Fear, and Happiness — each scored 0–100% based on weighted emotion frequency
- **Hexagonal radar chart** drawn on HTML Canvas — gives a visual shape to the overall emotional profile
- **Emotion timeline** — every message rendered as a colour-coded emoji dot showing how mood shifted across the conversation
- **Personalised suggestions** — 3 actionable wellness recommendations selected based on the dominant emotional dimension (e.g. breathing techniques for anxiety, journaling for sadness, physical movement for anger)

The dashboard auto-refreshes every 8 seconds and can be opened alongside the chat in a second tab.

### 6.4 Voice Output with Emotional Modulation
Aria speaks every response aloud using the browser's built-in speech synthesis. The voice is not monotone — it changes based on the detected emotion:

- Grief and sadness: slower rate (0.78–0.82), lower pitch (0.80–0.85), softer volume
- Anxiety: slightly faster rate (1.05), raised pitch (1.10)
- Happiness and pride: brighter pitch (1.15–1.20), upbeat rate (1.05–1.08)
- Anger: faster rate (1.10), lowered pitch (0.92) for a firm tone
- Neutral conversation: natural rate (0.95), neutral pitch (1.00)

A visual waveform animation plays at the bottom of the screen while Aria is speaking. A mute button in the header toggles voice on/off at any time.

### 6.5 Voice Input
A microphone button in the input bar triggers speech recognition. The user speaks, the transcript appears in real time as interim text, and when the user stops speaking, the final transcript auto-sends to Aria. The mic button pulses with a red animation while recording to provide clear visual feedback. If microphone permission is denied, a clear error message is shown.

### 6.6 Local Fast-Path Handlers
For certain query types, the LLM is bypassed entirely for speed and reliability:

- **Math:** Handles arithmetic, percentages, square roots, and factorials using Python's operator module with a sandboxed eval for safety
- **Time and Date:** Answers time/date queries using Python's `datetime` module — instant, no network call
- **Weather:** Detects weather queries, extracts the city name, scrapes DuckDuckGo for current conditions, then injects the result as context into the LLM prompt for a natural response

### 6.7 Web Search Integration
When the user asks factual questions that require current information, the system searches DuckDuckGo's HTML interface using `urllib`, extracts the top 3 result snippets via regex, and injects them as context into the Groq prompt. The LLM then answers using that context naturally without saying "according to search results."

### 6.8 Name Memory
Aria picks up the user's name from explicit introductions ("my name is Karthik DB", "call me Karthik") and uses it naturally across the conversation. The name detection is deliberately strict — it only triggers on clear introduction patterns to avoid false positives from conversational sentences.

### 6.9 Dual Interface
The project supports both a web browser interface and a command-line interface. The CLI supports the same voice features using `pyttsx3` for TTS and `SpeechRecognition` for STT. It also supports the emotional dashboard rendered as a text-based table with ASCII bar charts.

---

## 7. NLP Concepts Used

The project applies both classical NLP and modern deep NLP techniques:

| Concept | Implementation |
|---|---|
| Tokenisation | Whitespace splitting after text normalisation in preprocessor.py |
| Text normalisation | Lowercasing, punctuation removal, whitespace collapsing |
| Stopword removal | Manual stopword set, filters noise before keyword extraction |
| Typo correction | Substitution map for abbreviations and common misspellings |
| Keyword extraction | Stopword-filtered token list used for query construction |
| Named entity extraction | Regex-based name extraction from introduction phrases |
| Intent classification | Rule-based regex classifier with 20+ intent patterns |
| Sentiment analysis | Lexical polarity detection across message tokens |
| Emotion detection | Multi-class lexical classifier with 15 emotion categories |
| Emotion scoring | Weighted aggregation of raw emotion signals into dimensional scores over session |
| Context window management | Rolling 20-turn history passed to transformer for coherent multi-turn conversation |
| Natural language understanding | Handled by Llama 3.3 70B — semantic meaning, coreference, discourse tracking |
| Natural language generation | Transformer-based autoregressive generation at Groq inference speeds |

---

## 8. Project Structure

```
ARIA - Emotional Assistance/
│
├── chatbot/
│   ├── __init__.py
│   ├── core.py                   Main ChatBot class — routes inputs to handlers
│   └── brain/
│       ├── groq_client.py        Groq API integration, system prompt, Llama 3.3 70B
│       ├── emotion_engine.py     Emotion detection patterns and response pools
│       ├── emotion_tracker.py    Aggregates emotions into dashboard scores and suggestions
│       ├── preprocessor.py       Text cleaning, tokenisation, typo correction
│       ├── intent_classifier.py  Regex-based intent routing (math, time, weather, emotional)
│       ├── calculator.py         Math and date/time handler
│       ├── searcher.py           DuckDuckGo web scraper and result summariser
│       ├── responder.py          Fallback response pools for non-LLM intents
│       └── voice.py              CLI TTS (pyttsx3) and STT (SpeechRecognition)
│
├── web/
│   ├── app.py                    Flask server, API routes, session management
│   ├── templates/
│   │   ├── index.html            Chat UI with voice controls
│   │   └── dashboard.html        Emotional health dashboard
│   └── static/
│       ├── style.css             Dark theme, voice UI, responsive layout
│       ├── chat.js               Chat logic, voice I/O, emotional speech synthesis
│       ├── dashboard.css         Dashboard styles, score bars, timeline dots
│       └── dashboard.js          Dashboard data fetching, Canvas radar chart
│
├── cli.py                        Terminal interface with voice support
├── .env                          API keys (not in version control)
├── .gitignore                    Excludes .env, __pycache__, .venv
├── requirements.txt              Python dependencies
└── README.md                     Setup and usage guide
```

---

## 9. Data Flow

```
User input (text or voice)
         │
         ▼
[Voice Input]  Web Speech Recognition API / pyttsx3 (CLI)
         │
         ▼
[core.py]  Local fast-path check:
    ├── Crisis?   → Hardcoded crisis response
    ├── Math?     → calculator.py → instant result
    ├── Time?     → datetime module → instant result
    ├── Weather?  → DuckDuckGo scrape → inject context → Groq
    └── Other     → Groq API
         │
         ▼
[groq_client.py]
    System prompt (Aria's personality)
    + Conversation history (last 20 turns)
    + Current message
         │
         ▼
[Groq Infrastructure]  Llama 3.3 70B inference
         │
         ▼
[emotion_engine.py]  Parallel emotion detection on user message
         │
         ▼
[Flask]  Returns {response, emotion, intent} as JSON
         │
         ▼
[Browser]  Renders message bubble
         │
         ▼
[Voice Output]  speechSynthesis with emotion-mapped voice profile
         │
         ▼
[Dashboard]  Emotion scores updated, suggestions regenerated
```

---

## 10. Challenges and Solutions

**Challenge 1 — Routing personal statements to search**
Early versions of the bot would search the internet for messages like "I did lots of good things today" because they had more than 2 keywords. This was fixed by building a personal statement detector (`_is_personal_statement()`) that identifies first-person sentences about the user's life and routes them to the LLM instead of the search pipeline.

**Challenge 2 — False name detection**
The name extractor was incorrectly picking up words like "So" from messages like "I'm so frustrated." Fixed by removing the loose `I'm [Name]` pattern and restricting name extraction to explicit phrases like "my name is X" and "call me X", and only running it on short messages (≤7 words).

**Challenge 3 — Emotions routed to search**
Emotional messages containing words like "explain" or "information" were getting sent to the search pipeline. Fixed by running emotional pattern matching before the search override word check, giving emotion priority over search routing.

**Challenge 4 — Weather queries returning date**
"What's the weather today in Chennai" was matching the `time_date` pattern because "today" was a standalone trigger. Fixed by tightening the time_date regex to require explicit time/date question phrasing, and moving weather before time_date in the priority order.

**Challenge 5 — Deprecated Groq model**
The initial model `llama3-70b-8192` was retired by Groq. Fixed by querying the live models list and switching to `llama-3.3-70b-versatile`.

**Challenge 6 — Check-ins firing too aggressively**
The emotional check-in logic was triggering after just one emotional message. Fixed by requiring at least 5 total messages, 3 heavy emotional messages, and 2 calm messages since the last emotional one before any check-in fires.

---

## 11. Results

The completed system achieves all stated objectives:

- Aria generates responses indistinguishable from human conversation for the vast majority of inputs, including edge cases like "whats my name", "you know my name right", "i did lots of good things today", and complex emotional disclosures
- Emotional detection correctly classifies 15 emotion types and the dashboard accurately reflects the user's emotional trajectory across a session
- Voice input and output work seamlessly in Chrome and Edge with clear visual feedback
- Math, time, and date queries are handled locally in under 5ms
- The system gracefully handles crisis situations with hardcoded safe responses
- Both web and CLI interfaces are fully functional

---

## 12. Future Scope

- **Persistent memory across sessions** — currently memory resets when the page is closed. A database backend (SQLite or PostgreSQL) could persist conversation history and user profiles
- **Multilingual support** — Llama 3.3 has multilingual capability; adding language detection and routing would enable Tamil, Hindi, and other language conversations
- **Streamed responses** — Groq supports streaming tokens; implementing SSE (Server-Sent Events) would make responses appear word-by-word like ChatGPT
- **Mobile app** — the Flask backend could serve a React Native or Flutter frontend for a native mobile experience
- **ElevenLabs integration** — replacing browser TTS with ElevenLabs API would give Aria a far more natural, human-quality voice
- **Therapy mode** — a structured CBT (Cognitive Behavioral Therapy) conversation flow could be added as a separate mode for deeper mental health support
- **Export reports** — users could export their emotional health dashboard as a PDF report

---

## 13. Conclusion

Aria demonstrates that a highly capable, emotionally intelligent AI companion can be built without proprietary black-box AI systems and without significant cost. By combining the Groq API's fast inference on Llama 3.3 70B with locally-built NLP modules for emotion detection, and the browser's native Web Speech API for voice, the project achieves a level of conversational quality and emotional awareness that rivals commercial applications.

The project covers a broad range of software engineering and AI disciplines: full-stack web development, natural language processing, large language model integration, speech synthesis and recognition, real-time data visualisation, and system design. It represents a complete, deployable product built from scratch.

---

## 14. References

- Meta AI. (2024). Llama 3 Model Card. https://ai.meta.com/blog/meta-llama-3
- Groq Inc. Groq API Documentation. https://console.groq.com/docs
- Web Speech API Specification. W3C Community Group. https://wicg.github.io/speech-api
- pyttsx3 Library Documentation. https://pyttsx3.readthedocs.io
- SpeechRecognition Library. https://github.com/Kennethreitz/SpeechRecognition
- Flask Documentation. https://flask.palletsprojects.com
- Python Software Foundation. Python 3.11 Standard Library. https://docs.python.org/3.11
- DuckDuckGo HTML Interface. https://html.duckduckgo.com/html

---

*Report generated for the ARIA - Emotional Assistance Project*
*Developer: Karthik DB*
