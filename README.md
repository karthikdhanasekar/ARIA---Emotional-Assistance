# ARIA - Emotional Assistance

I built this project because I wanted a chatbot that actually feels like talking to someone, not a FAQ bot that spits out canned responses. Aria uses Llama 3.3 70B through Groq's API, so the conversations are genuinely good. She remembers what you said earlier, picks up on how you're feeling, and responds differently depending on your emotional state. It's not a gimmick — the emotion detection runs on every single message and feeds into everything from the response tone to the voice pitch.

Built from scratch by Karthik DB.

---

## What Aria actually does

The short version: she talks to you like a person, figures out what you're feeling, and adapts.

- Conversations are powered by Llama 3.3 70B — full context window, remembers the last 20 messages, no "I don't have memory of previous conversations" nonsense
- Detects 15 emotional states (sadness, anxiety, anger, loneliness, burnout, heartbreak, etc.) and responds with actual empathy instead of generic phrases
- Speaks every response out loud using the browser's speech synthesis, and the voice tone changes based on your emotion — slower and softer when you're sad, a bit brighter when you're doing well
- You can talk to her with the mic button instead of typing
- There's a live dashboard at `/dashboard` that shows your emotional state across the whole conversation — score bars, a radar chart, a mood timeline, and personalised suggestions. It refreshes every 8 seconds so you can watch it change as you talk
- Math, time, and date questions are handled locally in Python instantly — no API call wasted on "what's 15% of 340"
- For factual stuff, she searches DuckDuckGo, grabs the top results, and uses them as context so the answer doesn't sound like it came from a search engine
- Crisis detection is built in — if someone says something that signals self-harm or suicidal ideation, it bypasses the LLM entirely and responds with crisis hotline numbers and a carefully written message

You can run it in the browser or in the terminal. Both have voice support.

---

## Stack

- **Python 3.11** — everything runs here
- **Groq API + Llama 3.3 70B** — the brain behind the conversation
- **Flask** — web server, session management, API routes
- **Web Speech API** — voice input and output in the browser (Chrome/Edge only)
- **pyttsx3 + SpeechRecognition** — voice for the CLI
- **Vanilla JS + HTML Canvas** — frontend and the radar chart on the dashboard, no external libraries
- **urllib** — DuckDuckGo scraping, no third-party search SDK needed
- **python-dotenv** — keeps the API key out of the code

---

## Getting it running

You'll need Python 3.11 (or at least 3.7) and a Groq API key. The free tier works fine.

```bash
# set up a virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # mac/Linux

# install dependencies
pip install -r requirements.txt
```

Then create a `.env` file in the root folder and put your key in it:

```
GROQ_API_KEY=your_key_here
```

Get a free key at https://console.groq.com — takes about 30 seconds.

**Run the web UI:**

```bash
python web/app.py
```

Go to `http://localhost:5000` in Chrome or Edge. Open `http://localhost:5000/dashboard` in a second tab to watch the emotion dashboard while you chat.

**Run in the terminal:**

```bash
python cli.py
```

Type and hit Enter. `history` shows the conversation log, `clear` resets it, `quit` or `exit` to stop.

---

## How the code is laid out

```
ARIA - Emotional Assistance/
│
├── chatbot/
│   ├── core.py                   the main ChatBot class, decides where each message goes
│   └── brain/
│       ├── groq_client.py        talks to the Groq API, manages the system prompt and history
│       ├── emotion_engine.py     detects emotions from text using regex patterns (15 categories)
│       ├── emotion_tracker.py    aggregates emotion signals into scores for the dashboard
│       ├── intent_classifier.py  figures out what kind of message this is (20+ intents)
│       ├── calculator.py         handles math, time, and date locally without hitting the API
│       ├── preprocessor.py       cleans and normalises text before processing
│       ├── searcher.py           scrapes DuckDuckGo and formats the results
│       ├── responder.py          fallback responses for non-LLM intents
│       └── voice.py              CLI text-to-speech and speech-to-text
│
├── web/
│   ├── app.py                    Flask routes and session handling
│   ├── templates/
│   │   ├── index.html            the chat UI
│   │   └── dashboard.html        the emotional health dashboard
│   └── static/
│       ├── style.css             dark theme and layout
│       ├── chat.js               chat logic, voice I/O, emotion-based speech
│       ├── dashboard.css         dashboard styles
│       └── dashboard.js          fetches dashboard data and draws the radar chart on Canvas
│
├── cli.py                        terminal interface
├── .env                          your API key goes here, not committed to git
├── .gitignore
├── requirements.txt
└── README.md
```

---

## A few things worth knowing

- Voice only works in Chrome or Edge. Firefox doesn't support the Web Speech API, so the mic and speech output just won't work there.
- The Groq free tier has rate limits but they're pretty generous for normal use. If you hit a limit it'll just error out and you can retry.
- The DuckDuckGo scraper parses their HTML directly. If they change their page structure, search results might break — it's happened before and the fix is usually just updating the regex.
- Session memory resets when you close the tab. Nothing is stored on disk right now — that's on the future scope list.
- Each browser tab gets its own separate bot instance, so multiple people can use it at the same time without their conversations mixing.

---

*Karthik DB*
