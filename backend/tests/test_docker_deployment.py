from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[2]


def load_compose():
    return yaml.safe_load((ROOT / "docker-compose.yml").read_text())


def load_server_compose():
    return yaml.safe_load((ROOT / "docker-compose.server.yml").read_text())


def test_compose_uses_private_frontend_port_and_internal_backend():
    compose = load_compose()
    frontend = compose["services"]["frontend"]
    backend = compose["services"]["backend"]

    assert frontend["ports"] == ["127.0.0.1:${APP_PORT:-8088}:8080"]
    assert "ports" not in backend
    assert frontend["depends_on"]["backend"]["condition"] == "service_healthy"


def test_compose_persists_data_and_requires_production_secret():
    backend = load_compose()["services"]["backend"]

    assert "./backend/app/database:/app/app/database" in backend["volumes"]
    assert "./backend/media:/app/media" in backend["volumes"]
    assert "./backups:/app/backups" in backend["volumes"]
    assert backend["environment"]["ENVIRONMENT"] == "production"
    assert backend["environment"]["SECRET_KEY"].startswith("${SECRET_KEY:?")
    assert backend["environment"]["DATABASE_URL"].startswith("${DATABASE_URL:-sqlite:")
    healthcheck = " ".join(backend["healthcheck"]["test"])
    assert "python" in healthcheck
    assert "http://localhost:8000/ready" in healthcheck


def test_frontend_image_builds_with_dev_dependencies_and_serves_on_8080():
    dockerfile = (ROOT / "frontend" / "Dockerfile").read_text()
    nginx = (ROOT / "frontend" / "nginx.conf").read_text()

    assert "npm ci\n" in dockerfile
    assert "npm ci --only=production" not in dockerfile
    assert "listen 8080;" in nginx
    assert "proxy_pass http://backend:8000;" in nginx


def test_backend_image_healthcheck_uses_the_readiness_endpoint():
    dockerfile = (ROOT / "backend" / "Dockerfile").read_text()

    assert "http://localhost:8000/ready" in dockerfile
    assert "http://localhost:8000/api/health" not in dockerfile
    assert "urllib.request" in dockerfile
    assert "apt-get" not in dockerfile
    assert "gcc" not in dockerfile
    assert "curl" not in dockerfile


def test_docker_build_contexts_exclude_local_state():
    backend_ignore = (ROOT / "backend" / ".dockerignore").read_text()
    frontend_ignore = (ROOT / "frontend" / ".dockerignore").read_text()

    for ignored in ("app/database", "media", "__pycache__"):
        assert ignored in backend_ignore
    for ignored in ("node_modules", "dist"):
        assert ignored in frontend_ignore


def test_deployment_script_has_no_implicit_shutdown_or_weak_secret():
    script = (ROOT / "deploy.sh").read_text()

    assert "docker compose config" in script
    assert "docker compose build" in script
    assert "docker compose up -d" in script
    assert "docker-compose" not in script
    assert " compose down" not in script
    assert "your-secret-key" not in script
    assert not (ROOT / "deploy.bat").exists()


def test_server_compose_isolates_learning_on_loopback_host_network():
    compose = load_server_compose()
    frontend = compose["services"]["frontend"]
    backend = compose["services"]["backend"]

    assert frontend["network_mode"] == "host"
    assert backend["network_mode"] == "host"
    assert frontend["build"]["network"] == "host"
    assert backend["build"]["network"] == "host"
    assert "ports" not in frontend
    assert "ports" not in backend
    assert backend["command"][-2:] == ["--port", "18089"]
    assert "127.0.0.1" in backend["command"]
    assert frontend["depends_on"]["backend"]["condition"] == "service_healthy"
    assert backend["environment"]["DATABASE_URL"].startswith("${DATABASE_URL:-sqlite:")
    assert frontend["volumes"] == ["./frontend/nginx.server.conf:/etc/nginx/nginx.conf:ro"]
    frontend_healthcheck = " ".join(frontend["healthcheck"]["test"])
    assert "http://127.0.0.1:8088/health" in frontend_healthcheck


def test_server_nginx_proxies_to_loopback_backend():
    nginx = (ROOT / "frontend" / "nginx.server.conf").read_text()

    assert "proxy_pass http://127.0.0.1:18089;" in nginx
    assert "proxy_pass http://backend:" not in nginx
    assert "default_type application/manifest+json;" in nginx


def test_server_backend_healthcheck_uses_readiness_endpoint():
    backend = load_server_compose()["services"]["backend"]

    healthcheck = " ".join(backend["healthcheck"]["test"])
    assert "http://127.0.0.1:18089/ready" in healthcheck


def test_generic_nginx_serves_the_pwa_manifest_with_the_standard_media_type():
    nginx = (ROOT / "frontend" / "nginx.conf").read_text()

    assert "location = /manifest.webmanifest" in nginx
    assert "default_type application/manifest+json;" in nginx
