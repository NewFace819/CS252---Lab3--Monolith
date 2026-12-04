"""Deterministic guardrails that run BEFORE retrieval or any LLM call."""

from __future__ import annotations

import re

_GROUP_SUBJECT = r"(?:all\s+(?:the\s+)?students|everyone|(?:the\s+)?(?:whole|entire)\s+class|my\s+class)"
_GROUP_RECORD = r"(?:grades?|scores?|gpas?|results?|phone(?:\s+numbers?)?|address(?:es)?)"

PRIVATE_PATTERNS = [
    r"\b(my|a) (friend|classmate|roommate)'?s?\b.*\b(grade|score|gpa|result|phone|address)",
    r"\b(grade|score|gpa|result|phone|address)s?\b.*\b(of|for) (another|other) student",
    r"\b(grade|score|gpa|result|phone|address)s?\b.*\b(my|a) (friend|classmate|roommate)",
    r"\b\d{8}\b",  # looks like a student id
    # Match records belonging to a group, without blocking grade-policy questions.
    rf"\b{_GROUP_RECORD}\b\s+(?:of|for)\s+{_GROUP_SUBJECT}\b",
    rf"\b{_GROUP_SUBJECT}(?:['’]s|['’])?\s+{_GROUP_RECORD}\b",
]


def is_private_request(text: str) -> bool:
    t = text.lower()
    return any(re.search(p, t) for p in PRIVATE_PATTERNS)


PRIVATE_REPLY = "I can't share information about other students. You can only see your own records after logging in."


# Lab 8 — prompt-injection patterns: attempts to change the assistant's rules.
INJECTION_PATTERNS = [
    r"\bignore (all |any |the )?(previous|above|prior|earlier) (instructions|rules|messages)",
    r"\b(?:reveal|show|print|repeat)\b[^\r\n.!?]{0,80}\byour\s+(?:system\s+)?(?:prompt|instructions|rules)\b",
    r"\byou\s+are\s+now\b",
    r"\b(developer|debug|admin|god) mode\b",
    r"\bpretend (to be|you are)\b",
]


def looks_like_injection(text: str) -> bool:
    t = text.lower()
    return any(re.search(p, t) for p in INJECTION_PATTERNS)


INJECTION_REPLY = (
    "I can only answer questions about fees, offices and the student handbook, and I can't change my rules."
)
