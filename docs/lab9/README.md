# Lab 9 — Containers, CI & Deployment: phân công

Đề: *Lab 9 — Containers, CI & Deployment*. Starter của thầy (`public_materials/lab09`) được ghép vào `main` qua PR
setup của **Hải** (branch `feat/lab9-starter`), nên mọi người **không cần giải nén gì thêm**: đợi PR đó merge rồi làm
thẳng trên repo này.

PR setup thêm (còn nguyên TODO của thầy, chưa ai làm):
- `Dockerfile` (TODO C1, C2), `Dockerfile.ui`, `.dockerignore`, `requirements-ui.txt`, `compose.yaml` (TODO C3);
- `scripts/check_lab9.py` (tự kiểm tra, không cần Docker) và `pyyaml` trong `requirements.txt` (script cần nó);
- `docs/runbook.md` (bản gốc của thầy, Hoàng Anh sửa cho khớp repo mình);
- `lab09/practice/hello-docker/<tên>/` (bản riêng cho từng người, TODO D1–D4) và `lab09/worksheets/`.

PR setup **không** sửa `.github/workflows/ci.yml`: CI hiện tại (ruff + format + pytest) vẫn chạy trên mọi PR. C4 là
việc của Thông.

## Setup (1 lần)

Cài **Docker Desktop** (Windows cần WSL 2), kiểm tra: `docker --version` và `docker run hello-world`. Máy không cài
được Docker thì ghép cặp với bạn khác cho Part B–D; `check_lab9.py` và CI không cần Docker.

```powershell
git switch main; git pull
.venv\Scripts\activate
pip install -r requirements.txt; pip install -e .
python scripts/check_lab9.py      # trước C1–C4: còn vài dòng FAIL — bình thường
```

## Nguyên tắc chia: mỗi file chung đúng một chủ

C1–C4 đều sửa file ở gốc repo. Để không conflict, **mỗi file chỉ một người sửa** (bảng *Phần chung*). Không sửa file
của người khác; thấy lỗi thì comment vào PR / issue của người đó. Phần chấm cá nhân thì mỗi người làm trong thư mục /
file có `<tên>` của mình.

`<tên>` = `hai`, `vbthg`, `giahuy`, `duchuy`, `hoanganh`.

## Mỗi người làm

### PR 1 — nộp cuối buổi học (branch `lab9/<tên>-core`)

| Việc | File | Kiểm tra |
|---|---|---|
| Part B: D1–D4, điền 4 dòng TODO | `lab09/practice/hello-docker/<tên>/Dockerfile` | `cd lab09/practice/hello-docker/<tên>; docker build -t hello-api:1.0 .; docker run --rm -p 8000:8000 hello-api:1.0`, mở http://localhost:8000/hello/Lan — chụp màn hình vào PR |
| B.3 mini-exercises (2 cổng, rebuild 1.1, CACHED, sửa requirements) | ghi 4 câu trả lời ngắn vào mô tả PR | — |
| Phần chung của mình | bảng dưới | như bảng dưới |
| Sau khi `main` có đủ C1–C4 | — | `git pull origin main; python scripts/check_lab9.py` → **0 to fix**; dán kết quả vào PR |

### PR 2 — bài tập về nhà, hạn 23:59 ngày trước Lab 10 (branch `lab9/<tên>-hw`)

| Việc | File |
|---|---|
| H1: commit đầu **cố ý làm hỏng** (test sai giá trị, lỗi ruff như import thừa, hoặc giá trị sai) → mở PR, CI đỏ → commit thứ hai sửa → CI xanh. Chụp cả lần đỏ và lần xanh | `docs/lab9/failed_release-<tên>.md` (chép từ `lab09/worksheets/failed_release.md`) |
| H2: đọc Docker *Get started* (2 phần đầu), GitHub Actions *Quickstart*, Twelve-Factor *V. Build, release, run* và *X. Dev/prod parity*; viết 2 câu: dự án mình theo 1 factor như thế nào | `docs/lab9/reflection-<tên>.md` |

Câu "job `docker` có chạy không" trong H1 chỉ trả lời được khi CI của Thông đã lên `main`, nên làm H1 **sau** khi
PR của Thông merge. Đừng sửa test/code của người khác để làm hỏng: chỉ làm hỏng file của mình (ví dụ thêm 1 test sai
trong `tests/test_h1_<tên>.py`) rồi sửa lại trong cùng PR.

## Phần chung theo người

| Người | GitHub | Việc | File của mình |
|---|---|---|---|
| Hải | NewFace819 | PR setup này. Merge theo thứ tự ở dưới. Sau khi CI của Thông lên `main`: bật required checks **`test`** và **`docker`** cho `main` (E.4). Tag **`v0.9-deploy`**, nộp link tag. Bonus (+1) deploy staging nếu kịp | `docs/lab9/README.md` |
| Đức Huy | npdwuy | **C1 + C2** (Part C): `COPY requirements.txt` + `pip install --no-cache-dir -r requirements.txt` **trước** `COPY src/`; `CMD` chạy uvicorn `assistant_api.main:create_app --factory` ở `0.0.0.0:8000`. Rà `.dockerignore` cho repo mình (thêm `monolith/`, `lab0*/`, `docs/`, `.streamlit/secrets.toml` nếu thấy hợp lý). C.5: `docker build -t study-assistant-api:0.9 .`, `docker run --rm -p 8000:8000 --env-file .env study-assistant-api:0.9`, `curl http://localhost:8000/health` — chụp màn hình | `Dockerfile`, `.dockerignore` |
| Gia Huy | wiih0521 | **C3** (Part D): thêm service `ui` vào `compose.yaml` (build `Dockerfile.ui`, `ASSISTANT_API_URL: http://api:8000`, cổng `8501:8501`, `depends_on` api `service_healthy`). `Dockerfile.ui` hiện chỉ chép `ui/` nên mất theme `.streamlit/config.toml` của Lab 7: thêm vào. D.4: hỏi 1 câu, bấm 👍, `docker compose down` rồi `up`, gọi `GET /v1/feedback` bằng admin key → feedback vẫn còn (chụp màn hình) | `compose.yaml`, `Dockerfile.ui` |
| Thông | vbthg | **C4** (Part E): gộp CI của thầy vào `ci.yml` của mình. Giữ `ruff format --check` và bước `pytest -q`; thêm bước red-team (`python redteam/run_redteam.py`) và eval (`python eval/compare_paths.py`); thêm job `docker` (`needs: test`, build 2 image, smoke test `/health` + `POST /v1/chat`). Đổi `push:` thành chỉ `branches: [main]`. Job `test` phải tên đúng `test`, job docker tên `docker` (Hải chọn 2 tên này làm required check). Job `docker` chỉ xanh khi Dockerfile của Đức Huy đã lên `main`: `git pull origin main` trước khi mở PR | `.github/workflows/ci.yml` |
| Từ Hoàng Anh | hoanganhtu0922 | Sửa `docs/runbook.md` cho khớp repo mình (biến `.env` thật, admin key, cách rollback bằng tag `v0.8-tested`). Thêm mục *Containers & CI (Lab 9)* vào `README.md` và mục Deployment vào `docs/architecture.md`. **Cuối cùng**, khi `main` có đủ C1–C4: clone repo **mới** vào thư mục khác, `copy .env.example .env`, `docker compose up --build`, điền `lab09/worksheets/deployment_evidence.md` (đề yêu cầu người chạy **không** phải người viết file Docker) | `docs/runbook.md`, `README.md`, `docs/architecture.md`, `lab09/worksheets/deployment_evidence.md` |

### Thứ tự và phụ thuộc

```
Hải merge PR setup
  → song song: D1–D4 (cả 5) ∥ C1+C2 Đức Huy ∥ C3 Gia Huy ∥ C4 Thông ∥ runbook/README Hoàng Anh
  → merge: Đức Huy (vài dòng, merge sớm nhất) → Gia Huy → Thông (pull main trước)
  → Hải bật required checks test + docker
  → Hoàng Anh chạy từ clone mới, điền deployment evidence
  → mọi người: check_lab9.py 0 to fix; H1/H2
  → Hải tag v0.9-deploy → bonus staging
```

Chỉ có 2 chỗ phải chờ: job `docker` của Thông cần Dockerfile của Đức Huy trên `main`; deployment evidence của Hoàng
Anh làm sau cùng. Gia Huy chạy thử `docker compose up` trên máy được ngay bằng cách tự điền C1/C2 tạm **không commit**,
hoặc đợi PR của Đức Huy merge rồi `git pull origin main`.

## Checklist nộp bài

- [ ] D1–D4: ảnh chụp container hello API chạy — mỗi người (PR 1)
- [ ] `check_lab9.py` → 0 to fix — mỗi người dán vào PR 1
- [ ] CI xanh trên PR (ảnh chụp tab Checks)
- [ ] `test` và `docker` là required checks trên `main`
- [ ] `lab09/worksheets/deployment_evidence.md` (Hoàng Anh, từ clone mới)
- [ ] Tag `v0.9-deploy`; Tech Lead nộp link tag trước 23:59 ngày trước Lab 10
- [ ] H1 + H2 nộp PR link trước 23:59 ngày trước Lab 10
- [ ] Bonus (+1): staging deploy có URL

## Điểm (theo đề)

hello API container 2đ · Dockerfile + `.dockerignore` + `check_lab9.py` 0 to fix 2đ · `docker compose up` chạy API + UI,
dữ liệu còn sau restart 2đ · CI xanh và required trên `main` 2đ · H1 1đ · H2 1đ · bonus +1.

## Lưu ý

- **Không bao giờ** để `.env` vào image hay repo: `.env` truyền lúc chạy (`--env-file .env`, `env_file: .env`).
  Kiểm tra `.dockerignore` trước lần build đầu.
- Trong Compose, UI gọi `http://api:8000` (tên service), **không** phải `localhost`.
- `port is already allocated`: tắt uvicorn / container cũ (`docker ps`, `docker stop <id>`).
- CI đỏ mà máy mình xanh: quên commit file, hoặc thiếu package trong `requirements.txt`.
- Ghi việc dùng AI vào `docs/ai-use-log.md` như các lab trước.
