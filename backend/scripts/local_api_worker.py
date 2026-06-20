"""Serve the FastAPI app over newline-delimited JSON for local Vite development."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient

from app.main import app


def write_response(payload: dict) -> None:
    sys.stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def main() -> None:
    with TestClient(app) as client:
        for line in sys.stdin:
            if not line.strip():
                continue
            request_id = None
            try:
                request = json.loads(line)
                request_id = request.get("id")
                response = client.request(
                    method=request["method"],
                    url=request["path"],
                    headers=request.get("headers") or {},
                    content=(request.get("body") or "").encode("utf-8"),
                )
                write_response({
                    "id": request_id,
                    "status": response.status_code,
                    "headers": dict(response.headers),
                    "body": response.content.decode("utf-8"),
                })
            except Exception as exc:
                write_response({
                    "id": request_id,
                    "status": 500,
                    "headers": {"content-type": "application/json"},
                    "body": json.dumps({"detail": f"本地 API 工作进程错误: {exc}"}, ensure_ascii=False),
                })


if __name__ == "__main__":
    main()
