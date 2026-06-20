import json
import subprocess
import sys
from pathlib import Path


def test_local_api_worker_serves_fastapi_without_binding_a_port():
    backend = Path(__file__).resolve().parents[1]
    worker = subprocess.Popen(
        [sys.executable, "scripts/local_api_worker.py"],
        cwd=backend,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        request = {"id": "health", "method": "GET", "path": "/health", "headers": {}, "body": ""}
        worker.stdin.write(json.dumps(request) + "\n")
        worker.stdin.flush()
        response = json.loads(worker.stdout.readline())

        assert response["id"] == "health"
        assert response["status"] == 200
        assert json.loads(response["body"])["status"] == "healthy"
    finally:
        worker.terminate()
        worker.wait(timeout=5)

