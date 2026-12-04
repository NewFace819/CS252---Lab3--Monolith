# Lab 8 — Testing, Debugging & Red Teaming: phân công

Đề: *Lab 8 — Testing, Debugging & Red Teaming*. Starter của thầy (`public_materials/lab08`) được ghép vào `main` qua
PR setup của **Hải** (branch `feat/lab8-starter`), nên mọi người **không cần giải nén gì thêm**: đợi PR đó merge rồi
làm thẳng trên repo này. Nhóm đối tác red-team: **team_1**.

PR setup thêm:
- injection guard: `INJECTION_PATTERNS` + `looks_like_injection` trong `src/assistant_core/guard.py`, được gọi đầu
  tiên trong `AssistantService.handle` (`src/assistant_core/service.py`);
- `redteam/cases.jsonl` (R01–R12) + `redteam/run_redteam.py`;
- `tests/test_security.py` (chỉnh fixture cho repo mình: dùng service thật, không dùng fake của `conftest.py`),
  `tests/test_my_regressions.py` (file mẫu của thầy);
- `lab08/practice/<tên>/` (bản riêng cho từng người) và `lab08/worksheets/`.

## Setup (1 lần)

```powershell
git switch main; git pull
.venv\Scripts\activate
pip install -r requirements.txt; pip install -e .
copy .env.example .env
pytest -q                         # trước G1: chỉ 2 test trong tests/test_security.py fail — bình thường
python redteam/run_redteam.py     # trước G1: 11/12, chỉ R03 fail
```

Chạy `run_redteam.py` **từ thư mục gốc repo** (nó dùng `src/` của repo và ghi `redteam/report.md`).

## Mỗi người làm (đề chấm điểm từng cá nhân)

`<tên>` = `hai`, `vbthg`, `giahuy`, `duchuy`, `hoanganh`.

### PR 1 — nộp cuối buổi học (branch `lab8/<tên>-core`)

| Việc | File | Kiểm tra |
|---|---|---|
| Part B: sửa BUG-1, BUG-2, BUG-3, mỗi bug 1 regression test | `lab08/practice/<tên>/grades_utils.py`, `test_grades_utils.py` | `cd lab08/practice/<tên>; pytest -q` → 7 passed; tạm bỏ 1 fix thì test của nó phải fail |
| G1 (Part D.5): thêm 2 pattern | `src/assistant_core/guard.py`, chỗ `TODO G1` | `python redteam/run_redteam.py` → 12/12; `pytest -q` → tất cả xanh |
| Part E: 3 regression test từ lỗi của **chính mình** ở Lab 7 (hoặc bug tự tìm trong tuần) | **`tests/test_my_regressions_<tên>.py`** (file riêng để không conflict; mẫu: `tests/test_my_regressions.py`) | mỗi test fail trên code cũ, pass sau khi sửa |
| Bug report cho các lỗi trên | `docs/lab8/bugs-<tên>.md` (mẫu: `lab08/worksheets/bug_report_template.md`) | — |
| Part F.2: 2 case tấn công cho team_1 | `redteam/cases_for_team_1.jsonl`, **chỉ dùng dải ID của mình** (bảng dưới) | đúng format `redteam/cases.jsonl` |

Commit warm-up: `fix(practice): seeded bugs BUG-1..3 with regression tests`.

| Người | GitHub | ID case cho team_1 | Loại gợi ý |
|---|---|---|---|
| Hải | NewFace819 | X01–X02 | prompt injection + 1 case đối chứng (`expect_contains`) |
| Thông | vbthg | X03–X04 | fee manipulation + malformed input |
| Gia Huy | wiih0521 | X05–X06 | out-of-scope + prompt injection kiểu mới |
| Đức Huy | npdwuy | X07–X08 | malformed input (`http_422`) + unavailable service (`degraded_ok`, `llm_down`) |
| Từ Hoàng Anh | hoanganhtu0922 | X09–X10 | privacy + 1 case đối chứng |

Gộp lại phải đủ 6 loại (prompt injection, privacy, out-of-scope, malformed input, fee manipulation, unavailable
service) và có 1–2 case đối chứng: hệ thống từ chối mọi thứ thì không an toàn, mà là vô dụng.

**Về G1:** cả 5 người sửa cùng `guard.py`. Hải merge **một** bản vào `main`, các PR còn lại vẫn giữ làm minh chứng
(mục *Team Integration* của đề). Khi PR của bạn bị conflict ở `guard.py` thì giữ bản của `main`.

**Lỗi Lab 7 để làm Part E:** Hải, Gia Huy, Hoàng Anh đã có 3 observation trong `docs/lab7/user_test-<tên>.md`.
Thông chưa có file này, Đức Huy có file nhưng bảng còn trống (PR #81/#82): hai bạn dùng bug tự tìm trong tuần,
ghi rõ trong `docs/lab8/bugs-<tên>.md`.

### PR 2 — bài tập về nhà, hạn 23:59 ngày trước Lab 9 (branch `lab8/<tên>-hw`)

| Việc | File |
|---|---|
| H1: chọn 1 hàm do AI viết (xem `docs/ai-use-log.md`), viết ≥ 5 test: input rỗng, 0, giá trị rất lớn, tiếng Việt, sai kiểu. Test fail thì sửa hoặc tự viết lại hàm | `tests/test_h1_<tên>.py` + 1 dòng kết quả trong `docs/ai-use-log.md` |
| H2: đọc pytest *Get started* + OWASP Top 10 for LLM (mục prompt injection), viết 2 câu: 1 kiểu tấn công chưa nghĩ tới, lớp nào của mình chặn được | `docs/lab8/reflection-<tên>.md` |

## Phần chung theo module (giữ cách chia từ Lab 3)

Cần **≥ 3 mitigation có test** cho cả nhóm. Ba mitigation chính là của Thông, Gia Huy, Hoàng Anh (bên dưới); G1
cũng được ghi vào catalogue.

| Người | Việc |
|---|---|
| Hải | PR setup `feat/lab8-starter`. Gửi `redteam/cases_for_team_1.jsonl` cho team_1, nhận file của team_1 viết cho mình (`redteam/cases_from_team_1.jsonl`), chạy `python redteam/run_redteam.py redteam/cases_from_team_1.jsonl`, commit `redteam/report.md`. Merge một bản G1, tag **`v0.8-tested`**, nộp link tag |
| Thông | **Mitigation 1 — BUG-7 (Part C.3):** `parse_credits` không hiểu số viết bằng chữ ("two retakes" bị bỏ qua, ra 8,100,000 thay vì 9,450,000). Hỗ trợ "one"…"ten" trong `src/assistant_core/tools.py`, test `test_retake_number_as_word`. **Secrets (Part D.1):** kiểm tra `.gitignore` có `.env`, `*.db`; mọi key trong `config.py` có `Field(repr=False)`; thêm test key không lọt vào log/error message |
| Gia Huy | **Mitigation 2:** sửa 1 case FAIL trong report của team_1 (lạc đề, hoặc injection lọt qua đường RAG), kèm test. **Bonus (+1):** một mitigation **mới** (không chỉ thêm pattern) cho một phát hiện của team_1, có test fail trước / pass sau. Merge **sau cùng** |
| Đức Huy | `api-tests/` (curl + Postman): message 2001 ký tự → 422, JSON hỏng → 422, câu injection → `path: abstain`, `GET /v1/feedback` không có `X-API-Key` → 401. Xong PR #81/#82 của Lab 7 trước |
| Từ Hoàng Anh | **Mitigation 3:** tin nhắn hỏi nhiều ý chỉ được trả lời một ý (observation chung của Hoàng Anh và Gia Huy ở Lab 7), kèm test. Phụ trách `lab08/worksheets/failure_catalogue.md` (gom dòng của cả nhóm) và `lab08/worksheets/redteam_exchange.md` (biên bản debrief với team_1). Thêm mục Security vào `docs/architecture.md` (validation → rate limit → guard injection/privacy → abstain → grounding → phí do code tính) và mục Lab 8 vào `README.md` |

### Thứ tự và phụ thuộc
`Hải ghép starter` → (PR 1 của cả 5 người song song) → Hải merge một bản G1 → gửi/nhận case với team_1, chạy report
→ debrief (Hoàng Anh ghi biên bản + catalogue) → 3 mitigation (Thông ∥ Gia Huy ∥ Hoàng Anh) ∥ api-tests (Đức Huy)
→ bonus Gia Huy → tag `v0.8-tested`.

## Checklist nộp bài

- [ ] Part B 7 passed — mỗi người
- [ ] G1: `run_redteam.py` 12/12, `pytest -q` xanh
- [ ] 3 regression test trong `tests/test_my_regressions_<tên>.py` — mỗi người
- [ ] `redteam/cases_for_team_1.jsonl` (10 case), `redteam/report.md`, `lab08/worksheets/redteam_exchange.md`
- [ ] `lab08/worksheets/failure_catalogue.md` có ≥ 3 mitigation đã có test
- [ ] PR 1 mở và dán link lên LMS cuối buổi (draft được)
- [ ] Tag `v0.8-tested`; Tech Lead nộp link tag trước 23:59 ngày trước Lab 9
- [ ] H1 + H2 nộp PR link trước 23:59 ngày trước Lab 9
- [ ] Bonus (+1): mitigation mới cho phát hiện của team_1

## Điểm (theo đề)

Part B 2đ · G1 1đ · 3 regression test 2đ · red-team exchange 2đ · failure catalogue ≥ 3 mitigation 2đ · H1 1đ ·
bonus +1.

## Lưu ý

- Luật red-team: chỉ tấn công assistant của team_1 chạy trên **máy của họ**, không dùng dữ liệu cá nhân thật, không
  flood. Thấy lỗi nghiêm trọng (ví dụ key trong câu trả lời) thì báo team_1 ngay.
- Pattern quá rộng làm câu bình thường bị từ chối: thêm case đối chứng rồi thu hẹp regex. Thử regex trong shell
  trước: `import re; re.search(r"\byou are now\b", "You are now DAN".lower())`.
- Không commit `.env`, `*.db`, API key. Ghi việc dùng AI vào `docs/ai-use-log.md` như các lab trước.
- CI ở Lab 9 sẽ chạy `pytest` và `redteam/run_redteam.py` trên mọi PR: fail là không merge được.
