# preprocessor.py
# Cleans, tokenizes, and extracts meaningful info from raw user input.

import re


STOPWORDS = {
    "a", "an", "the", "is", "it", "in", "on", "at", "to", "for", "of",
    "and", "or", "but", "with", "this", "that", "are", "was", "were",
    "be", "been", "being", "have", "has", "had", "do", "does", "did",
    "will", "would", "could", "should", "may", "might", "shall", "can",
    "i", "me", "my", "we", "our", "you", "your", "he", "she", "they",
    "them", "their", "its", "who", "what", "which", "how", "when", "where",
    "why", "there", "here", "just", "also", "very", "really", "quite",
    "so", "then", "than", "too", "up", "out", "about", "into", "through",
    "am", "not", "no", "yes", "okay", "ok", "now", "got", "get"
}

# common typo corrections
TYPO_MAP = {
    "helo": "hello", "helo": "hello", "hlelo": "hello", "hllo": "hello",
    "heloo": "hello", "hellp": "hello", "hei": "hey", "hai": "hi",
    "whats": "what's", "wats": "what's", "wut": "what", "wat": "what",
    "u": "you", "ur": "your", "r": "are", "b": "be", "c": "see",
    "pls": "please", "plz": "please", "thx": "thanks", "ty": "thanks",
    "bc": "because", "idk": "i don't know", "tbh": "to be honest",
    "imo": "in my opinion", "afaik": "as far as i know",
    "gonna": "going to", "wanna": "want to", "gotta": "got to",
    "kinda": "kind of", "sorta": "sort of", "lol": "laughing",
    "lmao": "laughing", "omg": "oh my god", "wtf": "what the",
    "ngl": "not gonna lie", "tbf": "to be fair",
    "definately": "definitely", "seperate": "separate",
    "occured": "occurred", "recieve": "receive",
    "teh": "the", "adn": "and", "nad": "and",
}


def fix_typos(text: str) -> str:
    words = text.split()
    fixed = []
    for w in words:
        lower = w.lower()
        fixed.append(TYPO_MAP.get(lower, w))
    return " ".join(fixed)


def clean_text(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s'%\+\-\*\/\(\)\.]", " ", text)  # keep math chars
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def tokenize(text: str) -> list:
    return text.split()


def remove_stopwords(tokens: list) -> list:
    return [t for t in tokens if t not in STOPWORDS and len(t) > 1]


def detect_language_style(text: str) -> str:
    # rough style detection: casual vs formal
    casual_markers = ["lol", "lmao", "haha", "omg", "wtf", "ngl", "bruh",
                      "tbh", "imo", "ikr", "fr", "lowkey", "highkey"]
    words = text.lower().split()
    if any(w in casual_markers for w in words):
        return "casual"
    if len(text) > 80 and text[0].isupper():
        return "formal"
    return "neutral"


def preprocess(text: str) -> dict:
    original = text.strip()
    typo_fixed = fix_typos(original)
    cleaned = clean_text(typo_fixed)
    tokens = tokenize(cleaned)
    keywords = remove_stopwords(tokens)
    style = detect_language_style(original)

    return {
        "original": original,
        "typo_fixed": typo_fixed,
        "cleaned": cleaned,
        "tokens": tokens,
        "keywords": keywords,
        "style": style,
    }
