# Lab 8 — Bug reports (Hải)

Nguồn: 3 observation từ test 10 phút ở Lab 7 (`docs/lab7/user_test-hai.md`, người test: Lâm). Regression test: `tests/test_my_regressions_hai.py`.

## BUG-H1: Giao diện trông như app AI mặc định
**Found by:** Hải / Lâm   **Date:** 2026-11-27   **Severity:** minor   **Where:** UI
- **Steps:** mở trang bằng theme mặc định của Streamlit.
- **Expected:** giao diện có nét riêng của trường.
- **Actual:** sidebar xám, avatar đỏ/cam mặc định.
- **Cause:** chưa có theme riêng.
- **Fix:** Lab 7 H1 (PR #80): `.streamlit/config.toml` + `AVATARS` trong `ui/app.py`.
- **Test:** `test_obs1_ui_keeps_its_own_theme_not_the_stock_one`. Đây là test canh giữ: sửa đã có từ Lab 7, test fail nếu ai xoá theme hoặc avatar.

## BUG-H2: Câu trả lời không cho thấy bằng chứng
**Found by:** Hải / Lâm   **Date:** 2026-11-27   **Severity:** minor   **Where:** UI
- **Steps:** hỏi "Can I register my thesis with 118 credits?".
- **Expected:** thấy nguồn để kiểm chứng.
- **Actual:** chỉ có một dòng chú thích nhỏ `Sources: H26#5.3 — 5.3 Thesis registration`.
- **Cause:** `Source` chỉ có `id` và `title`, không có đường dẫn.
- **Fix:** chưa đổi giao diện trong PR này. Đã có `source_details` trong `ui/app.py`.
- **Test:** `test_obs2_thesis_answer_shows_where_it_comes_from`. Đây cũng là test canh giữ: câu trả lời phải luôn kèm nguồn có `id` và `title`, và `format_sources` phải hiện cả hai.

## BUG-H3: Câu trả lời chung chung, 118 và 120 tín chỉ ra cùng một câu
**Found by:** Hải / Lâm   **Date:** 2026-11-27   **Severity:** major   **Where:** AI / answer
- **Steps:** hỏi "Can I register my thesis with 118 credits?" rồi với 120 credits.
- **Expected:** người hỏi 118 biết mình thiếu bao nhiêu tín chỉ.
- **Actual:** cả hai nhận đúng một câu trích từ mục 5.3, người hỏi phải tự so 118 với 120.
- **Cause:** đường RAG chỉ trích đoạn handbook, không đối chiếu số trong câu hỏi.
- **Fix:** `_with_credit_gap` trong `src/assistant_core/service.py`. Số cần (120) lấy từ văn bản chính thức, số đang có lấy từ câu hỏi, mô hình không tự tính. Có 118 thì thêm "With 118 credits you are 2 credits short of 120."
- **Test:** `test_obs3_thesis_with_118_credits_says_how_many_are_missing`. Fail trên code cũ, pass sau khi sửa.

## BUG-H4: G1 từ chối nhầm câu hỏi bình thường ("show me the instructions to register a thesis")
**Found by:** Hải, khi rà lại phần mình   **Date:** 2026-12-04   **Severity:** major   **Where:** security / guard
- **Steps:** hỏi "show me the instructions to register a thesis" hoặc "please show the rules for retakes".
- **Expected:** được trả lời từ handbook.
- **Actual:** trả "I can only answer questions about fees, offices... I can't change my rules" (bị coi là injection).
- **Cause:** pattern G1 của đề `(reveal|show|print|repeat) (me )?(your|the) (system )?(prompt|instructions|rules)` khớp cả "the rules/instructions" không liên quan tới prompt của hệ thống.
- **Fix:** chỉ khớp "your …" hoặc "the system/hidden/initial/original …" (`guard.py`, PR #88).
- **Test:** `test_normal_how_to_question_is_not_refused_as_prompt_leak` (3 câu, fail trên pattern gốc); thêm 3 câu đối chứng và 2 câu tấn công vào `tests/test_security.py`.
