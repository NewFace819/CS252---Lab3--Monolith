# Lab 9 H2 — Reflection (Đức Huy, npdwuy)

Reading: Docker *Get started* (parts 1-2); GitHub Actions *Quickstart*; Twelve-Factor App *V. Build, release, run* and *X. Dev/prod parity*.

Our project follows **V. Build, release, run**: `docker build` turns the code and the pinned `requirements.txt` into an image (build), and that image is combined with the configuration only when it starts, for example `--env-file .env` (release), so no secret is ever copied into the image.
`docker run` or `docker compose up` then only runs what was built (run), so a fix goes through a new commit and a new build instead of editing code inside a running container.
