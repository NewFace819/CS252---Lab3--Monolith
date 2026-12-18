# Lab 9 H2 — Reflection (Hải)

Factor: Twelve-Factor **V. Build, release, run**.

Our project follows this factor by keeping the three stages apart: CI **builds** an image from every commit
(`study-assistant-api:${{ github.sha }}`) and smoke-tests it only after the `test` job passes, a **release** is that
code given a fixed version (`study-assistant-api:0.9`, git tag `v0.9-deploy`) combined with the `.env` of the machine
that runs it, and the **run** stage is just `docker compose up`, so rolling back means starting the previous tag
(`0.8`) instead of editing code on the server. The part we do not follow yet is that CI throws its image away and
`compose.yaml` has `build: .`, so the server rebuilds the image itself instead of running the exact image CI tested;
pushing the CI image to a registry and letting the server only pull and run it would make every release truly
immutable.
