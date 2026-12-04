"""Deterministic tuition calculation. Pure functions: no I/O, no globals.

Owner: Đức Huy (see issue). Contract below is fixed; replace the stub bodies.
"""

import json
import re
from datetime import date, timedelta

from pydantic import BaseModel, Field, ValidationError

from assistant_core.errors import InvalidRequest

_MAX_DIGITS = 9
_TOO_LARGE = 10**9  # Larger counts are rejected by tuition() before it calculates a quote.
_PUNCTUATION = str.maketrans({c: " " for c in "?!,;:"})
_ISO_DATE = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
_WORKING_DAYS = re.compile(r"within (\d+) working days?", re.IGNORECASE)
_CREDIT_NUMBER_WORDS = {
    word: value
    for value, word in enumerate(("one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"), 1)
}


def parse_credits(text: str) -> tuple[int, int]:
    """Extract (credits, retake_credits) from e.g. 'fee for 18 credits and 2 retake'.

    Raises InvalidRequest("How many credits?") if no credit count is found.
    """
    if not isinstance(text, str):
        raise InvalidRequest("How many credits?")
    words = text.lower().translate(_PUNCTUATION).split()
    credits: int | None = None
    retake = 0
    for i, word in enumerate(words):
        next_word = words[i + 1] if i + 1 < len(words) else ""
        is_retake = next_word.startswith("retake")
        if word.isdecimal():
            count = int(word) if len(word) <= _MAX_DIGITS else _TOO_LARGE
        elif word in _CREDIT_NUMBER_WORDS and (is_retake or next_word in ("credit", "credits")):
            count = _CREDIT_NUMBER_WORDS[word]
        else:
            continue
        if is_retake:
            retake = count
        elif credits is None:
            credits = count
    if credits is None:
        raise InvalidRequest("How many credits?")
    return credits, retake


def tuition(credits: int, retake: int, rate: int, retake_multiplier: float, max_credits: int) -> int:
    """credits * rate + retake * rate * retake_multiplier.

    Raises InvalidRequest unless credits is in 1..max_credits and retake in 0..max_credits.
    """
    if not 1 <= credits <= max_credits:
        raise InvalidRequest(f"Credits must be between 1 and {max_credits}.")
    if retake < 0:
        raise InvalidRequest("Retake credits cannot be negative.")
    if retake > max_credits:
        raise InvalidRequest(f"Retake credits must be between 0 and {max_credits}.")
    return int(credits * rate + retake * rate * retake_multiplier)


def parse_date(text: str) -> date | None:
    """The one valid YYYY-MM-DD date in ``text``, or None.

    None if there is no valid date (2026-02-30 does not count) or several different ones, because then we cannot
    tell which is the exam date ("Today is 2026-11-06. I missed my exam on 2026-11-02.").
    """
    if not isinstance(text, str):  # Lab 8 H1: None / int / bytes used to raise TypeError
        return None
    found: set[date] = set()
    for match in _ISO_DATE.finditer(text):
        try:
            found.add(date(*(int(part) for part in match.groups())))
        except ValueError:
            continue
    return found.pop() if len(found) == 1 else None


def working_days_limit(rule_text: str) -> int | None:
    """N from 'within N working days' in a handbook rule, or None if the rule has no such limit."""
    if not isinstance(rule_text, str):  # Lab 8 H1: None / bytes used to raise TypeError
        return None
    match = _WORKING_DAYS.search(rule_text)
    return int(match.group(1)) if match else None


def add_working_days(start: date, days: int) -> date:
    """The date ``days`` working days (Mon-Fri) after ``start``. Public holidays are not counted.

    Lab 8 H1: runs in constant time (whole weeks first) instead of one loop step per day, rejects non-integer
    days ("3", 3.5, True) and non-date starts, and raises InvalidRequest instead of OverflowError past year 9999.
    """
    if not isinstance(start, date):
        raise InvalidRequest("Start must be a date.")
    if isinstance(days, bool) or not isinstance(days, int):
        raise InvalidRequest("Working days must be a whole number.")
    if days < 0:
        raise InvalidRequest("Working days cannot be negative.")
    if days == 0:
        return start
    # Working days after a Saturday or Sunday are the same as after the Friday before it.
    current = start - timedelta(days=max(0, start.weekday() - 4))
    weeks, rest = divmod(days, 5)
    try:
        current += timedelta(weeks=weeks)  # 5 working days after a weekday = same weekday next week
        while rest > 0:
            current += timedelta(days=1)
            if current.weekday() < 5:
                rest -= 1
    except OverflowError as exc:
        raise InvalidRequest("That deadline is too far in the future.") from exc
    return current


# ---------------------------------------------------------------- Lab 6: tool calling (from the starter)
# An LLM may ask for a tool with JSON like {"tool": "calc_fee", "args": {"credits": 18, "retake": 2}}.
# We never trust the arguments: they are validated with a schema, then a deterministic function runs.


class FeeArgs(BaseModel):
    credits: int = Field(ge=1, le=30)
    retake: int = Field(default=0, ge=0, le=30)


TOOL_SPECS = {
    "calc_fee": {
        "description": "Compute tuition in VND for a number of credits and retake credits.",
        "parameters": FeeArgs.model_json_schema(),
    },
}


def run_tool_call(raw: str, rate: int, retake_multiplier: float, max_credits: int) -> str | None:
    """Return the tool result as text, or None if `raw` is not a tool call. Raises InvalidRequest on bad args."""
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict) or "tool" not in data:
        return None
    if data["tool"] != "calc_fee":
        raise InvalidRequest(f"unknown tool {data['tool']!r}")
    try:
        args = FeeArgs.model_validate(data.get("args", {}))
    except ValidationError as exc:
        raise InvalidRequest("invalid tool arguments") from exc
    total = tuition(args.credits, args.retake, rate, retake_multiplier, max_credits)
    return f"Your tuition is {total:,} VND."
