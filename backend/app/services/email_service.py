# -*- coding: utf-8 -*-
"""SMTP delivery for one-time password reset links."""

from datetime import datetime
from email.message import EmailMessage
import logging
import os
import smtplib
import ssl
from urllib.parse import quote

from ..models.auth import PasswordResetRequest
from ..models.database import SessionLocal


logger = logging.getLogger(__name__)


def _env_flag(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def password_reset_email_configured() -> bool:
    return bool(
        _env_flag("ENABLE_PASSWORD_RESET_EMAIL", False)
        and os.getenv("SMTP_HOST", "").strip()
        and os.getenv("FROM_EMAIL", "").strip()
        and os.getenv("PUBLIC_APP_URL", "").strip()
    )


def _send_message(message: EmailMessage) -> None:
    host = os.environ["SMTP_HOST"].strip()
    use_ssl = _env_flag("SMTP_USE_SSL", False)
    use_starttls = _env_flag("SMTP_USE_STARTTLS", not use_ssl)
    default_port = 465 if use_ssl else 587
    port = int(os.getenv("SMTP_PORT") or str(default_port))
    username = os.getenv("SMTP_USER", "").strip()
    password = os.getenv("SMTP_PASSWORD", "")
    timeout = float(os.getenv("SMTP_TIMEOUT_SECONDS") or "10")
    context = ssl.create_default_context()

    client_factory = (
        lambda: smtplib.SMTP_SSL(host, port, timeout=timeout, context=context)
        if use_ssl
        else smtplib.SMTP(host, port, timeout=timeout)
    )
    with client_factory() as client:
        if not use_ssl and use_starttls:
            client.starttls(context=context)
        if username:
            client.login(username, password)
        client.send_message(message)


def deliver_password_reset_email(
    reset_request_id: int,
    recipient: str,
    display_name: str,
    raw_token: str,
) -> None:
    """Send in a background task and update only delivery status in the database."""

    if not password_reset_email_configured():
        return

    base_url = os.environ["PUBLIC_APP_URL"].strip().rstrip("/")
    reset_url = f"{base_url}/reset-password?token={quote(raw_token, safe='')}"
    message = EmailMessage()
    message["Subject"] = "自然拼读英语老师：重置密码"
    message["From"] = os.environ["FROM_EMAIL"].strip()
    message["To"] = recipient
    safe_name = display_name.strip() or "学习者"
    message.set_content(
        f"{safe_name}，你好：\n\n"
        "我们收到了你的密码重置申请。请在 20 分钟内打开下面的链接：\n"
        f"{reset_url}\n\n"
        "该链接只能使用一次。如果不是你本人申请，请忽略这封邮件。"
    )

    try:
        _send_message(message)
    except Exception as exc:
        logger.warning("Password reset email delivery failed: %s", type(exc).__name__)
        return

    with SessionLocal() as db:
        reset_request = db.get(PasswordResetRequest, reset_request_id)
        if reset_request and reset_request.status == "pending":
            reset_request.status = "sent"
            reset_request.email_sent_at = datetime.now()
            db.commit()
