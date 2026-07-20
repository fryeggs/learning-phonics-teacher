# -*- coding: utf-8 -*-
"""Reusable password, JWT, revocable-session, and authentication-audit runtime."""

from datetime import datetime, timedelta, timezone
import secrets
from typing import Optional
import uuid

from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from ..auth_security import protected_hash, validate_password_strength
from ..models.auth import AuthAuditEvent, AuthSession
from ..models.user import User
from ..security_config import SECRET_KEY


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15
REFRESH_TOKEN_EXPIRE_DAYS = 7


def utc_now() -> datetime:
    """Return naive UTC because SQLite reads persisted datetimes without offsets."""

    return datetime.now(timezone.utc).replace(tzinfo=None)


class PasswordSecurity:
    """Stateless password operations shared by every account workflow."""

    @staticmethod
    def hash_password(password: str) -> str:
        return pwd_context.hash(password)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        return pwd_context.verify(plain_password, hashed_password)

    @staticmethod
    def validate_new_password(user: User, password: str) -> None:
        validate_password_strength(password, identity=user.username)
        validate_password_strength(password, identity=user.email)

    @staticmethod
    def password_version(user: User) -> str:
        """Changing the bcrypt hash immediately invalidates all prior JWTs."""

        return protected_hash(f"password-version:{user.id}:{user.password_hash}")[:32]


DUMMY_PASSWORD_HASH = PasswordSecurity.hash_password(
    "timing-check-only-not-an-account-password"
)


class TokenCodec:
    """Encode and validate the application's access and refresh JWT contracts."""

    @staticmethod
    def create_access_token(
        data: dict,
        expires_delta: Optional[timedelta] = None,
    ) -> str:
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + (
            expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        to_encode.update({"exp": expire, "type": "access"})
        return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    @staticmethod
    def create_refresh_token(
        data: dict,
        expires_delta: Optional[timedelta] = None,
    ) -> str:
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


class AuthSessionService:
    """Own revocable sessions, refresh rotation, and authentication audit writes."""

    def __init__(self, db: Session):
        self.db = db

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
        access_token, refresh_token = self.tokens_for_session(user, session)
        session.refresh_token_hash = protected_hash(refresh_token)
        self.db.add(session)
        self.add_audit_pending("login", user.id, True, client_ip_hash=client_ip_hash)
        self.db.commit()
        return access_token, refresh_token

    @staticmethod
    def tokens_for_session(user: User, session: AuthSession) -> tuple[str, str]:
        common = {
            "sub": user.username,
            "user_id": user.id,
            "sid": session.id,
            "pwdv": PasswordSecurity.password_version(user),
        }
        access_token = TokenCodec.create_access_token(common)
        remaining = max(timedelta(seconds=1), session.expires_at - utc_now())
        refresh_token = TokenCodec.create_refresh_token(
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
        user = self.db.query(User).filter(User.id == token_data["user_id"]).first()
        if not user or user.username != token_data["username"] or not user.is_active:
            return None
        if token_data["password_version"] != PasswordSecurity.password_version(user):
            return None

        session = self.db.get(AuthSession, token_data["session_id"])
        if (
            not session
            or session.user_id != user.id
            or session.revoked_at is not None
            or session.expires_at <= utc_now()
        ):
            return None
        if raw_refresh_token and session.refresh_token_hash != protected_hash(raw_refresh_token):
            session.revoked_at = utc_now()
            self.add_audit_pending("refresh_reuse_blocked", user.id, False)
            self.db.commit()
            return None
        return user

    def rotate_refresh_token(
        self,
        raw_refresh_token: str,
        token_data: dict,
    ) -> Optional[tuple[str, str]]:
        user = self.validate_token_session(
            token_data,
            raw_refresh_token=raw_refresh_token,
        )
        if not user:
            return None
        session = self.db.get(AuthSession, token_data["session_id"])
        access_token, refresh_token = self.tokens_for_session(user, session)
        session.refresh_token_hash = protected_hash(refresh_token)
        session.last_used_at = utc_now()
        self.db.commit()
        return access_token, refresh_token

    def revoke_session(self, raw_refresh_token: str) -> None:
        token_data = TokenCodec.verify_token(raw_refresh_token, "refresh")
        if not token_data:
            return
        session = self.db.get(AuthSession, token_data["session_id"])
        if session and session.refresh_token_hash == protected_hash(raw_refresh_token):
            session.revoked_at = utc_now()
            self.add_audit_pending("logout", session.user_id, True)
            self.db.commit()

    def revoke_all_sessions_pending(self, user_id: int) -> None:
        """Stage revocation without committing a surrounding password transaction."""

        self.db.query(AuthSession).filter(
            AuthSession.user_id == user_id,
            AuthSession.revoked_at.is_(None),
        ).update({AuthSession.revoked_at: utc_now()}, synchronize_session=False)

    def revoke_all_sessions(
        self,
        user_id: int,
        *,
        detail: str = "administrator",
    ) -> None:
        self.revoke_all_sessions_pending(user_id)
        self.add_audit_pending("sessions_revoked", user_id, True, detail=detail)
        self.db.commit()

    def record_login_failure(self, client_ip_hash: str = "") -> None:
        self.add_audit_pending("login", None, False, client_ip_hash=client_ip_hash)
        self.db.commit()

    def add_audit_pending(
        self,
        event_type: str,
        user_id: Optional[int],
        success: bool,
        *,
        client_ip_hash: str = "",
        detail: str = "",
    ) -> None:
        """Stage one audit row without committing its caller's transaction."""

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
