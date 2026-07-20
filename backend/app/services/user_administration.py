# -*- coding: utf-8 -*-
"""Administrator-owned account mutation and deletion workflows."""

from typing import Optional

from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..models.auth import AuthSession, PasswordResetRequest
from ..models.phonics import (
    PhonicsCertificationEvidence,
    PhonicsDailyActivity,
    PhonicsIntroductionProgress,
    PhonicsProgress,
    PhonicsPronunciationAttempt,
    PhonicsSkillEvidence,
    PhonicsStudySession,
)
from ..models.user import User
from ..schemas.user import UserUpdate
from .auth_runtime import AuthSessionService
from .password_recovery import PasswordRecoveryService
from .user_repository import UserRepository


USER_OWNED_MODELS = (
    PhonicsProgress,
    PhonicsSkillEvidence,
    PhonicsCertificationEvidence,
    PhonicsDailyActivity,
    PhonicsIntroductionProgress,
    PhonicsStudySession,
    PhonicsPronunciationAttempt,
)


class UserAdministrationService:
    """Coordinate privileged account changes with security-side cleanup."""

    def __init__(
        self,
        db: Session,
        *,
        users: Optional[UserRepository] = None,
        auth_sessions: Optional[AuthSessionService] = None,
        password_recovery: Optional[PasswordRecoveryService] = None,
    ):
        self.db = db
        self.users = users or UserRepository(db)
        self.auth_sessions = auth_sessions or AuthSessionService(db)
        self.password_recovery = password_recovery or PasswordRecoveryService(
            db,
            users=self.users,
            auth_sessions=self.auth_sessions,
        )

    def list_users(
        self,
        *,
        search: str = "",
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[User], int]:
        """Return one stable administrator page without leaking query policy to routes."""

        query = self.db.query(User)
        normalized = search.strip()
        if normalized:
            pattern = f"%{normalized}%"
            query = query.filter(
                or_(
                    User.username.ilike(pattern),
                    User.email.ilike(pattern),
                    User.full_name.ilike(pattern),
                )
            )
        total = query.count()
        users = (
            query.order_by(User.id.asc())
            .offset((page - 1) * page_size)
            .limit(page_size)
            .all()
        )
        return users, total

    def list_password_reset_requests(
        self,
        *,
        limit: int = 100,
    ) -> list[tuple[PasswordResetRequest, User]]:
        """Return unresolved recovery work with its account identity."""

        return (
            self.db.query(PasswordResetRequest, User)
            .join(User, User.id == PasswordResetRequest.user_id)
            .filter(PasswordResetRequest.status.in_(("pending", "sent", "expired")))
            .order_by(PasswordResetRequest.requested_at.desc())
            .limit(limit)
            .all()
        )

    def update_user(self, user_id: int, user_update: UserUpdate) -> User:
        user = self.users.get_by_id(user_id)
        if not user:
            raise ValueError("用户不存在")

        if user_update.username is not None:
            if self.users.get_by_username(
                user_update.username,
                exclude_user_id=user_id,
            ):
                raise ValueError("用户名已存在")
            user.username = user_update.username
        if user_update.email is not None:
            if self.users.get_by_email(
                user_update.email,
                exclude_user_id=user_id,
            ):
                raise ValueError("邮箱已存在")
            user.email = user_update.email
        if user_update.full_name is not None:
            user.full_name = user_update.full_name
        if user_update.age is not None:
            user.age = user_update.age
        if user_update.is_active is not None:
            user.is_active = user_update.is_active
        if user_update.is_admin is not None:
            user.is_admin = user_update.is_admin
        self.db.commit()
        if user_update.is_active is False:
            # Preserve the established two-commit boundary while keeping the
            # security consequence inseparable from every administrator caller.
            self.auth_sessions.revoke_all_sessions(
                user_id,
                detail="account_disabled",
            )
        self.db.refresh(user)
        return user

    def reset_password(self, user_id: int, new_password: str) -> User:
        user = self.users.get_by_id(user_id)
        if not user:
            raise ValueError("用户不存在")
        self.password_recovery.stage_password_change(
            user,
            new_password,
            event_type="password_reset_completed",
            detail="administrator",
        )
        self.db.commit()
        self.db.refresh(user)
        return user

    def delete_user(self, user_id: int) -> None:
        user = self.users.get_by_id(user_id)
        if not user:
            raise ValueError("用户不存在")
        try:
            for model in USER_OWNED_MODELS:
                self.db.query(model).filter(model.user_id == user_id).delete(
                    synchronize_session=False
                )
            self.db.query(AuthSession).filter(AuthSession.user_id == user_id).delete(
                synchronize_session=False
            )
            self.db.query(PasswordResetRequest).filter(
                PasswordResetRequest.user_id == user_id
            ).delete(synchronize_session=False)
            self.db.delete(user)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
