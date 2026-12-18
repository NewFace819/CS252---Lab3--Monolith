# Lab 9 — Gia Huy: core verification

Issue #104; run on 2026-12-17 using Docker Engine 29.1.3 and Compose 2.40.3 in
Ubuntu 24.04 / WSL 2 on this Windows machine. Docker Desktop was not required.
`docker run --rm hello-world` completed successfully. Temporary IPv4 hosts entries
were used to work around WSL DNS/IPv6 failures when downloading official images.

## Personal practice and B.3

Completed D1–D4 in `lab09/practice/hello-docker/giahuy/Dockerfile`.
Built `hello-api:1.0` and ran two containers with host mappings `8000:8000` and
`8001:8000`; both `/hello/Lan` endpoints returned `{"message":"Hello, Lan!"}`.

![Hello API from the running container](img/hello-giahuy.png)

1. Both containers listen on port 8000 internally; different host ports, 8000 and
   8001, let both run on the same host without a port collision.
2. `docker build -t hello-api:1.1 .` creates a new image tag; running containers keep
   their original image until recreated. This exercise rebuilt the unchanged
   Dockerfile, so its application layers were reusable.
3. The unchanged rebuild reported `CACHED` for WORKDIR, COPY requirements,
   dependency installation and COPY hello_api. See [actual build output](cache-giahuy.txt).
4. Adding a comment to requirements in a temporary copy invalidated COPY
   requirements and the following RUN pip install/COPY hello_api layers, while the
   base and WORKDIR remained cached. See [actual output](cache-requirements-giahuy.txt).
   The requirements/code changes in this cache experiment were not committed.

## C3 and persistence

- `ui` builds from `Dockerfile.ui`, publishes `8501:8501`, calls `http://api:8000`
  and starts after the API healthcheck passes.
- The UI image copies only `.streamlit/config.toml`; verified inside the built
  image that neither `.streamlit/secrets.toml` nor `.env` exists.
- Browser verification of the container UI: asked
  `Can I register my thesis with 118 credits?` and clicked **Helpful**. The API
  saved one feedback row with rating `1`. The rendered theme background was
  `rgb(255, 253, 247)`, matching the Lab 7 theme.
- Ran `docker compose -p lab9-giahuy down`, then `up -d --wait` (without `-v`).
  The API container ID changed and authenticated `GET /v1/feedback` returned the
  identical row. Admin credentials were random local test values in ignored `.env`.

![Actual UI after feedback was saved](img/ui-feedback-giahuy.png)
![Authenticated feedback response after recreation](img/feedback-after-restart-giahuy.png)
![Captured Compose output displayed as a report](img/compose-ps-giahuy.png)

The Compose image is a browser capture of a report displaying real CLI output,
not a terminal-window screenshot. Raw evidence: [compose ps](compose-ps-giahuy.txt),
[container before](api-container-before-giahuy.txt),
[container after](api-container-after-giahuy.txt),
[feedback before](feedback-before-restart-giahuy.json),
[feedback after](feedback-after-restart-giahuy.json).
These contain only synthetic test metadata, not the admin key.

## Integration boundary and remaining dependencies

The starter API Dockerfile still has C1/C2 TODOs owned by Đức Huy. As permitted in
#104, these were filled temporarily to build/test Compose, then restored before
commit. This PR changes only Gia Huy's Docker/config files and personal evidence.

Validation: **494 pytest passed**, full Ruff check and format passed, and C3
configuration assertions passed. On the committed files `check_lab9.py` reports
**15 OK, 4 to fix**: the three API Dockerfile checks (C1/C2) and Docker CI (C4).
They are external dependencies, not completed by this PR. Rerun for **0 to fix**
after Đức Huy's Dockerfile and Thông's CI merge to `main`.

H1 must follow C4 on `main`: a real failing GitHub Actions run, fixed run and both
screenshots are still pending. No CI failure or Docker-job outcome is fabricated.

PR [#107](https://github.com/NewFace819/CS252---Lab3--Monolith/pull/107) core CI
passed on both push and pull_request for code commit `a1c4635`:
[actual check](https://github.com/NewFace819/CS252---Lab3--Monolith/actions/runs/50069753190/job/154361855690).
This is the existing test-only workflow, not C4's future `docker` job.

![Actual GitHub Checks page for the passing core code](img/ci-core-giahuy.png)
