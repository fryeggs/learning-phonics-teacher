# -*- coding: utf-8 -*-
"""Authentication sessions, recovery requests, and security audit records."""

from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String

from .database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class AuthSession(Base):
    """A revocable browser session backed by a rotating refresh token."""

    __tablename__ = "auth_sessions"

    id = Column(String(36), primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    refresh_token_hash = Column(String(64), nullable=False, unique=True, index=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utc_now)
    expires_at = Column(DateTime(timezone=True), nullable=False, index=True)
    last_used_at = Column(DateTime(timezone=True), nullable=False, default=utc_now)
    revoked_at = Column(DateTime(timezone=True), nullable=True, index=True)
    client_ip_hash = Column(String(64), nullable=True)
    user_agent = Column(String(200), nullable=True)


class PasswordResetRequest(Base):
    """One-time password reset token or an administrator-assisted request."""

    __tablename__ = "password_reset_requests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    token_hash = Column(String(64), nullable=False, unique=True, index=True)
    status = Column(String(20), nullable=False, default="pending", index=True)
    requested_at = Column(DateTime(timezone=True), nullable=False, default=utc_now, index=True)
    expires_at = Column(DateTime(timezone=True), nullable=False, index=True)
    email_sent_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    requested_ip_hash = Column(String(64), nullable=True)


class AuthAuditEvent(Base):
    """Credential-free authentication audit trail."""

    __tablename__ = "auth_audit_events"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, nullable=True, index=True)
    event_type = Column(String(40), nullable=False, index=True)
    success = Column(Boolean, nullable=False, default=True, index=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utc_now, index=True)
    client_ip_hash = Column(String(64), nullable=True)
    detail = Column(String(120), nullable=True)
