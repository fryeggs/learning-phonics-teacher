# -*- coding: utf-8 -*-
"""Reusable user lookups shared by account-facing domain services."""

from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from ..models.user import User


class UserRepository:
    """Keep identity lookup and uniqueness queries consistent across workflows."""

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> Optional[User]:
        return self.db.query(User).filter(User.id == user_id).first()

    def get_by_username(
        self,
        username: str,
        *,
        exclude_user_id: Optional[int] = None,
    ) -> Optional[User]:
        query = self.db.query(User).filter(User.username == username)
        if exclude_user_id is not None:
            query = query.filter(User.id != exclude_user_id)
        return query.first()

    def get_by_email(
        self,
        email: str,
        *,
        exclude_user_id: Optional[int] = None,
    ) -> Optional[User]:
        query = self.db.query(User).filter(func.lower(User.email) == email.casefold())
        if exclude_user_id is not None:
            query = query.filter(User.id != exclude_user_id)
        return query.first()

    def get_by_identifier(self, identifier: str) -> Optional[User]:
        normalized = identifier.strip()
        user = self.get_by_username(normalized)
        return user or self.get_by_email(normalized)
