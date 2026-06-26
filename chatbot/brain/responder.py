# responder.py
# Generates conversational responses with context awareness and varied phrasing.

import random
import datetime


RESPONSES = {
    "greeting": [
        "Hey! What's on your mind?",
        "Hi there. What can I help with?",
        "Hello! Good to hear from you. What's up?",
        "Hey. What do you want to talk about?",
        "Hi! What can I do for you?",
        "Hey there. What's going on?",
        "Hello! What brings you here today?",
        "Hey, good to see you. What's up?",
    ],
    "farewell": [
        "Take care. Come back anytime.",
        "Bye. Talk later.",
        "See you. Don't be a stranger.",
        "Later. Hope I was useful.",
        "Goodbye. Stay safe.",
        "Alright, bye. It was good chatting.",
        "See ya. Feel free to come back whenever.",
        "Bye for now. Take care of yourself.",
    ],
    "thanks": [
        "No problem.",
        "Happy to help. Anything else?",
        "Anytime.",
        "Glad I could help.",
        "Of course. What else do you need?",
        "Don't mention it.",
        "Sure thing. Ask me anything else if you need.",
        "Glad that was useful.",
    ],
    "about_bot": [
        "I'm Aria — a chatbot built from scratch in Python. No external AI APIs, no cloud. I use pattern matching, web search, and a bit of logic to hold a conversation and answer questions.",
        "Just a Python chatbot. I can chat, answer questions, do math, tell you the time, search the web for factual stuff. Pretty capable for something with no paid APIs.",
        "I'm Aria. Built entirely locally — no OpenAI, no cloud. I understand what you type, handle conversation, and look things up online when I need to.",
        "A self-built chatbot running entirely on your machine. I handle conversation, calculations, web search, and more. What did you want to know specifically?",
    ],
    "mood_check": [
        "Doing well, thanks. What about you?",
        "Good, thanks for asking. You doing alright?",
        "All good here. What's up with you?",
        "I'm a bot so I can't really have a bad day — but I'm ready to help. You?",
        "Running great. What can I do for you today?",
        "Pretty good! What about yourself?",
    ],
    "help": [
        (
            "Here's what I can do:\n\n"
            "- **Chat** — normal conversation, greetings, small talk\n"
            "- **Search** — ask 'what is X' or 'who is Y' and I'll look it up online\n"
            "- **Math** — 'what is 25 * 4' or 'sqrt of 144' or '15% of 80'\n"
            "- **Date & Time** — 'what time is it' or 'what day is today'\n"
            "- **Jokes** — just ask for one\n"
            "- **Facts** — ask for a fun fact\n\n"
            "Just type naturally. I'll figure out what you need."
        ),
        (
            "Things you can ask me:\n\n"
            "- Factual questions — I'll search the web and summarize\n"
            "- Math problems — calculations, percentages, square roots\n"
            "- Current time and date\n"
            "- Jokes and random facts\n"
            "- General conversation\n\n"
            "What do you want to start with?"
        ),
    ],
    "joke": [
        "Why don't scientists trust atoms? Because they make up everything.",
        "I told my computer I needed a break. Now it won't stop sending me Kit-Kat ads.",
        "Why do programmers prefer dark mode? Because light attracts bugs.",
        "How do you comfort a JavaScript developer? Tell them it's undefined behavior — not their fault.",
        "Why was the math book sad? Too many problems.",
        "I asked my dog what 2 minus 2 is. He said nothing.",
        "Parallel lines have so much in common. It's a shame they'll never meet.",
        "Why do Java developers wear glasses? Because they don't C#.",
        "A SQL query walks into a bar and asks two tables: 'Can I join you?'",
        "What do you call a fake noodle? An impasta.",
        "Why did the programmer quit his job? He didn't get arrays.",
        "There are 10 types of people in the world — those who understand binary and those who don't.",
        "Why is 6 afraid of 7? Because 7 8 9.",
        "I tried to come up with a joke about infinity. Couldn't find an end to it.",
        "A byte walks into a bar looking pale. Bartender asks: 'What's wrong?' Byte says: 'I lost my bit.'",
    ],
    "fact": [
        "Honey never spoils. Archaeologists found 3,000-year-old honey in Egyptian tombs that was still edible.",
        "Octopuses have three hearts, blue blood, and can taste things through their suckers.",
        "A day on Venus is longer than a year on Venus. It rotates that slowly.",
        "The Eiffel Tower grows about 15cm taller in summer due to thermal expansion.",
        "Bananas are slightly radioactive because of their potassium content. Still completely safe though.",
        "There are more possible chess games than atoms in the observable universe.",
        "Cleopatra lived closer in time to the Moon landing than to the construction of the Great Pyramid.",
        "The average person walks around 100,000 miles in a lifetime — about four trips around Earth.",
        "Sharks have existed for roughly 450 million years. Trees only about 350 million. Sharks are older.",
        "The word 'nerd' was first used by Dr. Seuss in 'If I Ran the Zoo' in 1950.",
        "A group of flamingos is called a flamboyance.",
        "The shortest war in history lasted 38 to 45 minutes — between Britain and Zanzibar in 1896.",
        "Crows can recognize individual human faces and remember them for years.",
        "The human brain uses about 20% of the body's total energy despite being only 2% of its weight.",
        "Wombat droppings are cube-shaped. They're the only animal known to produce cubic feces.",
    ],
    "sentiment_positive": [
        "That's great to hear! What else is on your mind?",
        "Glad things are going well. What can I help with?",
        "Nice! What do you want to talk about?",
        "Good to hear you're doing well. What's up?",
        "That's awesome. Anything I can help with?",
    ],
    "sentiment_negative": [
        "Sorry to hear that. Want to talk about it, or should I find something to cheer you up?",
        "That sounds rough. What's going on?",
        "I hear you. Sometimes things are just tough. Anything I can help with?",
        "Sorry you're feeling that way. Want a joke to lighten the mood, or something else?",
        "That sucks. Is there anything I can do to help?",
    ],
    "compliment_bot": [
        "Thanks, appreciate it.",
        "Glad I'm being useful.",
        "That means a lot, coming from a human.",
        "Thanks! I'm trying my best.",
        "Good to know. What else can I help with?",
    ],
    "insult_bot": [
        "Fair enough. I'm still learning. What did you actually want help with?",
        "Ouch. I'm doing my best here. What can I help you with?",
        "Not gonna argue with that. What do you need?",
        "Tough crowd. What can I do for you?",
        "I'll take that as motivation to improve. What did you want to know?",
    ],
    "weather": [
        "I don't have access to live weather data right now, but I can search for a weather forecast for you. Just tell me your city — like 'weather in Mumbai' — and I'll look it up.",
        "I can't pull live weather directly, but I can search for it. Try asking 'weather in [your city]' and I'll search that for you.",
    ],
    "followup": [
        "Could you give me a bit more context? What specifically are you asking about?",
        "I need a little more to go on. What did you want to know more about?",
        "Can you be a bit more specific? I want to make sure I'm answering the right thing.",
    ],
    "unknown": [
        "Not sure what you mean. Try rephrasing?",
        "Didn't quite get that. Type 'help' to see what I can do.",
        "I'm not following. Could you say that differently?",
        "That one went over my head. Try asking something like 'what is gravity?' or just say hi.",
        "Hmm, not sure how to answer that one. Try rephrasing.",
        "I didn't catch that. Could you try again?",
    ],
}

# context-aware follow-up lines to add flavor
FOLLOWUP_LINES = [
    "Anything else you want to know about that?",
    "Want me to dig deeper into any of that?",
    "Let me know if you want more detail.",
    "Anything else on your mind?",
]


def get_time_greeting() -> str:
    hour = datetime.datetime.now().hour
    if 5 <= hour < 12:
        return "Good morning."
    elif 12 <= hour < 17:
        return "Good afternoon."
    elif 17 <= hour < 21:
        return "Good evening."
    else:
        return "Up late?"


def generate_response(intent: str, processed: dict, history: list = None) -> str:
    history = history or []
    pool = RESPONSES.get(intent, RESPONSES["unknown"])
    response = random.choice(pool)

    # time-aware greeting prefix (occasionally)
    if intent == "greeting" and random.random() < 0.3:
        response = f"{get_time_greeting()} {response}"

    # if previous exchange was a search, offer to dig deeper (occasionally)
    if intent in ("thanks", "sentiment_positive") and history:
        last = history[-1] if history else {}
        if last.get("intent") == "search" and random.random() < 0.4:
            response += f" {random.choice(FOLLOWUP_LINES)}"

    return response
