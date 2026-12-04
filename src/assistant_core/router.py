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


def route(text: str, office_names: set[str]) -> Intent:
    """GREETING / FEE / OFFICE, otherwise RULE (the service turns a miss into UNKNOWN)."""
    t = text.lower().strip().rstrip("?!.")
    if _is_greeting(t):
        return Intent.GREETING
    if _FEE.search(t) and not _is_service_fee(t):
        return Intent.FEE
    if any(name.lower() in t for name in office_names):
        return Intent.OFFICE
    return Intent.RULE
