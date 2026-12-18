# Lab 9 H2 — Reflection (Từ Hoàng Anh)

Reading: Docker *Get started* (Parts 1–2); GitHub Actions *Quickstart*; Twelve-Factor App *V. Build, release, run* and *X. Dev/prod parity*.

Our project follows Twelve-Factor **V. Build, release, run** by separating the immutable Docker image build (`Dockerfile` and `Dockerfile.ui`, verified in CI with pinned `requirements.txt`) from runtime configuration injected only through `.env` (`API_ADMIN_KEY`, `SESSION_SALT`, `LLM_PROVIDER`) and a named SQLite volume (`assistant-data:/data`), so the same built image can be released or rolled back (e.g., to `v0.8-tested`) without rebuilding code with baked-in secrets. We also move closer to **X. Dev/prod parity** because every teammate and GitHub Actions runs the same Python 3.12 slim container image and `compose.yaml` service network (`http://api:8000`), leaving only the offline `stub` LLM provider as an intentional gap between CI and a real-model deployment.
