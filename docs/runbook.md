# Runbook — Study Assistant

## Start (local, with Docker)
```powershell
copy .env.example .env        # edit API_ADMIN_KEY & SESSION_SALT; never commit .env
docker compose up --build     # UI http://localhost:8501, API http://localhost:8000/docs
docker compose logs -f api    # follow API logs
docker compose down           # stop (named volume assistant-data is kept)
```

Key `.env` settings (from `.env.example`):
- `LLM_PROVIDER=stub` (offline default; set `ollama` or `openai` + `LLM_API_KEY` for a real model).
- `API_ADMIN_KEY=<your-local-key>` (uncomment in `.env` to enable `GET /v1/feedback` and `GET /v1/stats/intents`).
- `SESSION_SALT=<random-string>` (used to SHA-256 hash `session_id` before saving to SQLite).
- In Docker Compose, `DATABASE_URL` is overridden to `sqlite:////data/assistant.db` on the `assistant-data` volume, and `ui` connects to `http://api:8000`.

## Start (without Docker)
```powershell
pip install -r requirements.txt && pip install -e .
uvicorn assistant_api.main:create_app --factory       # terminal 1 (port 8000)
streamlit run ui/app.py                               # terminal 2 (port 8501)
```

## Health & self-check
| Check | Command | Healthy |
|---|---|---|
| API alive | `curl http://localhost:8000/health` | `{"status":"ok","version":"1.0.0"}` |
| Containers | `docker compose ps` | `api` is `healthy`, `ui` is `running` |
| Config & CI check | `python scripts/check_lab9.py` | `0 to fix` |

## Common problems
| Symptom | Likely cause | Action |
|---|---|---|
| UI says backend not reachable | `api` container not healthy yet, or `ASSISTANT_API_URL` is `localhost` instead of `http://api:8000` | `docker compose ps`, `docker compose logs api` |
| Every answer says "I don't know" | Knowledge base not copied into image or wrong `KB_DIR` | Check `COPY data/ data/` in `Dockerfile` and `KB_DIR=data/kb` |
| `GET /v1/feedback` returns 401 | `API_ADMIN_KEY` still commented out in `.env` or header mismatch | Uncomment `API_ADMIN_KEY` in `.env` and pass `X-API-Key` |
| 500 on `/v1/chat` | Invalid `.env` value (e.g. non-numeric `CREDIT_RATE_VND`) | `docker compose logs api`; compare `.env` with `.env.example` |
| Port 8000 or 8501 already in use | Old `uvicorn` / `streamlit` or container running | Stop old process or `docker compose down` |

## Release and rollback
1. Merge to `main` only when both required CI checks (`test` and `docker`) are green.
2. Tag the release: `git tag -a v0.9-deploy -m "Lab 9 release" && git push origin v0.9-deploy`.
3. Build the API image with the release tag: `docker build -t study-assistant-api:0.9 .`.
4. **Rollback:** check out the previous verified release tag (`git checkout v0.8-tested` — or `git revert` the bad commit on `main`), rebuild (`docker compose up --build`), and let CI verify.

## Secrets
- `.env` stays on the machine running the service (listed in `.gitignore` and `.dockerignore`); GitHub **Actions secrets** are used in CI.
- Never put API keys or `SESSION_SALT` in `Dockerfile`, `compose.yaml`, `git` history, logs, or screenshots.
