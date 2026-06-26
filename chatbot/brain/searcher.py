# searcher.py
# Searches DuckDuckGo's HTML endpoint and summarizes results naturally.
# No API key. Pure urllib. If DDG changes their markup, the regex needs updating.

import urllib.request
import urllib.parse
import urllib.error
import re
import html
import socket
import random

REQUEST_TIMEOUT = 10

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Encoding": "gzip, deflate",
    "Connection": "keep-alive",
}


def _http_get(url: str) -> str:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT) as resp:
        charset = resp.headers.get_content_charset() or "utf-8"
        raw = resp.read()
        return raw.decode(charset, errors="replace")


def _strip_tags(html_text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", html_text)
    text = html.unescape(text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _clean_snippet(text: str) -> str:
    # remove leftover junk like "... Read more", "Wikipedia", dates at start
    text = re.sub(r'^\w{3} \d{1,2}, \d{4}\s*[·—\-–]\s*', '', text)
    text = re.sub(r'\s*\.\.\.\s*(read more|see more|more info).*$', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def _extract_ddg_snippets(page_html: str) -> list:
    results = []

    # DDG instant answer (zero-click box) — highest quality
    zero_click = re.search(
        r'id="zero_click_abstract">(.*?)</div>', page_html, re.DOTALL | re.IGNORECASE
    )
    if zero_click:
        text = _clean_snippet(_strip_tags(zero_click.group(1)))
        if len(text) > 40:
            results.append(("instant", text))

    # DDG result snippets
    snippet_matches = re.findall(
        r'class="result__snippet[^"]*"[^>]*>(.*?)</(?:a|span|div)>',
        page_html,
        re.DOTALL | re.IGNORECASE,
    )
    for raw in snippet_matches[:6]:
        text = _clean_snippet(_strip_tags(raw))
        if len(text) > 50:
            results.append(("snippet", text))

    # fallback: result titles
    if len(results) < 2:
        title_matches = re.findall(
            r'class="result__a"[^>]*>(.*?)</a>', page_html, re.DOTALL | re.IGNORECASE
        )
        for raw in title_matches[:4]:
            text = _strip_tags(raw).strip()
            if len(text) > 10:
                results.append(("title", text))

    return results


def _deduplicate(snippets: list) -> list:
    seen = set()
    out = []
    for s in snippets:
        key = re.sub(r'\s+', '', s.lower())[:80]
        if key not in seen:
            seen.add(key)
            out.append(s)
    return out


def _build_natural_response(query: str, snippets: list) -> str:
    """
    Turns search snippets into a flowing, natural-sounding answer
    instead of just dumping bullet points.
    """
    if not snippets:
        return None

    # pick the best snippets (prioritise longer ones with real content)
    scored = sorted(snippets, key=lambda s: len(s), reverse=True)
    best = _deduplicate(scored)[:3]

    if not best:
        return None

    # try to build a paragraph answer if we have enough material
    if len(best) >= 2 and len(best[0]) > 80:
        # combine the two best snippets into a paragraph
        combined = best[0].rstrip(".")
        if not best[0].endswith(best[1][:20]):  # avoid duplication
            combined = combined + ". " + best[1]
        body = combined.strip()
        if len(best) >= 3 and len(best[2]) > 60:
            body += "\n\n" + best[2]
    else:
        body = "\n\n".join(f"• {s}" for s in best)

    intro_options = [
        f"Here's what I found on **{query}**:\n\n",
        f"Good question. Based on what I found about **{query}**:\n\n",
        f"I looked that up. Here's what comes up for **{query}**:\n\n",
        f"On **{query}**:\n\n",
    ]

    footer_options = [
        "\n\n*(web search — results may vary)*",
        "\n\n*(sourced from web search)*",
        "",
        "",  # sometimes skip the footer entirely
    ]

    return random.choice(intro_options) + body + random.choice(footer_options)


def search_and_answer(query: str) -> str:
    try:
        encoded = urllib.parse.quote_plus(query)
        url = f"https://html.duckduckgo.com/html/?q={encoded}"

        page = _http_get(url)
        raw_results = _extract_ddg_snippets(page)

        snippets = [text for _, text in raw_results]
        response = _build_natural_response(query, snippets)

        if response:
            return response
        else:
            return (
                f"I searched for **{query}** but didn't get clean results back. "
                "Try rephrasing or check your internet connection."
            )

    except socket.timeout:
        return "Search timed out. Connection might be slow — try again in a sec."

    except urllib.error.URLError as e:
        return f"Couldn't reach the internet ({e.reason}). Check your connection."

    except Exception as e:
        return f"Something went wrong with that search: {str(e)}."


def extract_search_query(processed: dict) -> str:
    """Strips question prefixes to get the core search topic."""
    cleaned = processed["cleaned"]

    prefixes = [
        r"^(can you )?(please )?(search (for)?|look up|find( out)?|google|tell me about|give me (information|info|details) (on|about)|what do you know about)\s+",
        r"^(what is|what are|what was|what were)\s+(a |an |the )?",
        r"^(who is|who are|who was|who were)\s+(a |an |the )?",
        r"^(where is|where are|where was|where were)\s+(a |an |the )?",
        r"^(when (is|was|did|does|do|were|are))\s+",
        r"^(why (is|are|does|do|was|were|did|would|should|can|could))\s+",
        r"^(how (do|does|did|to|can|could|much|many|long|far|old|big|small|fast|slow|is|are|was|were))\s+",
        r"^(define|explain|describe|meaning of|definition of|overview of|summary of)\s+(a |an |the )?",
        r"^(tell me|show me|give me)\s+(a |an |the )?(fact|info|information|detail|overview|summary|explanation)?\s*(about|on|regarding|of)?\s*",
        r"^(latest|recent|current|today'?s?)\s+(news|info|information|updates?|developments?)?\s*(about|on|regarding|of)?\s*",
        r"^(i want to know( more)? about|i'?d like to know about|can you explain)\s+",
        r"^(history|origin|background|story) of\s+",
        r"^(difference between|compare|vs\.?|versus)\s+",
    ]

    query = cleaned
    for pattern in prefixes:
        query = re.sub(pattern, "", query, flags=re.IGNORECASE).strip()

    if len(query) < 3:
        query = cleaned

    return query.rstrip("?!.,;:").strip()
