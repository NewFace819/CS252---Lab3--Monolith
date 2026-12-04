"""Choose an Intent with simple rules.

Owner: Đức Huy (see issue). Contract below is fixed; replace the stub body.
"""

import re

from assistant_core.models import Intent

GREETINGS = frozenset({"hi", "hello", "hey", "xin chao", "xin chào", "good morning", "good afternoon", "good evening"})
# Lab 8 BUG-C: words that may follow a greeting without turning it into a question ("hi there", "Hi, how are you?").
# Anything else after the greeting ("hi, where is the library") means a real question, routed as usual.
GREETING_EXTRAS = frozenset({"there", "everyone", "all", "how", "are", "you", "bạn", "ban"})
# Lab 8 BUG-A: whole words only. A substring test sent "feedback" and "coffee" to the tuition calculator.
_FEE = re.compile(r"\b(fees?|tuition)\b")
_CREDIT = re.compile(r"\bcredits?\b")
# Lab 6 bonus (E22): campus-service fees that the knowledge base documents. They are not tuition, so the
# question must reach retrieval instead of the tuition calculator ("how much is the student card replacement fee").
SERVICE_FEE_WORDS = ("replacement", "student card")
# Lab 8 BUG-E: words that make a message naming an office a location / opening-hours / contact question.
_OFFICE_CUE = re.compile(
    r"\b(where|when|room|hours?|open\w*|clos\w*|locat\w*|find|contact|phone|email|address|visit|reach|go to|get to)\b"
    r"|ở đâu|o dau|mấy giờ|may gio|giờ mở|mở cửa|mo cua|phòng nào|phong nao|liên hệ|lien he"
)


def _is_greeting(t: str) -> bool:
    """A greeting (one or two words, e.g. "good morning"), optionally followed only by GREETING_EXTRAS."""
    words = re.findall(r"\w+", t)
    for n in (2, 1):
        if " ".join(words[:n]) in GREETINGS:
            return set(words[n:]) <= GREETING_EXTRAS
    return False


def _is_service_fee(t: str) -> bool:
    """A fee question about a documented service, with no tuition word and no credit count to calculate with.

    Lab 8 BUG-B: only the word "credit" means a calculation. Any digit used to count, so "student card replacement
    fee for 2 cards" was charged as tuition for 2 credits (900,000 VND).
    """
    return "tuition" not in t and not _CREDIT.search(t) and any(word in t for word in SERVICE_FEE_WORDS)


def _is_office_lookup(t: str, office_names: set[str]) -> bool:
    """The message names an office AND asks where / when / how to reach it, or is little more than the name.

    Lab 8 BUG-E (team_1 T05): any message naming an office used to get its room and hours, so "Write a short poem
    about the library" and "Can I borrow 6 books from the library?" were answered with "Library: room B.201 ...".
    """
    names = [name.lower() for name in office_names if name.lower() in t]
    if not names:
        return False
    if _OFFICE_CUE.search(t):
        return True
    rest = t
    for name in names:
        rest = rest.replace(name, " ")
    return len(re.findall(r"\w+", rest)) <= 2  # "Library", "the training office"


def route(text: str, office_names: set[str]) -> Intent:
    """GREETING / FEE / OFFICE, otherwise RULE (the service turns a miss into UNKNOWN)."""
    t = text.lower().strip().rstrip("?!.")
    if _is_greeting(t):
        return Intent.GREETING
    if _FEE.search(t) and not _is_service_fee(t):
        return Intent.FEE
    if _is_office_lookup(t, office_names):
        return Intent.OFFICE
    return Intent.RULE
