from pathlib import Path
import importlib.util
import os
import stat
import subprocess
import sys

import pytest

from backend.app.main import app


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_runtime_requirements_include_email_validation_for_emailstr():
    requirements = (PROJECT_ROOT / "backend" / "requirements.txt").read_text().splitlines()

    assert any(line.startswith("email-validator==") for line in requirements)


def test_runtime_requirements_pin_passlib_compatible_bcrypt():
    requirements = (PROJECT_ROOT / "backend" / "requirements.txt").read_text().splitlines()

    assert "passlib[bcrypt]==1.7.4" in requirements
    assert "bcrypt==4.0.1" in requirements


def test_database_url_can_select_server_database_without_breaking_sqlite():
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "from backend.app.models.database import engine; print(engine.url)",
        ],
        cwd=PROJECT_ROOT,
        env={**os.environ, "DATABASE_URL": "sqlite:///:memory:"},
        check=True,
        capture_output=True,
        text=True,
    )
    requirements = (PROJECT_ROOT / "backend" / "requirements.txt").read_text()

    assert result.stdout.strip() == "sqlite:///:memory:"
    assert "psycopg[binary]" in requirements


def test_token_expiration_uses_timezone_aware_utc():
    source = (PROJECT_ROOT / "backend" / "app" / "services" / "user_service.py").read_text()

    assert "datetime.utcnow()" not in source
    assert "datetime.now(timezone.utc)" in source


def test_runtime_secret_is_strict_in_production_and_private_in_development(tmp_path):
    config_path = PROJECT_ROOT / "backend" / "app" / "security_config.py"
    assert config_path.exists()
    spec = importlib.util.spec_from_file_location("test_security_config", config_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    with pytest.raises(RuntimeError, match="SECRET_KEY"):
        module.resolve_secret_key({"ENVIRONMENT": "production"}, tmp_path / "production.secret")

    local_path = tmp_path / "development.secret"
    first = module.resolve_secret_key({"ENVIRONMENT": "development"}, local_path)
    second = module.resolve_secret_key({"ENVIRONMENT": "development"}, local_path)
    assert first == second
    assert len(first) >= 32
    assert stat.S_IMODE(local_path.stat().st_mode) == 0o600

    user_service = (PROJECT_ROOT / "backend" / "app" / "services" / "user_service.py").read_text()
    assert "from ..security_config import SECRET_KEY" in user_service
    assert "SECRET_KEY = \"" not in user_service


def test_public_api_exposes_only_current_protected_admin_and_phonics_routes():
    paths = set(app.openapi()["paths"])
    forbidden = {
        "/api/characters/",
        "/api/learning/session",
        "/api/progress/dashboard",
        "/api/study/session/start",
        "/test/levels",
        "/api/admin/users/{user_id}/toggle-admin",
        "/api/admin/learning/records/all",
        "/api/admin/recycle-bin",
        "/api/users/level-up",
    }
    assert paths.isdisjoint(forbidden)
    assert "/api/admin/users/{user_id}" in paths

    assert "/api/phonics/curriculum" in paths
    assert "/api/admin/users" in paths


def test_readiness_checks_database_auth_and_curriculum():
    from fastapi.testclient import TestClient

    with TestClient(app) as client:
        response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "checks": {
            "database": "ok",
            "authentication": "ok",
            "curriculum": "ok",
        },
    }
