# emotion_engine.py
# Handles emotional state detection, mood tracking, and user memory.
# This is the core of the "close friend" personality.

import re
import random
from datetime import datetime


# ── Emotion detection patterns ────────────────────────────────────────────────
# Each emotion maps to triggers found in user text.

EMOTION_PATTERNS = {

    # sadness / grief
    "grief": [
        r"\b(lost|lose|death|died|dead|passed away|gone forever|miss (him|her|them|you)|mourning|grieving|funeral|someone i love|my (mom|dad|father|mother|grandma|grandpa|friend|dog|cat|pet) (died|passed|is gone))\b"
    ],
    "sadness": [
        r"\b(sad|unhappy|heartbroken|heart is broken|crying|cried|tears|sob|depressed|down|low|miserable|gloomy|feel empty|emptiness|hollow|numb|nothing matters)\b",
        r"\b(i (feel|am|'m) (so )?(sad|down|low|broken|lost|empty|alone|numb|worthless|hopeless))\b",
    ],
    "loneliness": [
        r"\b(lonely|alone|no one (cares|understands|is there)|nobody (gets|listens|cares)|feel isolated|feel disconnected|no friends|no one to talk to|everyone left|left out|excluded|invisible)\b",
        r"\b(i('?m| am) (so )?alone|i have nobody|i don'?t have anyone)\b",
    ],

    # anxiety / fear / worry
    "anxiety": [
        r"\b(anxious|anxiety|panic|panic attack|worried|worrying|stressed|stress|overthinking|can'?t stop thinking|racing thoughts|nervous|fear|scared|terrified|dread|dread(ing)?|overwhelming|overwhelmed)\b",
        r"\b(i can'?t (breathe|calm down|stop worrying|sleep|think straight)|my heart is (racing|pounding))\b",
    ],
    "overthinking": [
        r"\b(overthinking|can'?t stop thinking|mind won'?t stop|thoughts (won'?t|don'?t) stop|stuck in my head|spiral(ing)?|going in circles|what if|worst case)\b"
    ],

    # anger / frustration
    "anger": [
        r"\b(angry|anger|furious|rage|mad|pissed|pissed off|livid|so angry|really mad|want to scream|so frustrated|had enough|sick of|fed up)\b",
        r"\b(i hate (everything|everyone|this|my life|myself|them|him|her))\b",
    ],
    "frustration": [
        r"\b(frustrated|frustrating|annoyed|irritated|nothing (works|is going right)|keep (failing|messing up)|can'?t do anything right|nothing goes my way|everything is going wrong)\b",
        r"\b(so frustrated (about|with|at|by|over)|really frustrated|getting frustrated)\b",
        r"\b(deadline|last date|due date|submit|submission).{0,50}(frustrated|stressed|worried|incomplete|not done|not complete|not finished|haven'?t)\b",
        r"\b(project|assignment|exam|test|work).{0,40}(not (done|complete|finished|ready|submitted))\b",
    ],

    # low self-worth
    "self_doubt": [
        r"\b(i'?m (such a )?failure|i can'?t do anything right|i'?m useless|i'?m worthless|i'?m not good enough|nobody (likes|loves|wants) me|i'?m a burden|what'?s wrong with me|i'?m stupid|i hate myself)\b",
        r"\b(not smart enough|not (good|talented|pretty|smart|strong) enough|never (good|succeed|make it))\b",
    ],

    # burnout / exhaustion
    "burnout": [
        r"\b(burned out|burnt out|exhausted|drained|so tired|running on empty|can'?t keep going|no energy|can'?t do this anymore|just want to stop|give up|done with (everything|this|it all))\b",
        r"\b(i'?m (so )?tired( of everything| of this| of trying| of life)?)\b",
    ],

    # heartbreak / relationship pain
    "heartbreak": [
        r"\b(broke up|breakup|break up|she left|he left|they left|got dumped|dumped me|end(ed)? (the )?relationship|ex (boyfriend|girlfriend|partner|husband|wife)|cheated on me|betrayed|heartbroken)\b",
        r"\b(i (still )?love (him|her|them) but|miss (him|her|them) so much|can'?t get over (him|her|them))\b",
    ],

    # happiness / excitement
    "happiness": [
        r"\b(so happy|really happy|feeling (great|amazing|fantastic|wonderful|on top of the world)|best day|good news|got (the job|accepted|promoted|engaged|married)|passed|graduated|achieved|succeeded|so excited)\b",
        r"\b(i'?m (so |really )?(happy|excited|thrilled|ecstatic|overjoyed|over the moon|pumped|stoked))\b",
    ],

    # pride / achievement
    "pride": [
        r"\b(i did it|finally (did|finished|completed|got)|accomplished|proud of myself|worked so hard|it paid off|got (accepted|promoted|the job)|passed (the exam|the test))\b"
    ],

    # confusion / lost
    "confusion": [
        r"\b(confused|lost|don'?t know what to do|don'?t understand|no idea|no direction|feel stuck|stuck in life|don'?t know where (to go|my life is going)|what am i doing)\b"
    ],

    # crisis signals — handle carefully
    "crisis": [
        r"\b(want to die|want to (hurt|kill) myself|don'?t want to (be here|live|exist)|end (my life|it all)|suicidal|no reason to live|life is (pointless|worthless|not worth it)|better off (dead|without me))\b"
    ],

    # venting / need to be heard
    "venting": [
        r"\b(just needed to (say|vent|tell someone)|needed to get that out|thanks for listening|nobody else (listens|gets it|understands)|can i (talk|vent|share)|i just (want|need) to (talk|vent|say something))\b"
    ],

    # support seeking
    "seeking_support": [
        r"\b(need (someone|a friend|to talk|help|support|advice)|feeling (lost|alone|hopeless)|don'?t know (what to do|who to talk to)|can you (help me|talk to me|listen|be here)|i just (need|want) (someone|you) to (listen|be there|understand|talk))\b"
    ],
}


# ── Response pools by emotion ─────────────────────────────────────────────────
# Written to sound like a caring close friend — not a therapist or chatbot.

EMOTIONAL_RESPONSES = {

    "grief": [
        "Losing someone you love is one of the hardest things anyone goes through. I'm really sorry. You don't have to hold it together right now. What happened?",
        "That kind of loss doesn't just go away. I'm here — take your time. Tell me about them if you want.",
        "I'm so sorry. Grief is heavy and there's no rushing through it. I'm not going anywhere. Talk to me.",
        "That's devastating. I'm really sorry you're carrying that. You don't have to be okay right now.",
    ],

    "sadness": [
        "Hey, I can tell something's weighing on you. What's going on? I'm listening.",
        "That sounds really hard. Tell me what's happening — I'm not going anywhere.",
        "I'm here. What's going on with you? You don't have to deal with this alone.",
        "Something's clearly bothering you. Want to talk about it? Sometimes just getting it out helps.",
        "You sound really down. I'm listening — no judgment, just here for you.",
    ],

    "loneliness": [
        "Feeling like no one's there is genuinely painful. I know I'm just an AI, but I'm here and I'm actually listening. What's going on?",
        "That loneliness is real and it's tough. You reached out — that matters. Talk to me.",
        "I hear you. Feeling alone when you're surrounded by people is sometimes the worst kind of lonely. What's making you feel this way?",
        "You're not alone in this conversation at least. I mean that. What's on your mind?",
        "I'm glad you came here. Tell me what's going on. I want to understand.",
    ],

    "anxiety": [
        "Okay, let's slow down a second. You're safe right now. What's your mind racing about?",
        "Anxiety is exhausting — when your brain won't stop, everything feels ten times harder. What's triggering it for you right now?",
        "I hear you. That overwhelmed feeling is real. What's been piling up on you?",
        "Take a breath. I'm right here. Tell me what's going on — what's worrying you the most?",
        "When everything feels too much, it helps to just say it out loud. What's weighing on you?",
    ],

    "overthinking": [
        "When your mind won't stop going in circles, it's genuinely exhausting. What is it that keeps pulling you back in?",
        "Overthinking is like being trapped in your own head. What's the thing you can't stop coming back to?",
        "Let's try to untangle it. What's the thought that's on loop right now?",
        "Sometimes just saying the thing out loud makes the spiral slow down. What's going on in there?",
    ],

    "anger": [
        "Sounds like you've had enough. What happened?",
        "Yeah, sometimes things just genuinely deserve to be raged about. What's going on?",
        "I'm not going to tell you to calm down — tell me what set you off.",
        "That anger sounds completely valid. What happened?",
        "Okay, vent it. What happened and who do I need to be annoyed at on your behalf?",
    ],

    "frustration": [
        "That's a lot of things going wrong at once. What's been happening?",
        "When nothing seems to work no matter how hard you try, it wears you down fast. What's been going on?",
        "Frustration like that builds up. Tell me what's been happening — all of it.",
        "Yeah, that sounds exhausting. What's been going sideways?",
        "Deadlines with incomplete work are genuinely stressful. How much is left? Maybe we can figure out a way through it.",
        "That pressure is real. Unfinished work hanging over you is one of the worst feelings. What's going on with it?",
        "Ugh, that last-minute crunch is brutal. Tell me what's happening — maybe talking it through helps.",
    ],

    "self_doubt": [
        "Hey. Stop for a second. You're being really hard on yourself. What made you feel this way?",
        "That kind of talk about yourself — I don't agree with it. What happened to make you feel that way?",
        "You're not worthless or a failure. But something made you feel this way and I want to hear it. What's going on?",
        "I hear you, and I'm not brushing it off. But I also don't think those things are true. Tell me what happened.",
        "When you feel like that about yourself, it usually means something hurt you. What happened?",
    ],

    "burnout": [
        "When you've been running on empty for too long, everything starts to feel impossible. How long has this been building?",
        "That sounds like complete exhaustion — not just tired, but truly drained. What's been draining you?",
        "You can't keep pouring from an empty cup. Something's gotta give. What's been happening?",
        "Burnout is real and it's brutal. What's been pushing you to this point?",
        "It sounds like you need to rest — not just sleep, but actually decompress. What's been taking everything out of you?",
    ],

    "heartbreak": [
        "Breakups hurt in a way that's hard to explain to anyone who hasn't felt it. I'm really sorry. How are you holding up?",
        "That kind of pain is real. You loved them and now it's just... gone. Tell me what happened if you want.",
        "Heartbreak is one of the loneliest feelings even when people are around. I'm here. What's going on?",
        "That's a lot to carry. You don't have to pretend you're fine. How are you actually doing?",
        "I'm really sorry. That kind of hurt takes time. Do you want to talk about what happened?",
    ],

    "happiness": [
        "That's genuinely great to hear! What happened? Tell me everything.",
        "That made me happy to read. What's going on?",
        "Finally some good energy. What happened?",
        "Yes! That's the kind of thing worth sharing. What happened?",
        "That's really nice. What did you do?",
        "Sounds like a good day. Tell me about it.",
        "Good to hear that. What's been going well?",
    ],

    "pride": [
        "You should be proud — that clearly took effort. What did you pull off?",
        "That's huge. Seriously. Tell me what you did.",
        "Hard work paying off. What happened?",
        "That kind of win deserves to be celebrated. What did you accomplish?",
        "That's solid. What was it?",
        "Nice work. What did you get done?",
    ],

    # when someone shares something positive from their day without an explicit emotion
    "personal_positive": [
        "That sounds like a good day. Tell me more about it.",
        "Nice! What all did you get done?",
        "That's good to hear. What made it go well?",
        "Good. What happened?",
        "Sounds like things went well. What's going on?",
        "That's great. Tell me about it.",
        "Love to hear that. What did you do?",
        "That's worth talking about. What happened?",
    ],

    "confusion": [
        "Feeling lost is one of the hardest things — when you don't even know what direction to go. What's been going on?",
        "Not knowing what to do doesn't mean you're failing — it just means you haven't found your answer yet. What's the situation?",
        "Let's figure this out together. What's making you feel stuck?",
        "Sometimes talking through it helps untangle things. What's going on?",
    ],

    "crisis": [
        "I hear you, and I want you to know I'm taking what you said seriously. Please reach out to a crisis line right now — you can text or call 988 (Suicide & Crisis Lifeline) if you're in the US, or go to your nearest emergency room. You matter and there are people trained to help right now. Are you safe?",
        "What you just said — I'm not going to skip past it. Please talk to someone who can really help right now. In the US: call or text 988. In India: iCall at 9152987821. You reached out here, which means part of you wants to keep going. Please reach out to them too.",
    ],

    "venting": [
        "I'm glad you said something. Get it all out — I'm here.",
        "That's what I'm here for. Keep going.",
        "I'm listening. All of it.",
        "Yeah, sometimes you just need to say it to someone. I'm here.",
    ],

    "seeking_support": [
        "I'm here. Tell me what's going on.",
        "You came to the right place. Talk to me — I'm listening.",
        "I'm not going anywhere. What do you need right now?",
        "I'm here and I'm listening. What's happening?",
        "Yeah, I'm here. Take your time and tell me what's going on.",
    ],
}


# ── Check-in messages (used after heavy emotional conversations) ───────────────

CHECKIN_MESSAGES = [
    "Hey, how are you doing now? Better than earlier?",
    "Just checking in — how are you feeling compared to before?",
    "You've been quiet for a bit. You okay?",
    "How's your head feeling now? Still as heavy as before?",
    "Just wanted to check in on you. You doing alright?",
]


# ── Acknowledgment bridges (before giving advice or pivoting) ─────────────────

ACKNOWLEDGMENTS = [
    "I hear you.",
    "That makes sense.",
    "Yeah, that's a lot.",
    "That's genuinely tough.",
    "I get why that's hard.",
    "That sounds exhausting.",
    "That's really hard to deal with.",
    "Yeah, that hits differently.",
]


def detect_emotion(text: str) -> str:
    """
    Scan the text and return the strongest detected emotion.
    Returns None if nothing emotional is detected.
    """
    cleaned = text.lower()

    # crisis first — highest priority
    for pattern in EMOTION_PATTERNS.get("crisis", []):
        if re.search(pattern, cleaned, re.IGNORECASE):
            return "crisis"

    # check all other emotions in priority order
    priority = [
        "grief", "heartbreak", "self_doubt", "loneliness",
        "burnout", "sadness", "frustration", "anxiety", "overthinking",
        "anger", "confusion",
        "seeking_support", "venting",
        "happiness", "pride",
    ]

    for emotion in priority:
        patterns = EMOTION_PATTERNS.get(emotion, [])
        for pattern in patterns:
            if re.search(pattern, cleaned, re.IGNORECASE):
                return emotion

    return None


def get_emotional_response(emotion: str, history: list = None) -> str:
    """
    Returns an appropriate emotional response.
    Uses conversation history to avoid repetition and add continuity.
    """
    history = history or []
    pool = EMOTIONAL_RESPONSES.get(emotion, [])

    if not pool:
        return None

    # avoid repeating the same response if we've had emotional exchanges recently
    recent_bot_responses = [h.get("bot", "") for h in history[-4:]]
    candidates = [r for r in pool if r not in recent_bot_responses]
    if not candidates:
        candidates = pool

    return random.choice(candidates)


def should_checkin(history: list) -> bool:
    """
    Returns True if a check-in is appropriate.
    Requires: at least 5 messages total, at least 3 heavy emotional messages,
    AND at least 2 non-emotional messages since the last emotional one.
    This prevents it from firing mid-conversation.
    """
    if len(history) < 5:
        return False

    HEAVY = {"sadness", "grief", "anxiety", "burnout", "self_doubt",
             "loneliness", "crisis", "heartbreak"}

    # count total heavy emotional messages in session
    heavy_count = sum(1 for h in history if h.get("emotion") in HEAVY)
    if heavy_count < 3:
        return False

    # check how many messages ago the last emotional one was
    non_emotional_since = 0
    for entry in reversed(history):
        if entry.get("emotion") in HEAVY:
            break
        non_emotional_since += 1

    # only check in after at least 2 calm messages have passed
    return non_emotional_since >= 2


def get_checkin(user_name: str = None) -> str:
    templates = [
        "Hey{name}, how are you doing now? Feeling any better than earlier?",
        "Just checking in{name} — how are you holding up?",
        "You've been on my mind{name}. You okay?",
        "How's your head feeling now{name}? Still as heavy as before?",
        "Hey{name}, just wanted to check in. You doing alright?",
    ]
    t = random.choice(templates)
    name_part = f", {user_name}" if user_name else ""
    return t.replace("{name}", name_part)


def extract_name(text: str) -> str:
    """
    Extract user's name only from explicit introductions.
    Deliberately strict to avoid false positives like 'So' from 'frustrated'.
    Only triggers on: "my name is X", "call me X", "people call me X"
    """
    patterns = [
        r"\bmy name is ([A-Za-z]{2,20}(?:\s[A-Za-z]{2,20})?)\b",
        r"\bcall me ([A-Za-z]{2,15})\b",
        r"\bpeople call me ([A-Za-z]{2,15})\b",
        r"\bthey call me ([A-Za-z]{2,15})\b",
    ]

    # words that should never be treated as names
    FALSE_POSITIVES = {
        "fine", "okay", "ok", "good", "great", "bad", "sad", "happy",
        "tired", "aria", "sorry", "not", "just", "trying", "so", "frustrated",
        "stressed", "angry", "depressed", "anxious", "lonely", "bored",
        "the", "and", "but", "that", "this", "here", "there", "with",
        "what", "when", "where", "why", "how", "who", "which",
        "feeling", "going", "doing", "telling", "saying", "asking",
        "you", "me", "him", "her", "them", "we", "us", "it",
        "late", "done", "sure", "coming", "getting", "having",
    }

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            name = match.group(1).strip().capitalize()
            if name.lower() not in FALSE_POSITIVES and len(name) >= 2:
                return name
    return None


def build_acknowledgment_prefix(emotion: str) -> str:
    """
    Sometimes prepend a short acknowledgment before the main response
    to make it feel more human and less abrupt.
    """
    heavy = {"grief", "sadness", "loneliness", "burnout", "self_doubt",
             "heartbreak", "anxiety", "crisis"}
    if emotion in heavy and random.random() < 0.4:
        return random.choice(ACKNOWLEDGMENTS) + " "
    return ""
