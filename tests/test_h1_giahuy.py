"""H1: edge cases for the Codex-assisted format_sources retained in Lab 7."""

import pytest

from ui.logic import format_sources


def test_empty_sources_returns_empty_caption():
    assert format_sources([]) == "Sources:"


def test_numeric_zero_is_not_an_empty_source_list():
    with pytest.raises(TypeError, match="sources must be a list"):
        format_sources(0)


def test_very_large_source_list_keeps_every_reference():
    sources = [{"id": f"S{i}", "title": "Source"} for i in range(10_000)]
    rendered = format_sources(sources)
    assert rendered.startswith("Sources: S0 — Source; ")
    assert rendered.endswith("S9999 — Source")
    assert rendered.count(" — Source") == 10_000


def test_vietnamese_source_title_is_preserved():
    assert format_sources([{"id": "SV#1", "title": "Thay thẻ sinh viên"}]) == "Sources: SV#1 — Thay thẻ sinh viên"


@pytest.mark.parametrize("bad", [None, "source", {"id": "S1", "title": "Title"}])
def test_wrong_container_type_is_rejected(bad):
    with pytest.raises(TypeError, match="sources must be a list"):
        format_sources(bad)


@pytest.mark.parametrize("bad", [[None], [{"id": "S1"}], [{"id": 0, "title": "Title"}]])
def test_wrong_entry_shape_is_rejected(bad):
    with pytest.raises(ValueError, match="string id and title"):
        format_sources(bad)
