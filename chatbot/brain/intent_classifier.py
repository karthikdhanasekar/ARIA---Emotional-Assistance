# intent_classifier.py
# Pattern-based intent detection. Emotion and personal statements always
# take priority over search fallback.

import re

INTENT_PATTERNS = {
    "greeting": [
        r"\b(hi+|hello+|hey+|howdy|hiya|sup|what'?s up|good (morning|afternoon|evening|day)|greetings|yo+|heya)\b"
    ],
    "farewell": [
        r"\b(bye+|goodbye|see (you|ya)|take care|later|cya|good night|night|ttyl|peace|gotta go|got to go|signing off)\b"
    ],
    "thanks": [
        r"\b(thanks|thank (you|u)|thx|ty|appreciate|cheers|much appreciated|that('?s| was) (helpful|great|good|useful|perfect|awesome))\b"
    ],
    "about_bot": [
        r"\b(who are you|what are you|tell me about yourself|your name|are you (a |an )?(bot|ai|robot|human|real|person)|what can you do|your capabilities|how do you work|what'?s your name|you a (bot|ai|robot)|made you|created you|built you)\b"
    ],
    "mood_check": [
        r"\b(how are you|how are u|how'?re you|how'?s it going|how do you feel|you okay|you alright|are you (good|fine|okay|ok|well)|you doing|doing well)\b"
    ],
    "help": [
        r"\b(help|what (can|should) i (ask|say|do)|show me (what|how)|guide|instructions|what do you know|capabilities|features)\b"
    ],
    "joke": [
        r"\b(joke|funny|make me (laugh|smile)|tell (me )?(a joke|something funny)|humor|comedy|cheer me up|laugh)\b"
    ],
    "fact": [
        r"\b(fun fact|random fact|did you know|tell me (a )?fact|give me a fact|interesting fact|cool fact|something interesting)\b"
    ],
    "math": [
        r"\b(calculate|compute|math|what is \d|solve|equals?|result of|value of|\d+\s*[\+\-\*\/\^]\s*\d)\b",
        r"(\d+\.?\d*\s*[\+\-\*\/\^%]\s*\d+\.?\d*)",
        r"\b(square root|sqrt|power of|factorial|percent(age)?|how much is \d)\b",
    ],
    "time_date": [
        r"\b(what (time|day|date|year|month) is it( right now)?|current (time|date|day)|today'?s (date|day)|what'?s the (time|date)( right now| today)?|what time is it|what'?s the time|what day is (it|today)|what'?s today'?s date)\b"
    ],
    "weather": [
        r"\b(weather|temperature|forecast|is it (raining|sunny|hot|cold|cloudy))\b",
        r"\b(how('?s| is) the weather|what'?s the weather|is it going to rain|will it rain|weather (in|at|for|today|tomorrow))\b",
        r"\bwhats? weather\b",
    ],

    # ── Emotional / personal ─────────────────────────────────────────────────
    # Negative emotions
    "emotional": [
        # explicit feeling statements
        r"\b(i'?m (so |really |very )?(sad|depressed|lonely|anxious|stressed|broken|lost|empty|overwhelmed|scared|heartbroken|angry|frustrated|burnt out|burned out|worthless|a failure|hopeless|down|upset|hurt|devastated|miserable|exhausted|drained|done))\b",
        r"\b(i (feel|am feeling|have been feeling|felt) (so |really |very )?(sad|alone|lost|empty|hopeless|terrible|awful|bad|numb|broken|scared|angry|anxious|stressed|overwhelmed|hurt|down|upset))\b",
        r"\b(i am (so |really |completely )?(stressed|overwhelmed|exhausted|drained|angry|furious|depressed|anxious|worried|scared|lost|broken|done|finished|fed up|frustrated|upset))\b",
        # life events
        r"\b(i (lost|miss) (my|a|him|her|them)|someone (died|passed)|broke up|breakup|she left|he left|cheated|i hate myself|want to give up|can'?t do this anymore)\b",
        # support seeking
        r"\b(need (someone to talk to|to vent|a friend|help|support)|nobody (understands|listens|cares)|just needed to say this|can i (vent|talk|share)|i don'?t know what to do anymore)\b",
        # situation-based stress
        r"\b(having a (rough|bad|terrible|hard) (day|week|time|month|year)|everything (is|feels) (wrong|terrible|awful|hopeless|too much))\b",
        r"\b(nothing (ever )?goes right|nothing is working|i keep (failing|messing up)|sick of (everything|this|my life)|fed up with (everything|this|life))\b",
        r"\b(i just needed someone|i needed to (talk|tell someone|say this|vent|share)|can you (listen|be here|just listen))\b",
        r"\b(so (frustrated|angry|stressed|upset|sad|depressed|scared|anxious|overwhelmed|exhausted|drained) (about|with|at|by|over))\b",
        r"\b(deadline|last date|due date|submit|submission).{0,40}(frustrated|stressed|worried|anxious|scared|nervous|panicking|not done|incomplete)\b",
        r"\b(frustrated|stressed|worried|anxious|scared|nervous|panicking).{0,40}(deadline|last date|due date|submit|project|exam|test|assignment)\b",
    ],

    # Positive personal statements — person sharing good news or feelings
    "personal_positive": [
        # "i did / i finished / i completed / i got"
        r"\b(i (did|finished|completed|got|passed|achieved|accomplished|won|succeeded|graduated|got accepted|got promoted|got the job|asked her out|proposed|made it|pulled it off))\b",
        # "i am / i'm feeling good/happy/great"
        r"\b(i('?m| am) (feeling )?(happy|great|good|amazing|excited|wonderful|fantastic|awesome|proud|thrilled|on top|glad|relieved|grateful|blessed|content|joyful|pumped|stoked|ecstatic|overjoyed))\b",
        # sharing positive news or experiences
        r"\b(i (had|had a|got|spent|enjoyed) (a )?(great|good|amazing|wonderful|fantastic|awesome|fun|productive|successful|perfect) (day|time|moment|week|weekend|morning|evening|night|experience))\b",
        r"\b(today (was|has been) (a )?(great|good|amazing|wonderful|fantastic|awesome|fun|productive|successful|perfect|nice|brilliant) day\b)\b",
        r"\b(good (news|things|stuff) (happened|today|this week)|something (good|great|amazing|exciting|wonderful) happened)\b",
        r"\bi (did|made|helped|built|created|fixed|solved|wrote|designed|finished|submitted|delivered) (lots of |some |a lot of )?(good|great|amazing|useful|helpful|important|meaningful|positive) (things|work|stuff|progress)\b",
        r"\b(had (a )?(good|great|nice|amazing|productive|fun|wonderful) (day|time|morning|evening|week))\b",
        r"\b(feeling (so |really )?(good|great|happy|amazing|fantastic|wonderful|positive|motivated|energetic|alive|free|light|calm|peaceful|relaxed|better( now)?|much better))\b",
        r"\b(things are (going (well|good|great)|getting better|looking up|improving))\b",
        r"\b(i (love|enjoy|like) (my life|today|this|everything|what i do|what happened))\b",
    ],

    "sentiment_positive": [
        r"\b(i('?m| am) (happy|great|good|excited|awesome|fantastic|wonderful|loving it)|feeling (good|great|amazing|fantastic)|this is (great|amazing|awesome|cool|fantastic))\b"
    ],
    "compliment_bot": [
        r"\b(you('?re| are) (really |so |very )?(good|great|smart|helpful|amazing|awesome|cool|nice|brilliant|the best|wonderful|fantastic|incredible|useful))\b",
        r"\b(good (bot|job|work|answer|response)|nice (one|answer|response|job)|well done|impressive|you know (a lot|everything|your stuff)|love (talking to you|chatting with you))\b"
    ],
    "insult_bot": [
        r"\b(you('?re| are) (stupid|dumb|useless|bad|terrible|awful|trash|garbage|worst|idiot|horrible)|(stupid|dumb|useless|bad|trash|garbage|worst) (bot|ai|chatbot)|you suck|hate you|worst bot|you don'?t know (anything|nothing|much))\b"
    ],

    # ── Search — only explicit information-seeking ───────────────────────────
    # Deliberately narrow: only trigger on clear question/lookup patterns
    "search": [
        r"\b(search (for)?|look up|find out (about)?|google)\b",
        r"\b(what is|what are|what was|what were) [a-z]",   # "what is X" not "what is it"
        r"\b(who is|who are|who was|who were) [a-z]",
        r"\b(where is|where are|where was) [a-z]",
        r"\b(when (is|was|did|does|do)) [a-z]",
        r"\b(why (is|are|does|do|was|were|did)) [a-z]",
        r"\b(how (do|does|did|to|can|much|many|long|far|old)) [a-z]",
        r"\b(define|meaning of|tell me about|explain|information (on|about)|news (about|on)|latest (on|about|news)|history of|origin of|difference between|compare)\b",
    ],
}

SEARCH_OVERRIDE_WORDS = {
    "define", "meaning of", "explain", "information about", "news about",
    "wikipedia", "search for", "look up", "google", "find out",
    "history of", "origin of", "biography of", "difference between",
    "compare", "versus", "vs"
}

# these intents must NEVER fall through to search under any circumstances
NEVER_SEARCH = {
    "greeting", "farewell", "thanks", "mood_check", "help",
    "joke", "fact", "about_bot", "compliment_bot", "insult_bot",
    "emotional", "personal_positive", "sentiment_positive",
}

# first-person personal statement signals — if message starts with these,
# it's personal and should never be searched
PERSONAL_PREFIXES = re.compile(
    r"^(i |i'?m |i've |i was |i had |i did |i got |i feel |i am |i've been |"
    r"my |we |today |yesterday |this (morning|evening|afternoon|week|weekend)|"
    r"just |finally |honestly |tbh |ngl |so |omg )",
    re.IGNORECASE
)


def _is_personal_statement(cleaned: str) -> bool:
    """
    Returns True if the message looks like a personal statement about the user's
    life, feelings, or experiences — not an information request.
    """
    # starts with a personal pronoun or time word
    if PERSONAL_PREFIXES.match(cleaned):
        # but only if it doesn't contain explicit search question words
        search_question_words = re.compile(
            r'\b(what is|what are|who is|who was|where is|when did|why does|how do|how does|define|explain|search|look up|tell me about|information about)\b',
            re.IGNORECASE
        )
        if not search_question_words.search(cleaned):
            return True
    return False


def classify_intent(processed: dict) -> str:
    cleaned = processed["cleaned"]
    keywords = processed["keywords"]

    # math — check first
    if re.search(r'\d+\.?\d*\s*[\+\-\*\/\^%]\s*\d+\.?\d*', cleaned):
        return "math"
    if re.search(r'\d+\.?\d*\s*%\s*of\s*\d+', cleaned):
        return "math"

    # emotional patterns — check before anything else that might misroute
    for pattern in INTENT_PATTERNS.get("emotional", []):
        if re.search(pattern, cleaned, re.IGNORECASE):
            return "emotional"

    # positive personal patterns
    for pattern in INTENT_PATTERNS.get("personal_positive", []):
        if re.search(pattern, cleaned, re.IGNORECASE):
            return "personal_positive"

    # strong search override — but ONLY if the message is not personal
    if not _is_personal_statement(cleaned):
        for phrase in SEARCH_OVERRIDE_WORDS:
            if phrase in cleaned:
                if len(keywords) >= 1:
                    return "search"

    # check all other intents in priority order
    priority_order = [
        "greeting", "farewell", "thanks", "compliment_bot", "insult_bot",
        "about_bot", "mood_check", "sentiment_positive",
        "help", "joke", "fact", "math", "weather", "time_date", "search"
    ]

    for intent in priority_order:
        patterns = INTENT_PATTERNS.get(intent, [])
        for pattern in patterns:
            if re.search(pattern, cleaned, re.IGNORECASE):
                return intent

    # ── Fallback — CRITICAL: personal statements must not hit search ──────────
    # If it's a personal statement ("I did X", "I had a good day") → conversation
    if _is_personal_statement(cleaned):
        return "personal_positive"

    # Only fall to search if it looks like a genuine factual question
    # (contains a question mark OR starts with a question word without "I")
    is_question = (
        "?" in cleaned or
        re.match(r'^(what|who|where|when|why|how|which|is|are|does|do|can|could|would|will|has|have)\b', cleaned)
    )
    if is_question and len(keywords) >= 2:
        return "search"

    # default — treat as small talk / unknown
    return "unknown"


def classify_with_context(processed: dict, history: list) -> str:
    """
    Enhanced classification using conversation history.
    """
    cleaned = processed["cleaned"]

    # follow-up patterns — check BEFORE base intent
    followup_patterns = [
        r"^(tell me more|more (about (that|it|this)|info|details?)|elaborate|expand( on that)?|go on|continue)$",
        r"^(why|why is that|why though|how come|how so)\??$",
        r"^(really|seriously|are you sure|is that (true|right|correct))\??$",
        r"^(what about( that)?|how about( that)?)\b",
        r"^(interesting|cool|wow|nice|okay|right|i see|makes sense|got it|sure)\??$",
    ]

    for pattern in followup_patterns:
        if re.search(pattern, cleaned, re.IGNORECASE):
            if history:
                last = history[-1]
                if last.get("intent") == "search" and last.get("query"):
                    return "followup_search"
                if last.get("intent") in ("emotional", "personal_positive") or last.get("emotion"):
                    return "emotional"
            return "followup"

    return classify_intent(processed)
