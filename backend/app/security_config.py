# -*- coding: utf-8 -*-
"""Runtime security configuration without source-controlled secrets."""

import os
from pathlib import Path
import secrets
from typing import Mapping, Optional

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SECRET_FILE = Path(__file__).resolve().parent / "database" / ".jwt_secret"


def _validate_secret(value: str) -> str:
    secret = value.strip()
    if len(secret) < 32:
        raise RuntimeError("SECRET_KEY 必须至少包含 32 个字符")
    return secret


def resolve_secret_key(
    environ: Optional[Mapping[str, str]] = None,
    secret_file: Optional[Path] = None,
) -> str:
    values = environ if environ is not None else os.environ
    explicit = values.get("SECRET_KEY", "")
    if explicit:
        return _validate_secret(explicit)
    if values.get("ENVIRONMENT", "development").lower() == "production":
        raise RuntimeError("生产环境必须设置 SECRET_KEY")

    path = Path(secret_file or values.get("JWT_SECRET_FILE", DEFAULT_SECRET_FILE))
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.chmod(0o600)
        return _validate_secret(path.read_text(encoding="utf-8"))

    generated = secrets.token_urlsafe(48)
    try:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            handle.write(generated)
    except FileExistsError:
        return _validate_secret(path.read_text(encoding="utf-8"))
    return generated


load_dotenv(PROJECT_ROOT / ".env")
SECRET_KEY = resolve_secret_key()
