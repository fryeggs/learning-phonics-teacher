# -*- coding: utf-8 -*-
"""Password-recovery request lifecycle and one-time reset coordination."""

from datetime import datetime, timedelta
import secrets
from typing import Optional

from sqlalchemy.orm import Session

from ..auth_security import protected_hash
from ..models.auth import PasswordResetRequest
from ..models.user import User
from .auth_runtime import AuthSessionService, PasswordSecurity, utc_now
from .user_repository import UserRepository


PASSWORD_RESET_EXPIRE_MINUTES = 20


class PasswordRecoveryService:
    """Own reset-request state transitions without exposing raw tokens at rest."""

    def __init__(
        self,
        db: Session,
        *,
        users: Optional[UserRepository] = None,
        auth_sessions: Optional[AuthSessionService] = None,
    ):
        self.db = db
        self.users = users or UserRepository(db)
        self.auth_sessions = auth_sessions or AuthSessionService(db)

    def create_password_reset_request(
        self,
        identifier: str,
        *,
        client_ip_hash: str = "",
    ) -> tuple[Optional[PasswordResetRequest], Optional[User], str]:
        user = self.users.get_by_identifier(identifier)
        if not user or not user.is_active:
            self.auth_sessions.add_audit_pending(
                "password_reset_requested",
                None,
                False,
                client_ip_hash=client_ip_hash,
                detail="unknown_or_inactive",
            )
            self.db.commit()
            return None, None, ""

        now = utc_now()
        self.resolve_password_reset_requests_pending(
            user.id,
            "expired",
            completed_at=now,
        )
        raw_token = secrets.token_urlsafe(32)
        reset_request = PasswordResetRequest(
            user_id=user.id,
            token_hash=protected_hash(raw_token),
            status="pending",
            requested_at=now,
            expires_at=now + timedelta(minutes=PASSWORD_RESET_EXPIRE_MINUTES),
            requested_ip_hash=client_ip_hash or None,
        )
        self.db.add(reset_request)
        self.auth_sessions.add_audit_pending(
            "password_reset_requested",
            user.id,
            True,
            client_ip_hash=client_ip_hash,
        )
        self.db.commit()
        self.db.refresh(reset_request)
        return reset_request, user, raw_token

    def reset_password_with_token(self, raw_token: str, new_password: str) -> bool:
        now = utc_now()
        reset_request = self.db.query(PasswordResetRequest).filter(
            PasswordResetRequest.token_hash == protected_hash(raw_token),
            PasswordResetRequest.status.in_(("pending", "sent")),
        ).first()
        if not reset_request or reset_request.expires_at <= now:
            if reset_request and reset_request.status in {"pending", "sent"}:
                reset_request.status = "expired"
                reset_request.completed_at = now
                self.db.commit()
            return False

        user = self.users.get_by_id(reset_request.user_id)
        if not user or not user.is_active:
            return False
        reset_request.status = "used"
        reset_request.completed_at = now
        self.stage_password_change(
            user,
            new_password,
            event_type="password_reset_completed",
            detail="email_token",
            exclude_reset_request_id=reset_request.id,
        )
        self.db.commit()
        return True

    def stage_password_change(
        self,
        user: User,
        new_password: str,
        *,
        event_type: str,
        detail: str,
        exclude_reset_request_id: Optional[int] = None,
    ) -> None:
        """Stage the shared security side effects for any password-change path."""

        PasswordSecurity.validate_new_password(user, new_password)
        user.password_hash = PasswordSecurity.hash_password(new_password)
        self.auth_sessions.revoke_all_sessions_pending(user.id)
        self.resolve_password_reset_requests_pending(
            user.id,
            "resolved",
            exclude_id=exclude_reset_request_id,
        )
        self.auth_sessions.add_audit_pending(
            event_type,
            user.id,
            True,
            detail=detail,
        )

    def resolve_password_reset_requests_pending(
        self,
        user_id: int,
        status: str,
        *,
        exclude_id: Optional[int] = None,
        completed_at: Optional[datetime] = None,
    ) -> None:
        """Stage matching request updates inside a caller-owned transaction."""

        query = self.db.query(PasswordResetRequest).filter(
            PasswordResetRequest.user_id == user_id,
            PasswordResetRequest.status.in_(("pending", "sent")),
        )
        if exclude_id is not None:
            query = query.filter(PasswordResetRequest.id != exclude_id)
        query.update(
            {
                PasswordResetRequest.status: status,
                PasswordResetRequest.completed_at: completed_at or utc_now(),
            },
            synchronize_session=False,
        )
