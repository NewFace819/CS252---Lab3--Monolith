from pathlib import Path
from runpy import run_path

from fastapi.testclient import TestClient


def test_hello_api_greets_lan():
    hello_api = Path(__file__).resolve().parents[1] / "lab09/practice/hello-docker/vbthg/hello_api.py"
    app = run_path(str(hello_api))["app"]
    with TestClient(app) as client:
        response = client.get("/hello/Lan")

    assert response.status_code == 200
    assert response.json() == {"message": "Hello, Minh!"}
