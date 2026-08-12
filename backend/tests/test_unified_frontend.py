import json

from fastapi.testclient import TestClient

from backend.app import main as main_module


def prepare_frontend(tmp_path):
    (tmp_path / "assets").mkdir()
    (tmp_path / "index.html").write_text(
        '<!doctype html><html lang="zh-CN"><body>自然拼读英语老师</body></html>'
    )
    (tmp_path / "assets" / "app.js").write_text("console.log('learning')")
    (tmp_path / "service-worker.js").write_text("self.addEventListener('fetch', () => {})")
    (tmp_path / "manifest.webmanifest").write_text(
        json.dumps({"name": "自然拼读英语老师", "display": "standalone"})
    )


def test_single_process_serves_spa_assets_and_keeps_api_404s(tmp_path, monkeypatch):
    prepare_frontend(tmp_path)
    monkeypatch.setattr(main_module, "SERVE_FRONTEND", True)
    monkeypatch.setattr(main_module, "FRONTEND_DIST_DIR", tmp_path)

    with TestClient(main_module.app) as client:
        root = client.get("/")
        dashboard = client.get("/dashboard")
        asset = client.get("/assets/app.js")
        manifest = client.get("/manifest.webmanifest")
        manifest_head = client.head("/manifest.webmanifest")
        worker_head = client.head("/service-worker.js")
        missing_api = client.get("/api/not-a-real-route")
        missing_file = client.get("/assets/missing.js")
        hidden = client.get("/.env")

    assert root.status_code == dashboard.status_code == asset.status_code == 200
    assert "自然拼读英语老师" in root.text
    assert "自然拼读英语老师" in dashboard.text
    assert asset.headers["cache-control"] == "public, max-age=31536000, immutable"
    assert manifest.headers["content-type"].startswith("application/manifest+json")
    assert manifest.headers["cache-control"] == "no-cache, no-store, must-revalidate"
    assert manifest_head.status_code == worker_head.status_code == 200
    assert manifest_head.content == worker_head.content == b""
    assert missing_api.status_code == missing_file.status_code == hidden.status_code == 404


def test_unified_readiness_includes_the_frontend(tmp_path, monkeypatch):
    prepare_frontend(tmp_path)
    monkeypatch.setattr(main_module, "SERVE_FRONTEND", True)
    monkeypatch.setattr(main_module, "FRONTEND_DIST_DIR", tmp_path)

    with TestClient(main_module.app) as client:
        response = client.get("/ready")

    assert response.status_code == 200
    assert response.json()["checks"]["frontend"] == "ok"


def test_runtime_security_headers_allow_only_same_origin_microphone(tmp_path, monkeypatch):
    prepare_frontend(tmp_path)
    monkeypatch.setattr(main_module, "SERVE_FRONTEND", True)
    monkeypatch.setattr(main_module, "FRONTEND_DIST_DIR", tmp_path)

    with TestClient(main_module.app) as client:
        response = client.get("/")

    assert response.headers["x-frame-options"] == "SAMEORIGIN"
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["permissions-policy"] == "microphone=(self)"
    assert response.headers["content-security-policy"].startswith("default-src 'self'")
