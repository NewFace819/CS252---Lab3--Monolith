# Lab 9 H2 — Reflection (Hải)

Our project follows Twelve-Factor **X. Dev/prod parity**: the same `Dockerfile` builds the image that runs on a
teammate's laptop with `docker compose up`, in the CI `docker` job and on a server, with the same Python 3.12 slim
base, the same pinned `requirements.txt` and the same SQLite database on the `/data` volume, while only the `.env`
values change from one environment to the next. The one gap we still keep on purpose is the model: CI and local runs
use the offline `stub` provider, so a real LLM provider is only exercised where a key is set, which means a release can
pass CI and still behave differently once `LLM_PROVIDER` points at a real model.
