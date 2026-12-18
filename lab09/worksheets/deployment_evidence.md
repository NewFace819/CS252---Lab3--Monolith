# Lab 9 — deployment evidence

Verified by: Từ Hoàng Anh (`hoanganhtu0922`, who did not write `Dockerfile` / `compose.yaml`) on WSL 2 Ubuntu (`Docker 29.1.3`, `Docker Compose 2.40.3`).

| Item | Evidence (link / screenshot / command output) |
|---|---|
| `docker compose up --build` works on a teammate's laptop | Cloned fresh copy to `/root/fresh-assistant`, copied `.env.example` → `.env`, ran `docker compose up --build -d`: built `study-assistant-api:0.9` and `study-assistant-ui:0.9`, created network `fresh-assistant_default` and volume `fresh-assistant_assistant-data`, and started both containers cleanly. |
| `docker compose ps` shows api healthy | `fresh-assistant-api-1   study-assistant-api:0.9   Up 6 seconds (healthy)   0.0.0.0:8000->8000/tcp` · `fresh-assistant-ui-1   study-assistant-ui:0.9   Up   0.0.0.0:8501->8501/tcp` (`GET /health` → `{"status":"ok","version":"1.0.0"}`) |
| UI answers a question inside containers | Asked `"Can I register my thesis with 118 credits?"` on Streamlit (`:8501`), UI called `http://api:8000` and returned the handbook answer with `Sources: H26#5.3 — 5.3 Thesis registration` — ![Compose UI](../../docs/lab9/img/compose-ui-hoanganh.png) |
| CI green on the last PR | PR [#111](https://github.com/NewFace819/CS252---Lab3--Monolith/pull/111) run [#50287598664](https://github.com/NewFace819/CS252---Lab3--Monolith/actions/runs/50287598664): `test` PASS (34s) + `docker` PASS (1m37s, builds API & UI images and smoke-tests `/health` + `POST /v1/chat`) — ![CI green](../../docs/lab9/img/ci-core-hoanganh.png) |
| image tags used for this release (e.g. 0.9) | `study-assistant-api:0.9`, `study-assistant-ui:0.9` (in `compose.yaml`); CI tags builds with `study-assistant-api:<github.sha>` and `study-assistant-ui:<github.sha>` |
| where the secrets live (not in the repo!) | Local `.env` on the host running Docker (excluded by `.gitignore` and `.dockerignore`, injected at runtime via `env_file: .env`); GitHub Actions repository secrets for CI. Verified by `scripts/check_lab9.py` (`19 OK, 0 to fix`). |
| (if deployed) public / staging URL | N/A (local Docker Compose deployment; staging bonus not deployed) |
