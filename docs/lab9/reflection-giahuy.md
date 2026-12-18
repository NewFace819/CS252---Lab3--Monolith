# Lab 9 H2 — Reflection (Gia Huy)

Reading references: [Docker Get started](https://docs.docker.com/get-started/), [GitHub Actions Quickstart](https://docs.github.com/en/actions/get-started/quickstart), [Twelve-Factor V](https://12factor.net/build-release-run), [Twelve-Factor X](https://12factor.net/dev-prod-parity).

Our project moves toward **X. Dev/prod parity** by using the same API and UI Dockerfiles for local Compose builds and CI, with dependencies installed during image builds rather than manually on each machine.
Compose also gives the UI a consistent service address (`http://api:8000`) and a persistent database volume, although CI only smoke-tests the API container and does not prove full production parity.
