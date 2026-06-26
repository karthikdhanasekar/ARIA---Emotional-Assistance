# emotion_tracker.py
# Aggregates emotions from conversation history into measurable scores.
# Tracks anxiety, happiness, sadness, fear, anger and produces suggestions.

from collections import defaultdict
import datetime

# Which raw emotions map to each dashboard dimension
DIMENSION_MAP = {
    "anxiety":   ["anxiety", "overthinking", "burnout"],
    "sadness":   ["sadness", "grief", "loneliness", "heartbreak", "self_doubt"],
    "anger":     ["anger", "frustration"],
    "fear":      ["anxiety", "overthinking", "crisis", "self_doubt"],
    "happiness": ["happiness", "pride"],
    "neutral":   [],   # computed as absence of above
}

# Weight per emotion (some hit harder than others)
EMOTION_WEIGHTS = {
    "crisis":       10.0,
    "grief":         4.0,
    "heartbreak":    3.5,
    "self_doubt":    3.0,
    "burnout":       3.0,
    "loneliness":    2.5,
    "sadness":       2.5,
    "anxiety":       2.5,
    "overthinking":  2.0,
    "anger":         2.0,
    "frustration":   1.5,
    "confusion":     1.5,
    "happiness":     2.0,
    "pride":         1.5,
    "venting":       1.0,
    "seeking_support": 1.0,
}

# Suggestions indexed by dominant negative dimension
SUGGESTIONS = {
    "anxiety": [
        "Try box breathing: inhale 4 counts, hold 4, exhale 4, hold 4. Repeat 4 times.",
        "Write down the three things you're most worried about. Then write one small action for each.",
        "Step away from screens for 20 minutes. A short walk outside can physically lower cortisol.",
        "Ground yourself: name 5 things you can see, 4 you can touch, 3 you can hear.",
        "Your anxiety is real but it's also lying to you about probability. What is the realistic outcome?",
        "Limit caffeine today. It amplifies anxiety significantly.",
    ],
    "sadness": [
        "Let yourself feel it — forcing positivity over sadness usually makes it worse.",
        "Reach out to one person today. Just a text. You don't have to explain everything.",
        "Get some sunlight if you can. Even 10 minutes makes a measurable difference.",
        "Do one small thing you usually enjoy, even if you don't feel like it right now.",
        "Write down what you're feeling — not to fix it, just to get it out of your head.",
        "Be as kind to yourself today as you would be to a good friend in your situation.",
    ],
    "anger": [
        "Before responding to whatever made you angry, wait 10 minutes. The edge usually softens.",
        "Physical movement helps — even a short run or punching a pillow genuinely works.",
        "Write out what happened and what you actually want the outcome to be.",
        "Ask yourself: will this matter in 5 years? If not, how much energy does it deserve?",
        "Anger is usually a secondary emotion. What's underneath it — hurt, fear, frustration?",
        "Cold water on your face or wrists can physically interrupt an anger response.",
    ],
    "fear": [
        "Name the fear specifically. Vague dread is worse than a named specific fear.",
        "Ask yourself: what's the worst realistic outcome? Then ask: could I survive it?",
        "Fear shrinks when you take one small action toward the thing you're afraid of.",
        "Talk to someone who has faced something similar. Their survival normalizes it.",
        "Remind yourself of past things you were afraid of that you got through.",
        "Fear and excitement feel physically identical. Try reframing it as excitement.",
    ],
    "happiness": [
        "Write it down — happy moments fade fast from memory. Capture it.",
        "Share it with someone. Happiness grows when it's shared.",
        "Take a moment to actually feel it rather than immediately moving on.",
        "Think about what made this happen — can you create more of these conditions?",
    ],
    "balanced": [
        "You seem relatively balanced right now. Keep doing what you're doing.",
        "Good headspace. A good time to tackle something you've been putting off.",
        "Balanced mood is a good time to reflect — what's been working well lately?",
        "Take care of the basics today: sleep, water, movement. They keep the balance.",
    ],
}


def compute_scores(history: list) -> dict:
    """
    Computes emotional dimension scores from conversation history.
    Returns a dict with scores for anxiety, sadness, anger, fear, happiness,
    plus total_messages, dominant_emotion, and a timestamp.
    """
    if not history:
        return _empty_scores()

    # collect all emotions with their weights
    raw_counts = defaultdict(float)
    for entry in history:
        em = entry.get("emotion")
        if em and em in EMOTION_WEIGHTS:
            raw_counts[em] += EMOTION_WEIGHTS[em]

    if not raw_counts:
        return _empty_scores()

    # aggregate into dimensions
    dim_raw = defaultdict(float)
    for em, weight in raw_counts.items():
        for dim, emotions in DIMENSION_MAP.items():
            if em in emotions:
                dim_raw[dim] += weight

    # normalize to 0-100 scale per dimension
    # max possible per dimension is theoretical, cap at 100
    scores = {}
    total_messages = len(history)
    normalizer = max(total_messages * 1.5, 1)

    for dim in ["anxiety", "sadness", "anger", "fear", "happiness"]:
        raw = dim_raw.get(dim, 0.0)
        scores[dim] = min(round((raw / normalizer) * 100, 1), 100.0)

    # neutral = inverse of negative load
    negative_avg = (scores["anxiety"] + scores["sadness"] + scores["anger"] + scores["fear"]) / 4
    scores["neutral"] = max(round(100 - negative_avg, 1), 0.0)

    # dominant emotion (the single most frequent raw emotion)
    dominant = max(raw_counts, key=raw_counts.get) if raw_counts else "neutral"

    # emotion timeline (last 20 entries)
    timeline = [
        {
            "index": i + 1,
            "emotion": e.get("emotion") or "neutral",
            "user": e.get("user", "")[:40],
        }
        for i, e in enumerate(history[-20:])
    ]

    return {
        "scores": scores,
        "dominant": dominant,
        "total_messages": total_messages,
        "timeline": timeline,
        "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
        "suggestions": get_suggestions(scores, dominant),
    }


def _empty_scores() -> dict:
    return {
        "scores": {"anxiety": 0, "sadness": 0, "anger": 0, "fear": 0, "happiness": 0, "neutral": 100},
        "dominant": "neutral",
        "total_messages": 0,
        "timeline": [],
        "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
        "suggestions": SUGGESTIONS["balanced"],
    }


def get_suggestions(scores: dict, dominant: str) -> list:
    """
    Returns 3 relevant suggestions based on the emotional state.
    """
    import random

    # find which dimension is most elevated
    negative_dims = {k: v for k, v in scores.items() if k not in ("neutral", "happiness")}
    if not negative_dims or max(negative_dims.values()) < 10:
        # person is doing okay
        if scores.get("happiness", 0) > 30:
            pool = SUGGESTIONS["happiness"]
        else:
            pool = SUGGESTIONS["balanced"]
        return random.sample(pool, min(3, len(pool)))

    # pick the highest negative dimension
    top_dim = max(negative_dims, key=negative_dims.get)

    # blend suggestions from top dim and the dominant emotion if it maps to a diff pool
    pool = list(SUGGESTIONS.get(top_dim, SUGGESTIONS["balanced"]))

    # add one from a secondary dimension if relevant
    sorted_dims = sorted(negative_dims.items(), key=lambda x: x[1], reverse=True)
    if len(sorted_dims) > 1 and sorted_dims[1][1] > 15:
        secondary_pool = SUGGESTIONS.get(sorted_dims[1][0], [])
        if secondary_pool:
            pool.append(random.choice(secondary_pool))

    return random.sample(pool, min(3, len(pool)))


def format_terminal_dashboard(data: dict, user_name: str = None) -> str:
    """
    Renders the emotional dashboard as a text table for the terminal.
    """
    scores = data["scores"]
    dominant = data["dominant"]
    total = data["total_messages"]
    suggestions = data["suggestions"]
    timestamp = data["timestamp"]
    timeline = data["timeline"]

    name_str = f" — {user_name}" if user_name else ""
    lines = []

    lines.append("")
    lines.append("╔══════════════════════════════════════════════════════════════╗")
    lines.append(f"║          EMOTIONAL DASHBOARD{name_str:<33}║")
    lines.append(f"║  Updated: {timestamp}   Messages analyzed: {total:<20}║")
    lines.append("╠══════════════════════════════════════════════════════════════╣")
    lines.append("║  EMOTIONAL SCORES (0–100)                                    ║")
    lines.append("╠══════════════════════════════════════════════════════════════╣")

    bar_max = 40
    for dim, label, color_char in [
        ("anxiety",   "Anxiety  ", "█"),
        ("sadness",   "Sadness  ", "█"),
        ("anger",     "Anger    ", "█"),
        ("fear",      "Fear     ", "█"),
        ("happiness", "Happiness", "█"),
        ("neutral",   "Neutral  ", "░"),
    ]:
        val = scores.get(dim, 0)
        filled = int((val / 100) * bar_max)
        bar = color_char * filled + "·" * (bar_max - filled)
        lines.append(f"║  {label}  [{bar}] {val:5.1f}%  ║")

    lines.append("╠══════════════════════════════════════════════════════════════╣")
    lines.append(f"║  Dominant mood: {dominant.upper():<47}║")

    # recent emotion timeline (last 8)
    if timeline:
        recent = timeline[-8:]
        timeline_str = " → ".join(e["emotion"][:4] for e in recent)
        lines.append(f"║  Recent trend:  {timeline_str:<47}║")

    lines.append("╠══════════════════════════════════════════════════════════════╣")
    lines.append("║  SUGGESTIONS TO HELP YOU FEEL BETTER                        ║")
    lines.append("╠══════════════════════════════════════════════════════════════╣")

    for i, suggestion in enumerate(suggestions, 1):
        # word-wrap to 58 chars
        words = suggestion.split()
        line = f"  {i}. "
        current = line
        for word in words:
            if len(current) + len(word) + 1 <= 62:
                current += word + " "
            else:
                lines.append(f"║{current:<63}║")
                current = "     " + word + " "
        if current.strip():
            lines.append(f"║{current:<63}║")
        lines.append("║                                                               ║")

    lines.append("╚══════════════════════════════════════════════════════════════╝")
    lines.append("")

    return "\n".join(lines)
