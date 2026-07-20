# -*- coding: utf-8 -*-
"""Stable account facade over focused identity, auth, recovery, and admin services."""

from typing import Optional

from sqlalchemy.orm import Session

from ..auth_security import validate_password_strength
from ..models.auth import PasswordResetRequest
from ..models.user import User
from ..schemas.user import LearnerProfileUpdate, UserCreate, UserUpdate
from .auth_runtime import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    ALGORITHM,
    DUMMY_PASSWORD_HASH,
    REFRESH_TOKEN_EXPIRE_DAYS,
    AuthSessionService,
    PasswordSecurity,
    TokenCodec,
    utc_now,
)
from .password_recovery import (
    PASSWORD_RESET_EXPIRE_MINUTES,
    PasswordRecoveryService,
)
from .user_administration import UserAdministrationService
from .user_repository import UserRepository


class UserService:
    """User service with one consistent security policy across every password path."""

    def __init__(self, db: Session):
        self.db = db
        self.users = UserRepository(db)
        self.auth_sessions = AuthSessionService(db)

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        return self.users.get_by_id(user_id)

    def get_user_by_username(self, username: str) -> Optional[User]:
        return self.users.get_by_username(username)

    def get_user_by_email(self, email: str) -> Optional[User]:
        return self.users.get_by_email(email)

    def get_user_by_identifier(self, identifier: str) -> Optional[User]:
        return self.users.get_by_identifier(identifier)

    def create_user(self, user_data: UserCreate) -> User:
        if self.get_user_by_username(user_data.username):
            raise ValueError("用户名已存在")
        if self.get_user_by_email(user_data.email):
            raise ValueError("邮箱已存在")
        validate_password_strength(user_data.password, identity=user_data.username)
        validate_password_strength(user_data.password, identity=user_data.email)

        user = User(
            username=user_data.username,
            email=user_data.email,
            password_hash=self.hash_password(user_data.password),
            full_name=user_data.full_name,
            age=user_data.age,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def authenticate_user(self, identifier: str, password: str) -> tuple[Optional[User], str]:
        """Use a uniform response and a dummy bcrypt check to resist enumeration."""

        user = self.get_user_by_identifier(identifier)
        if not user:
            self.verify_password(password, DUMMY_PASSWORD_HASH)
            return None, "账号或密码错误"

        password_matches = self.verify_password(password, user.password_hash)
        if not password_matches or not user.is_active:
            return None, "账号或密码错误"

        user.last_login = utc_now()
        self.db.commit()
        return user, ""

    def update_user(self, user_id: int, user_data: UserUpdate) -> Optional[User]:
        user = self.get_user_by_id(user_id)
        if not user:
            return None
        for field, value in user_data.model_dump(exclude_unset=True).items():
            setattr(user, field, value)
        self.db.commit()
        self.db.refresh(user)
        return user

    def update_learner_profile(
        self, user_id: int, user_data: LearnerProfileUpdate
    ) -> Optional[User]:
        user = self.get_user_by_id(user_id)
        if not user:
            return None

        changes = user_data.model_dump(exclude_unset=True)
        email = changes.get("email")
        if email:
            existing = self.users.get_by_email(email, exclude_user_id=user_id)
            if existing:
                raise ValueError("该邮箱已被其他账号使用")

        for field, value in changes.items():
            setattr(user, field, value)
        self.db.commit()
        self.db.refresh(user)
        return user

    def change_password(self, user_id: int, current_password: str, new_password: str) -> bool:
        user = self.get_user_by_id(user_id)
        if not user:
            raise ValueError("用户不存在")
        if not self.verify_password(current_password, user.password_hash):
            raise ValueError("当前密码不正确")
        if current_password == new_password:
            raise ValueError("新密码不能与当前密码相同")
        self._password_recovery_service().stage_password_change(
            user,
            new_password,
            event_type="password_changed",
            detail="self_service",
        )
        self.db.commit()
        return True

    def update_user_stats(self, user_id: int, **stats) -> Optional[User]:
        user = self.get_user_by_id(user_id)
        if not user:
            return None
        for field, value in stats.items():
            if hasattr(user, field):
                setattr(user, field, value)
        self.db.commit()
        self.db.refresh(user)
        return user

    def get_user_stats(self) -> dict:
        total_users = self.db.query(User).count()
        active_users = self.db.query(User).filter(User.is_active.is_(True)).count()
        return {
            "total_users": total_users,
            "active_users": active_users,
            "inactive_users": total_users - active_users,
        }

    # Compatibility aliases keep every established route/test caller stable while
    # the reusable primitives remain directly importable and independently tested.
    hash_password = staticmethod(PasswordSecurity.hash_password)
    verify_password = staticmethod(PasswordSecurity.verify_password)
    password_version = staticmethod(PasswordSecurity.password_version)
    create_access_token = staticmethod(TokenCodec.create_access_token)
    create_refresh_token = staticmethod(TokenCodec.create_refresh_token)
    verify_token = staticmethod(TokenCodec.verify_token)
    is_token_expired = staticmethod(TokenCodec.is_token_expired)

    def create_session(
        self,
        user: User,
        *,
        client_ip_hash: str = "",
        user_agent: str = "",
    ) -> tuple[str, str]:
        return self.auth_sessions.create_session(
            user,
            client_ip_hash=client_ip_hash,
            user_agent=user_agent,
        )

    def validate_token_session(
        self,
        token_data: dict,
        *,
        raw_refresh_token: str = "",
    ) -> Optional[User]:
        return self.auth_sessions.validate_token_session(
            token_data,
            raw_refresh_token=raw_refresh_token,
        )

    def rotate_refresh_token(
        self,
        raw_refresh_token: str,
        token_data: dict,
    ) -> Optional[tuple[str, str]]:
        return self.auth_sessions.rotate_refresh_token(
            raw_refresh_token,
            token_data,
        )

    def revoke_session(self, raw_refresh_token: str) -> None:
        self.auth_sessions.revoke_session(raw_refresh_token)

    def revoke_all_sessions(self, user_id: int, *, detail: str = "administrator") -> None:
        self.auth_sessions.revoke_all_sessions(user_id, detail=detail)

    def _password_recovery_service(self) -> PasswordRecoveryService:
        return PasswordRecoveryService(
            self.db,
            users=self.users,
            auth_sessions=self.auth_sessions,
        )

    def _user_administration_service(self) -> UserAdministrationService:
        password_recovery = self._password_recovery_service()
        return UserAdministrationService(
            self.db,
            users=self.users,
            auth_sessions=self.auth_sessions,
            password_recovery=password_recovery,
        )

    def create_password_reset_request(
        self,
        identifier: str,
        *,
        client_ip_hash: str = "",
    ) -> tuple[Optional[PasswordResetRequest], Optional[User], str]:
        return self._password_recovery_service().create_password_reset_request(
            identifier,
            client_ip_hash=client_ip_hash,
        )

    def reset_password_with_token(self, raw_token: str, new_password: str) -> bool:
        return self._password_recovery_service().reset_password_with_token(
            raw_token,
            new_password,
        )

    def record_login_failure(self, client_ip_hash: str = "") -> None:
        self.auth_sessions.record_login_failure(client_ip_hash)

    def update_user_by_admin(self, user_id: int, user_update: UserUpdate) -> User:
        return self._user_administration_service().update_user(user_id, user_update)

    def list_users_by_admin(
        self,
        *,
        search: str = "",
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[User], int]:
        return self._user_administration_service().list_users(
            search=search,
            page=page,
            page_size=page_size,
        )

    def list_password_reset_requests_by_admin(
        self,
        *,
        limit: int = 100,
    ) -> list[tuple[PasswordResetRequest, User]]:
        return self._user_administration_service().list_password_reset_requests(
            limit=limit,
        )

    def reset_password_by_admin(self, user_id: int, new_password: str) -> User:
        return self._user_administration_service().reset_password(
            user_id,
            new_password,
        )

    def delete_user_by_admin(self, user_id: int) -> None:
        self._user_administration_service().delete_user(user_id)
