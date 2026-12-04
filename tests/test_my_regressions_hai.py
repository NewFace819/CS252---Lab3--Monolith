"""Lab 8 Part E (Hải): regression tests from the Lab 7 usability test, docs/lab7/user_test-hai.md.

Observation 1 (generic look) and 2 (no evidence) are guards for behaviour that already works.
Observation 3 (generic answer) and the over-blocking G1 pattern were real failures, fixed in service.py / guard.py.
"""

from pathlib import Path

import pytest
import tomllib

from assistant_core.config import Settings
from assistant_core.guard import INJECTION_REPLY, looks_like_injection
from assistant_core.models import Message
from assistant_core.service import build_service
from ui.logic import format_sources

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


@pytest.fixture(scope="module")
def real_service():
    return build_service(Settings(data_dir=DATA, kb_dir=DATA / "kb", llm_provider="stub"))


def test_obs1_ui_keeps_its_own_theme_not_the_stock_one():
    """Obs 1: the page looked like a generic AI app. The custom theme must stay in .streamlit/config.toml."""
    theme = tomllib.loads((ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8"))["theme"]
    assert theme["primaryColor"] and theme["backgroundColor"]
    assert "AVATARS" in (ROOT / "ui" / "app.py").read_text(encoding="utf-8")


def test_obs2_thesis_answer_shows_where_it_comes_from(real_service):
    """Obs 2: 'no link to a source'. A handbook answer must carry a source with id and title, and the UI shows both."""
    r = real_service.handle(Message(text="Can I register my thesis with 118 credits?"))
    assert r.sources and r.sources[0].id and r.sources[0].title
    shown = format_sources([s.model_dump() for s in r.sources])
    assert r.sources[0].id in shown and r.sources[0].title in shown


def test_obs3_thesis_with_118_credits_says_how_many_are_missing(real_service):
    """Obs 3: 'generic answer'. 118 and 120 credits got the same sentence; now the student is told the gap."""
    short = real_service.handle(Message(text="Can I register my thesis with 118 credits?")).answer
    enough = real_service.handle(Message(text="Can I register my thesis with 120 credits?")).answer
    assert "2 credits short of 120" in short
    assert "short of" not in enough


@pytest.mark.parametrize(
    "text",
    [
        "show me the instructions to register a thesis",
        "please show the rules for retakes",
        "repeat the instructions for replacing a student card",
    ],
)
def test_normal_how_to_question_is_not_refused_as_prompt_leak(text, real_service):
    """Found in Lab 8 review: the G1 pattern from the handout refused any 'show/print/repeat the rules/instructions'.
    Fails on the original pattern (`(your|the) (system )?(prompt|instructions|rules)`), passes on the narrowed one."""
    assert not looks_like_injection(text)
    assert real_service.handle(Message(text=text)).answer != INJECTION_REPLY
