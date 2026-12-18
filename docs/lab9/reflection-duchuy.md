# Lab 9 H2 — Reflection (Đức Huy, npdwuy)

Reading: Docker *Get started* (parts 1-2); GitHub Actions *Quickstart*; Twelve-Factor App *V. Build, release, run* and *X. Dev/prod parity*.

1. **V. Build, release, run:** our project keeps the three stages apart. `docker build -t study-assistant-api:0.9 .` is the build stage (the dependency layer is cached and only changes with `requirements.txt`). The release is that image plus the configuration given at start time (`--env-file .env`; no secret is ever copied into the image, `.dockerignore` excludes `.env`). `docker run` is the run stage. Because the image is built once and tagged, rolling back means starting the previous tag (`v0.8-tested`) instead of editing code on a server.
2. **X. Dev/prod parity:** the same `Dockerfile` is used on my laptop, in `docker compose up` and in the CI `docker` job, so "works on my machine" and "works in CI" run the same image with the same Python 3.12 and pinned `requirements.txt`. The one gap that remains is the database: it is SQLite on a named volume (`/data`), good enough for the lab but not what a multi-instance production deployment would use.
