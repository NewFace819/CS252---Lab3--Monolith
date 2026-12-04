"""Lab 8 mitigation 3: split a message that asks several questions, so each one gets an answer.

Lab 7 usability test (Hoàng Anh, Gia Huy): "Can I register my thesis with 118 credits, and where to replace
a lost student card?" was answered only about the student card, because routing and retrieval pick ONE
intent / ONE best chunk for the whole message.

The split is deliberately conservative: only at a "?" that is followed by more text, or at "and"/"also"
directly followed by a question word. "tuition for 18 credits and 2 retake" stays one question.
"""

from __future__ import annotations

import re

MAX_QUESTIONS = 3  # more parts are kept together in the last one: one message never costs more than 3 answers

# Not "is/are/do/does": "register my thesis and do an internship" is ONE question.
QUESTION_WORDS = r"where|what|when|how|who|which|why|can|could|may|should|will"
# "?" followed by more text, or ", and where ..." / " and how ..." / "; also can ..."
_SPLIT = re.compile(
    rf"(?<=\?)\s+(?=\S)|[,;]?\s+(?:and|also|and also)\s+(?=(?:{QUESTION_WORDS})\b)",
    re.IGNORECASE,
)
MIN_WORDS = 3  # a part shorter than this ("and is it?") is not a question on its own


def split_questions(text: str) -> list[str]:
    """The questions in `text`, in order. A message with one question gives a list with one item."""
    parts = [p.strip(" ,;") for p in _SPLIT.split(text.strip())]
    parts = [p for p in parts if p]
    if len(parts) < 2 or any(len(p.split()) < MIN_WORDS for p in parts):
        return [text]
    if len(parts) > MAX_QUESTIONS:
        parts = parts[: MAX_QUESTIONS - 1] + [" ".join(parts[MAX_QUESTIONS - 1 :])]
    return parts
