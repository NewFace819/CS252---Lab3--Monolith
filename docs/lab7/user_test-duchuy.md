# Lab 7 homework — 10-minute usability test (Đức Huy, npdwuy)

Tester (not in your team, first name only): TODO  Date: TODO
Task you gave them: "Find out if you can register your thesis with 118 credits, and where to replace a lost student card."

Rule: do not help or explain. Watch and write down what happens.

<!-- TODO (Đức Huy): điền sau khi test thật với 1 người ngoài nhóm. Không điền khi chưa test.
     Phần "Walkthrough trước khi test" bên dưới KHÔNG phải quan sát người dùng, đừng chép vào bảng này. -->

| # | What the tester did or said | What they expected | Why the system/UI caused it | Fix idea |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |

The one change we made (commit link): see the walkthrough below (made before the real test, see note)
Before / after screenshot: `img/duchuy-before.png` → `img/duchuy-after.png`

---

## Walkthrough trước khi test (AI, không phải người test thật)

> **Không phải quan sát người dùng.** Claude Code tự chạy task của đề trên UI (cả 2 server local, `LLM_PROVIDER=stub`,
> Chromium headless 1280×900) và thử các cách hỏi một sinh viên lần đầu có thể gõ. Mục đích: tìm sẵn chỗ dễ hỏng để
> buổi test thật có cái để so sánh. Ba dòng trên bảng chính vẫn phải lấy từ buổi test 10 phút với 1 người ngoài nhóm.

| # | Thử gì | Thấy gì | Vì sao UI/hệ thống gây ra | Ý sửa |
|---|---|---|---|---|
| W1 | "Can I register my thesis with 118 credits?" (và "i have 118 credits, can i do my thesis", "thesis 118 credits") | Trả lời đúng quy định "at least 120 accumulated credits and a cumulative GPA of at least 2.0" + nguồn H26#5.3, nhưng **không nói thẳng "No"**: người dùng phải tự so 118 với 120 | Path `llm` chỉ trích quy định, không áp con số trong câu hỏi vào quy định | Backend: trả lời "No — you need 120, you have 118" khi câu hỏi có số tín chỉ (ngoài `ui/`, chưa sửa) |
| W2 | Dán nguyên task 1 câu: "Find out if you can register your thesis with 118 credits, and where to replace a lost student card." | Chỉ trả lời phần thẻ sinh viên (Student Affairs, room I.102), **bỏ qua phần luận văn**, không báo là bỏ | Router chọn 1 intent cho mỗi tin nhắn | Đã có gợi ý "Ask one question per message" ở màn hình đầu (fix của Gia Huy), không sửa trùng |
| W3 | Tắt API rồi hỏi "Can I register my thesis with 118 credits?" | Banner đỏ "Start it with: uvicorn assistant_api.main:create_app --factory" và câu trả lời "Cannot reach the assistant. Is the backend running?" | Thông báo viết cho developer: sinh viên không biết "backend" hay `uvicorn` là gì và không có bước tiếp theo làm được (PAIR *Errors + Graceful Failure*) | **Đã sửa**, xem bên dưới |

Hai câu hỏi tách riêng ("where can I replace a lost student card", "lost student card", "student card lost where to go")
đều ra đúng "Student Affairs (room I.102)" + nguồn S26#3.

### Thay đổi đã làm (W3)

Commit [`d56001d`](https://github.com/NewFace819/CS252---Lab3--Monolith/commit/d56001d) — `ui/app.py`, `ui/api_client.py`, test `tests/test_ui_duchuy.py`:

- Banner đầu trang: "The assistant is offline right now, so it cannot answer questions. Please try again in a minute.
  For urgent questions, ask the Training Office (room I.101)." Lệnh `uvicorn` chuyển vào expander thu gọn "For developers".
- Câu trả lời khi không gọi được API: "The assistant is offline right now (its backend server is not answering). Please
  try again in a minute, or ask the Training Office (room I.101)." Vẫn có chữ "backend" vì test của thầy
  (`tests/test_ui.py`) kiểm tra chữ đó.
- Kiểm tra: `pytest -q` 307 passed, `ruff check .` và `ruff format --check .` sạch; bật lại API thì banner và expander
  biến mất, câu hỏi luận văn vẫn trả lời bình thường.

| Trước | Sau |
|---|---|
| ![before](img/duchuy-before.png) | ![after](img/duchuy-after.png) |

**Lưu ý:** đề yêu cầu sửa 1 trong 3 chỗ **người test thật** hiểu sai. Fix này làm trước buổi test. Nếu người test thật
cũng gặp lỗi tương tự (hỏi khi API tắt, hoặc thấy thông báo lỗi khó hiểu) thì ghi dòng đó vào bảng chính và giữ fix này;
nếu không, chọn 1 trong 3 quan sát thật để sửa và thay ảnh trước/sau.
