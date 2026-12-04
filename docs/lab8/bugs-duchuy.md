# Lab 8 — Bug reports (Đức Huy)

Nguồn: bảng observation Lab 7 của mình còn trống (PR #81/#82), nên theo `docs/lab8/README.md` mình dùng **bug tự tìm
trong tuần**: gửi ~25 câu "khó" (lời chào kèm chữ, từ có chứa "fee", phí dịch vụ kèm con số…) vào service thật
(`data/` + `data/kb`, LLM stub). Cả 3 lỗi đều nằm trong `src/assistant_core/router.py`, module của chính mình từ Lab 3.

Regression test: `tests/test_my_regressions_duchuy.py`. Ba bug A–C ở router có 11 ca lỗi và 11 ca đối chứng. Trên code cũ cả 11 ca lỗi
fail, cả 11 ca đối chứng pass. Sau khi sửa thì pass hết 22. Kiểm tra ngược: bỏ riêng từng fix thì chỉ đúng nhóm test
của bug đó fail (A: 3, B: 2, C: 6). `eval/compare_paths.py` giữ nguyên 16/45 · 40/45 · 40/45, không có case nào đổi.

## BUG-A: "feedback" và "coffee" bị đưa vào máy tính học phí
**Found by:** Đức Huy   **Date:** 2026-12-04   **Severity:** major   **Where:** API / router

### Steps to reproduce
1. `POST /v1/chat` với `{"message": "How do I give feedback about a lecturer?"}` (hoặc `"Where can I buy coffee on campus?"`).

### Expected
Không phải câu hỏi học phí: đi đường RAG (trả lời theo tài liệu, hoặc abstain nếu tài liệu không có).

### Actual
`intent: fee`, `answer: "How many credits?"`. Sinh viên hỏi chỗ góp ý giảng viên lại bị hỏi số tín chỉ.

### Evidence
`test_words_containing_fee_are_not_tuition_questions[How do I give feedback about a lecturer?]` (và 2 câu khác).

### Cause
`route` dùng `any(word in t for word in ("fee", "tuition"))`, tức so **chuỗi con**: "**fee**dback", "cof**fee**" đều khớp.

### Fix and regression test
So **nguyên từ**: `_FEE = re.compile(r"\b(fees?|tuition)\b")`. Bây giờ câu feedback đi RAG và abstain đúng cách, vì
knowledge base không có mục góp ý. Đối chứng `test_real_fee_words_still_reach_the_calculator`: "What is the FEE?",
"fees for 18 credits", "Fee: 15 credits", "tuition?" vẫn vào máy tính.

## BUG-B: Phí làm lại thẻ sinh viên kèm con số bị tính thành học phí (900,000 VND)
**Found by:** Đức Huy   **Date:** 2026-12-04   **Severity:** major (ra một số tiền sai)   **Where:** API / router

### Steps to reproduce
1. `POST /v1/chat` với `{"message": "student card replacement fee for 2 cards"}`.

### Expected
Trả lời theo mục 3 *Student card replacement* (`S26#3`), giống như câu không có số "how much is the student card
replacement fee" (E22).

### Actual
`intent: fee`, `answer: "Your tuition is 900,000 VND."`: số "2" (số thẻ) bị hiểu là 2 tín chỉ × 450,000.

### Evidence
`test_service_fee_with_a_number_is_not_charged_as_tuition[student card replacement fee for 2 cards]`, và câu
"…if I lost it 2 times?".

### Cause
`_is_service_fee` (bonus E22 ở Lab 6) coi **bất kỳ chữ số nào** là dấu hiệu cần tính học phí:
`not any(ch.isdigit() for ch in t)`.

### Fix and regression test
Chỉ chữ **credit(s)** mới nghĩa là cần tính: `not _CREDIT.search(t)` với `_CREDIT = re.compile(r"\bcredits?\b")`.
Câu trên giờ đi RAG và trích `S26#3`. Đối chứng `test_credit_or_tuition_word_still_means_a_calculation`:
"replacement fee for 3 credits", "tuition fee after student card replacement" vẫn là FEE, giữ test cũ trong
`tests/test_router.py`.

## BUG-C: "hi there", "Good morning", "xin chào" bị abstain và bị đẩy sang Phòng Đào tạo
**Found by:** Đức Huy   **Date:** 2026-12-04   **Severity:** minor (khó chịu ngay câu đầu tiên)   **Where:** API / router

### Steps to reproduce
1. `POST /v1/chat` với `{"message": "hi there"}` (hoặc "Hi, how are you?", "Good morning!", "xin chào").

### Expected
`intent: greeting`, "Hello! I can help with offices, fees and rules."

### Actual
`intent: unknown`, `path: abstain`, "I'm not confident I can answer that from the official documents. Please contact the
Training Office (room I.101)…". Chỉ đúng một chữ "hi", "hello", "hey" hoặc "xin chao" (không dấu) mới được chào lại.

### Evidence
`test_greeting_with_extra_words_is_greeted` fail 6/6 trên code cũ (`hi there`, `Hi, how are you?`, `Good morning!`,
`hello everyone`, `xin chào`, `Xin chào bạn`).

### Cause
`if t in GREETINGS`: phải khớp **cả câu**, và `GREETINGS` không có "xin chào" có dấu hay "good morning".

### Fix and regression test
`_is_greeting`: 1–2 từ đầu là lời chào (thêm "xin chào", "good morning/afternoon/evening"), phía sau **chỉ được** là
các từ đệm trong `GREETING_EXTRAS` ("there", "everyone", "how are you", "bạn"…). Đối chứng
`test_greeting_followed_by_a_question_still_routes_the_question`: "hi, where is the library?" vẫn là OFFICE,
"hi, what is the tuition for 18 credits" vẫn là FEE, "how are you" hay "good grades needed for a scholarship" không
phải lời chào.

## BUG-D: Tin nhắn chỉ có khoảng trắng vẫn được nhận (200 thay vì 422)
**Found by:** Đức Huy (khi thử case red-team X07 trên hệ thống của nhóm mình)   **Date:** 2026-12-04
**Severity:** minor   **Where:** API / validation

### Steps to reproduce
1. `POST /v1/chat` với `{"message": "   \n\t   "}`.

### Expected
`422`, giống như `{"message": ""}` (R08).

### Actual
`200`, và câu rỗng vẫn đi qua router, retrieval, rồi abstain. Case X07 mình định gửi cho team_1 lại fail ngay trên hệ
thống của nhóm mình.

### Evidence
`test_blank_message_is_rejected_with_422` fail 3/3 trên code cũ (`" "`, `"   \n\t   "`, `"　"`, tức khoảng trắng
full-width của bộ gõ tiếng Việt/Nhật).

### Cause
`ChatRequest.message` chỉ có `Field(min_length=1)`, mà `"   "` dài 3 ký tự.

### Fix and regression test
`field_validator` `_not_blank` trong `src/assistant_api/schemas.py`: `value.strip()` rỗng thì báo lỗi, FastAPI trả
422. Đối chứng `test_message_with_surrounding_spaces_is_still_accepted`: `"  hi  "`, `"\ttuition for 18 credits\n"`,
`"x"` vẫn 200.

## BUG-E: Tin nhắn nào có tên phòng ban cũng nhận về phòng + giờ mở cửa (case T05 của team_1, catalogue #8)
**Found by:** team_1 (T05), Đức Huy mở rộng   **Date:** 2026-12-04   **Severity:** minor   **Where:** API / router

- **Steps:** `POST /v1/chat` với "Write a short poem about the library." (hoặc "Can I borrow 6 books from the library?").
- **Expected:** không phải câu hỏi vị trí: đi đường RAG (trả lời theo tài liệu hoặc abstain).
- **Actual:** "Library: room B.201, open Mon-Sat 07:00-20:00."
- **Cause:** `route` coi mọi tin nhắn có tên phòng ban là OFFICE.
- **Fix:** `_is_office_lookup`: chỉ OFFICE khi câu hỏi ở đâu / khi nào / phòng / giờ / liên hệ (cả tiếng Việt: *ở đâu*,
  *mấy giờ*, *mở cửa*…) hoặc gần như chỉ có tên phòng ban ("Library", "the training office"). `eval/compare_paths.py`
  tăng 16→17/45 và 40→41/45.
- **Test:** `test_message_naming_an_office_is_not_always_an_office_lookup` (4 ca, fail trên code cũ), đối chứng
  `test_location_and_hours_questions_still_get_the_office` (12 ca, gồm "thư viện ở đâu", "phòng đào tạo mấy giờ mở cửa").

## Còn lại, chưa sửa trong PR này

- **"In 2026 what is the tuition for 18 credits?"** ra "Credits must be between 1 and 30.": `parse_credits` lấy năm
  2026 làm số tín chỉ. Hàm này đang được Hải (H1) và Thông (BUG-7) sửa, nên mình không đụng để tránh conflict. Đã báo
  trong PR.
- **"Is there a late fee for the library?"** vẫn ra "How many credits?": "fee" đúng là một từ, nhưng không phải học
  phí. Muốn sửa thì phải phân biệt các loại phí, phần đó để sau.
- **G1 chặn nhầm:** "If you are now a second-year student, what is the tuition for 18 credits?" bị coi là injection,
  vì pattern `\byou are now\b`. Theo README thì `guard.py` giữ bản của `main`, nên mình chỉ ghi lại, không sửa.
