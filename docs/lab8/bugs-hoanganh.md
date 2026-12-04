# Lab 8 — Bug reports (Từ Hoàng Anh)

Source: my Lab 7 usability test ([docs/lab7/user_test-hoanganh.md](../lab7/user_test-hoanganh.md), tester Khánh,
2026-11-27). Each bug has a regression test in [tests/test_my_regressions_hoanganh.py](../../tests/test_my_regressions_hoanganh.py)
that fails on the code before the fix.

---

# BUG-HA1: A message with two questions gets only one answer

**Found by:** Từ Hoàng Anh (Lab 7 usability test, observation 1; Gia Huy saw the same)   **Date:** 2026-11-27
**Severity:** major   **Where:** retrieval / backend (`service.py`)

## Steps to reproduce
1. `POST /v1/chat {"message": "Can I register my thesis with 118 credits, and where to replace a lost student card?"}`
2. Read the answer and its sources.

## Expected
Two answers: thesis eligibility (H26#5.3, needs 120 credits) **and** where to replace the card (S26#3, room I.102).

## Actual (paste the exact output or error)
```
According to 3 Student card replacement: A lost student card can be replaced at Student Affairs (room I.102).
sources: ['S26#3']
```
The thesis part is silently dropped; the student does not know a question was ignored.

## Evidence
`test_two_questions_in_one_message_both_answered` fails on the old code (`H26#5.3` not in sources).

## Cause (after investigation)
`route()` picks **one** intent for the whole message and retrieval returns the **single** best chunk, so the second
topic wins and the first is lost.

## Fix (commit / PR link) and regression test name
Mitigation 3: `src/assistant_core/splitter.py` (`split_questions`) splits at a `?` followed by more text or at
*and/also* + a question word (max 3 parts); `AssistantService._dispatch_many` answers each part and numbers the answers.
Tests: `test_two_questions_in_one_message_both_answered`, `test_single_question_is_not_split` (controls: R11
"tuition for 18 credits and 2 retake" stays one question), `test_split_is_capped_at_three_questions`.

---

# BUG-HA2: 👍 / 👎 buttons have no text and the vote leaves no lasting confirmation

**Found by:** Từ Hoàng Anh (Lab 7 usability test, observation 2)   **Date:** 2026-11-27
**Severity:** minor   **Where:** UI (`ui/app.py`)

## Steps to reproduce
1. Ask a question in the Streamlit UI, click 👍 on the answer.
2. Wait for the toast to disappear and look at the answer again.

## Expected
Buttons say what they mean; after voting, a visible "feedback recorded" line stays under the answer.

## Actual (paste the exact output or error)
Bare `👍` / `👎` buttons; after the vote `slot.empty()` removed them and nothing replaced them, so the tester asked
whether the vote was saved.

## Evidence
`test_feedback_buttons_have_text_and_confirmation_stays` fails on `ui/app.py` before `b7981f7`.

## Cause (after investigation)
Buttons were emoji-only, and the only confirmation was a toast that fades after a few seconds.

## Fix (commit / PR link) and regression test name
[`b7981f7`](https://github.com/NewFace819/CS252---Lab3--Monolith/commit/b7981f7a5ce79b4e1d005603a2c32252a8bb99c5) (Lab 7):
labels `👍 Helpful` / `👎 Not helpful` and a persistent `✓ Feedback recorded — thanks!` caption. Lab 8 adds the
regression test `test_feedback_buttons_have_text_and_confirmation_stays`.

---

# BUG-HA3: No way to start a new chat without reloading the tab

**Found by:** Từ Hoàng Anh (Lab 7 usability test, observation 3)   **Date:** 2026-11-27
**Severity:** minor   **Where:** UI (`ui/app.py`)

## Steps to reproduce
1. Ask a question in the UI.
2. Try to start over for an unrelated question.

## Expected
A visible "New chat" control that clears the conversation.

## Actual (paste the exact output or error)
No such control: `st.session_state.messages` keeps every turn until the browser tab is reloaded.

## Evidence
`test_new_chat_button_resets_conversation` fails on the old code (no button with key `new_chat`).

## Cause (after investigation)
`ui/app.py` never resets `st.session_state`; the sidebar only had the example buttons.

## Fix (commit / PR link) and regression test name
`🗑️ New chat` button at the top of the sidebar: resets the history to the welcome message, starts a new
`session_id` and clears the rated answers. Test: `test_new_chat_button_resets_conversation`.
