from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[2]


def load_compose(name: str):
    return yaml.safe_load((ROOT / name).read_text())


def test_generic_compose_runs_one_loopback_application_container():
    compose = load_compose("docker-compose.yml")

    assert set(compose["services"]) == {"app"}
    app = compose["services"]["app"]
    assert app["image"] == "learning-app:latest"
    assert app["build"]["context"] == "."
    assert app["ports"] == ["127.0.0.1:${APP_PORT:-8088}:8088"]
    assert app["environment"]["SERVE_FRONTEND"] == "true"


def test_single_container_persists_data_and_requires_production_secret():
    app = load_compose("docker-compose.yml")["services"]["app"]

    assert "./backend/app/database:/app/app/database" in app["volumes"]
    assert "./backend/media:/app/media" in app["volumes"]
    assert "./backups:/app/backups" in app["volumes"]
    assert app["environment"]["ENVIRONMENT"] == "production"
    assert app["environment"]["SECRET_KEY"].startswith("${SECRET_KEY:?")
    assert app["environment"]["DATABASE_URL"].startswith("${DATABASE_URL:-sqlite:")
    assert "http://localhost:8088/ready" in " ".join(app["healthcheck"]["test"])


def test_unified_image_builds_vue_then_runs_one_fastapi_process():
    dockerfile = (ROOT / "Dockerfile").read_text()

    assert "FROM node:22-alpine AS frontend-build" in dockerfile
    assert "npm ci" in dockerfile
    assert "npm run build" in dockerfile
    assert "FROM python:3.11-slim" in dockerfile
    assert "COPY --from=frontend-build" in dockerfile
    assert "SERVE_FRONTEND=true" in dockerfile
    assert '["uvicorn", "app.main:app"' in dockerfile
    assert "supervisord" not in dockerfile
    assert "nginx" not in dockerfile.lower()


def test_root_docker_context_excludes_local_state():
    ignored = (ROOT / ".dockerignore").read_text()

    for path in (
        ".env",
        "backups",
        "backend/app/database",
        "backend/media",
        "frontend/node_modules",
        "frontend/dist",
        "__pycache__",
    ):
        assert path in ignored


def test_deployment_script_replaces_obsolete_compose_services_safely():
    script = (ROOT / "deploy.sh").read_text()

    assert "docker compose config" in script
    assert "docker compose build" in script
    assert "docker compose up -d --remove-orphans" in script
    assert 'app_port}/ready' in script
    assert "docker-compose" not in script
    assert " compose down" not in script
    assert "your-secret-key" not in script
    assert not (ROOT / "deploy.bat").exists()


def test_server_compose_runs_only_learning_app_on_existing_loopback_entry():
    compose = load_compose("docker-compose.server.yml")

    assert set(compose["services"]) == {"app"}
    app = compose["services"]["app"]
    assert app["network_mode"] == "host"
    assert app["build"]["network"] == "host"
    assert "ports" not in app
    assert app["command"][2:6] == ["--host", "127.0.0.1", "--port", "8088"]
    assert app["environment"]["DATABASE_URL"].startswith("${DATABASE_URL:?")
    assert "http://127.0.0.1:8088/ready" in " ".join(app["healthcheck"]["test"])


def test_obsolete_two_container_runtime_files_are_removed():
    for path in (
        ROOT / "backend" / "Dockerfile",
        ROOT / "frontend" / "Dockerfile",
        ROOT / "frontend" / "nginx.conf",
        ROOT / "frontend" / "nginx.server.conf",
    ):
        assert not path.exists()
