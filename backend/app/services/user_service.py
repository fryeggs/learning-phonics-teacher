# -*- coding: utf-8 -*-
"""User, password, JWT, revocable session, and recovery services."""

from datetime import datetime, timedelta, timezone
import secrets
from typing import Optional
import uuid

from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..auth_security import protected_hash, validate_password_strength
from ..models.auth import AuthAuditEvent, AuthSession, PasswordResetRequest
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
from ..schemas.user import LearnerProfileUpdate, UserCreate, UserUpdate
from ..security_config import SECRET_KEY


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
DUMMY_PASSWORD_HASH = pwd_context.hash("timing-check-only-not-an-account-password")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15
REFRESH_TOKEN_EXPIRE_DAYS = 7
PASSWORD_RESET_EXPIRE_MINUTES = 20

USER_OWNED_MODELS = (
    PhonicsProgress,
    PhonicsSkillEvidence,
    PhonicsCertificationEvidence,
    PhonicsDailyActivity,
    PhonicsIntroductionProgress,
    PhonicsStudySession,
    PhonicsPronunciationAttempt,
)


def utc_now() -> datetime:
    """Return an aware UTC timestamp for tokens and production databases."""

    return datetime.now(timezone.utc)


def as_utc(value: datetime) -> datetime:
    """Normalize SQLite-naive and PostgreSQL-aware timestamps to aware UTC."""

    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


class UserService:
    """User service with one consistent security policy across every password path."""

    def __init__(self, db: Session):
        self.db = db

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        return self.db.query(User).filter(User.id == user_id).first()

    def get_user_by_username(self, username: str) -> Optional[User]:
        return self.db.query(User).filter(User.username == username).first()

    def get_user_by_email(self, email: str) -> Optional[User]:
        return self.db.query(User).filter(func.lower(User.email) == email.casefold()).first()

    def get_user_by_identifier(self, identifier: str) -> Optional[User]:
        normalized = identifier.strip()
        user = self.get_user_by_username(normalized)
        return user or self.get_user_by_email(normalized)

    @staticmethod
    def _validate_new_password(user: User, password: str) -> None:
        validate_password_strength(password, identity=user.username)
        validate_password_strength(password, identity=user.email)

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
            existing = self.db.query(User).filter(
                func.lower(User.email) == email.casefold(),
                User.id != user_id,
            ).first()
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
        self._validate_new_password(user, new_password)

        user.password_hash = self.hash_password(new_password)
        self._revoke_all_sessions(user.id)
        self._resolve_password_reset_requests(user.id, "resolved")
        self._add_audit("password_changed", user.id, True, detail="self_service")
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

    @staticmethod
    def hash_password(password: str) -> str:
        return pwd_context.hash(password)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        return pwd_context.verify(plain_password, hashed_password)

    @staticmethod
    def password_version(user: User) -> str:
        """Changing the bcrypt hash immediately invalidates all prior JWTs."""

        return protected_hash(f"password-version:{user.id}:{user.password_hash}")[:32]

    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + (
            expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        to_encode.update({"exp": expire, "type": "access"})
        return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    @staticmethod
    def create_refresh_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + (
            expires_delta or timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
        )
        to_encode.update({"exp": expire, "type": "refresh"})
        return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    @staticmethod
    def verify_token(token: str, token_type: str = "access") -> Optional[dict]:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            required = ("sub", "user_id", "type", "sid", "pwdv")
            if any(payload.get(field) is None for field in required):
                return None
            if payload["type"] != token_type:
                return None
            if token_type == "refresh" and payload.get("jti") is None:
                return None
            return {
                "username": payload["sub"],
                "user_id": payload["user_id"],
                "session_id": payload["sid"],
                "password_version": payload["pwdv"],
                "jti": payload.get("jti"),
            }
        except JWTError:
            return None

    def create_session(
        self,
        user: User,
        *,
        client_ip_hash: str = "",
        user_agent: str = "",
    ) -> tuple[str, str]:
        now = utc_now()
        session = AuthSession(
            id=str(uuid.uuid4()),
            user_id=user.id,
            refresh_token_hash=protected_hash(secrets.token_urlsafe(32)),
            created_at=now,
            last_used_at=now,
            expires_at=now + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
            client_ip_hash=client_ip_hash or None,
            user_agent=user_agent[:200] or None,
        )
        access_token, refresh_token = self._tokens_for_session(user, session)
        session.refresh_token_hash = protected_hash(refresh_token)
        self.db.add(session)
        self._add_audit("login", user.id, True, client_ip_hash=client_ip_hash)
        self.db.commit()
        return access_token, refresh_token

    def _tokens_for_session(self, user: User, session: AuthSession) -> tuple[str, str]:
        common = {
            "sub": user.username,
            "user_id": user.id,
            "sid": session.id,
            "pwdv": self.password_version(user),
        }
        access_token = self.create_access_token(common)
        remaining = max(timedelta(seconds=1), as_utc(session.expires_at) - utc_now())
        refresh_token = self.create_refresh_token(
            {**common, "jti": secrets.token_urlsafe(24)},
            expires_delta=remaining,
        )
        return access_token, refresh_token

    def validate_token_session(
        self,
        token_data: dict,
        *,
        raw_refresh_token: str = "",
    ) -> Optional[User]:
        user = self.get_user_by_id(token_data["user_id"])
        if not user or user.username != token_data["username"] or not user.is_active:
            return None
        if token_data["password_version"] != self.password_version(user):
            return None

        session = self.db.get(AuthSession, token_data["session_id"])
        if (
            not session
            or session.user_id != user.id
            or session.revoked_at is not None
            or as_utc(session.expires_at) <= utc_now()
        ):
            return None
        if raw_refresh_token and session.refresh_token_hash != protected_hash(raw_refresh_token):
            session.revoked_at = utc_now()
            self._add_audit("refresh_reuse_blocked", user.id, False)
            self.db.commit()
            return None
        return user

    def rotate_refresh_token(self, raw_refresh_token: str, token_data: dict) -> Optional[tuple[str, str]]:
        user = self.validate_token_session(
            token_data,
            raw_refresh_token=raw_refresh_token,
        )
        if not user:
            return None
        session = self.db.get(AuthSession, token_data["session_id"])
        access_token, refresh_token = self._tokens_for_session(user, session)
        session.refresh_token_hash = protected_hash(refresh_token)
        session.last_used_at = utc_now()
        self.db.commit()
        return access_token, refresh_token

    def revoke_session(self, raw_refresh_token: str) -> None:
        token_data = self.verify_token(raw_refresh_token, "refresh")
        if not token_data:
            return
        session = self.db.get(AuthSession, token_data["session_id"])
        if session and session.refresh_token_hash == protected_hash(raw_refresh_token):
            session.revoked_at = utc_now()
            self._add_audit("logout", session.user_id, True)
            self.db.commit()

    def _revoke_all_sessions(self, user_id: int) -> None:
        self.db.query(AuthSession).filter(
            AuthSession.user_id == user_id,
            AuthSession.revoked_at.is_(None),
        ).update({AuthSession.revoked_at: utc_now()}, synchronize_session=False)

    def revoke_all_sessions(self, user_id: int, *, detail: str = "administrator") -> None:
        self._revoke_all_sessions(user_id)
        self._add_audit("sessions_revoked", user_id, True, detail=detail)
        self.db.commit()

    def create_password_reset_request(
        self,
        identifier: str,
        *,
        client_ip_hash: str = "",
    ) -> tuple[Optional[PasswordResetRequest], Optional[User], str]:
        user = self.get_user_by_identifier(identifier)
        if not user or not user.is_active:
            self._add_audit(
                "password_reset_requested",
                None,
                False,
                client_ip_hash=client_ip_hash,
                detail="unknown_or_inactive",
            )
            self.db.commit()
            return None, None, ""

        now = utc_now()
        self.db.query(PasswordResetRequest).filter(
            PasswordResetRequest.user_id == user.id,
            PasswordResetRequest.status.in_(("pending", "sent")),
        ).update(
            {
                PasswordResetRequest.status: "expired",
                PasswordResetRequest.completed_at: now,
            },
            synchronize_session=False,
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
        self._add_audit(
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
        if not reset_request or as_utc(reset_request.expires_at) <= now:
            if reset_request and reset_request.status in {"pending", "sent"}:
                reset_request.status = "expired"
                reset_request.completed_at = now
                self.db.commit()
            return False

        user = self.get_user_by_id(reset_request.user_id)
        if not user or not user.is_active:
            return False
        self._validate_new_password(user, new_password)
        user.password_hash = self.hash_password(new_password)
        reset_request.status = "used"
        reset_request.completed_at = now
        self._resolve_password_reset_requests(user.id, "resolved", exclude_id=reset_request.id)
        self._revoke_all_sessions(user.id)
        self._add_audit("password_reset_completed", user.id, True, detail="email_token")
        self.db.commit()
        return True

    def _resolve_password_reset_requests(
        self,
        user_id: int,
        status: str,
        *,
        exclude_id: Optional[int] = None,
    ) -> None:
        query = self.db.query(PasswordResetRequest).filter(
            PasswordResetRequest.user_id == user_id,
            PasswordResetRequest.status.in_(("pending", "sent")),
        )
        if exclude_id is not None:
            query = query.filter(PasswordResetRequest.id != exclude_id)
        query.update(
            {
                PasswordResetRequest.status: status,
                PasswordResetRequest.completed_at: utc_now(),
            },
            synchronize_session=False,
        )

    def record_login_failure(self, client_ip_hash: str = "") -> None:
        self._add_audit("login", None, False, client_ip_hash=client_ip_hash)
        self.db.commit()

    def _add_audit(
        self,
        event_type: str,
        user_id: Optional[int],
        success: bool,
        *,
        client_ip_hash: str = "",
        detail: str = "",
    ) -> None:
        self.db.add(
            AuthAuditEvent(
                user_id=user_id,
                event_type=event_type,
                success=success,
                created_at=utc_now(),
                client_ip_hash=client_ip_hash or None,
                detail=detail[:120] or None,
            )
        )

    @staticmethod
    def is_token_expired(token: str) -> bool:
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            exp = payload.get("exp")
            if exp is None:
                return True
            expire_time = datetime.fromtimestamp(exp, timezone.utc)
            return (expire_time - datetime.now(timezone.utc)).total_seconds() < 60
        except JWTError:
            return True

    def update_user_by_admin(self, user_id: int, user_update: UserUpdate) -> User:
        user = self.get_user_by_id(user_id)
        if not user:
            raise ValueError("用户不存在")

        if user_update.username is not None:
            existing_user = self.db.query(User).filter(
                User.username == user_update.username,
                User.id != user_id,
            ).first()
            if existing_user:
                raise ValueError("用户名已存在")
            user.username = user_update.username
        if user_update.email is not None:
            existing_user = self.db.query(User).filter(
                func.lower(User.email) == user_update.email.casefold(),
                User.id != user_id,
            ).first()
            if existing_user:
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
        self.db.refresh(user)
        return user

    def reset_password_by_admin(self, user_id: int, new_password: str) -> User:
        user = self.get_user_by_id(user_id)
        if not user:
            raise ValueError("用户不存在")
        self._validate_new_password(user, new_password)
        user.password_hash = self.hash_password(new_password)
        self._revoke_all_sessions(user.id)
        self._resolve_password_reset_requests(user.id, "resolved")
        self._add_audit("password_reset_completed", user.id, True, detail="administrator")
        self.db.commit()
        self.db.refresh(user)
        return user

    def delete_user_by_admin(self, user_id: int) -> None:
        user = self.get_user_by_id(user_id)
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
