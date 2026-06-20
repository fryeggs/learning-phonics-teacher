# -*- coding: utf-8 -*-
"""
用户服务层
处理用户相关的业务逻辑
"""

from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import Optional
from datetime import datetime, timedelta, timezone
from passlib.context import CryptContext
from jose import JWTError, jwt
from ..models.game_record import GameRecord
from ..models.learning_record import LearningRecord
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

# 密码加密上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT配置
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 24 * 60  # 24小时
REFRESH_TOKEN_EXPIRE_DAYS = 7  # 7天

USER_OWNED_MODELS = (
    LearningRecord,
    GameRecord,
    PhonicsProgress,
    PhonicsSkillEvidence,
    PhonicsCertificationEvidence,
    PhonicsDailyActivity,
    PhonicsIntroductionProgress,
    PhonicsStudySession,
    PhonicsPronunciationAttempt,
)

class UserService:
    """用户服务类"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """根据ID获取用户"""
        return self.db.query(User).filter(User.id == user_id).first()
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """根据用户名获取用户"""
        return self.db.query(User).filter(User.username == username).first()
    
    def get_user_by_email(self, email: str) -> Optional[User]:
        """根据邮箱获取用户"""
        return self.db.query(User).filter(User.email == email).first()
    
    def create_user(self, user_data: UserCreate) -> User:
        """创建新用户"""
        # 检查用户名是否已存在
        if self.get_user_by_username(user_data.username):
            raise ValueError("用户名已存在")
        
        # 检查邮箱是否已存在
        if self.get_user_by_email(user_data.email):
            raise ValueError("邮箱已存在")
        
        # 创建用户
        hashed_password = self.hash_password(user_data.password)
        user = User(
            username=user_data.username,
            email=user_data.email,
            password_hash=hashed_password,
            full_name=user_data.full_name,
            age=user_data.age
        )
        
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        
        return user
    
    def authenticate_user(self, username: str, password: str) -> tuple[Optional[User], str]:
        """
        验证用户登录
        返回: (用户对象, 错误信息)
        """
        # 支持用户名或邮箱登录
        user = self.get_user_by_username(username)
        if not user:
            user = self.get_user_by_email(username)

        if not user:
            return None, "用户名或邮箱不存在"

        if not self.verify_password(password, user.password_hash):
            return None, "密码错误，请重新输入"

        if not user.is_active:
            return None, "账号已停用，请联系管理员"

        # 更新最后登录时间
        user.last_login = datetime.now()
        self.db.commit()

        return user, ""
    
    def update_user(self, user_id: int, user_data: UserUpdate) -> Optional[User]:
        """更新用户信息"""
        user = self.get_user_by_id(user_id)
        if not user:
            return None
        
        # 更新字段
        for field, value in user_data.dict(exclude_unset=True).items():
            setattr(user, field, value)
        
        self.db.commit()
        self.db.refresh(user)
        
        return user

    def update_learner_profile(
        self, user_id: int, user_data: LearnerProfileUpdate
    ) -> Optional[User]:
        """Update only learner-owned profile fields."""
        user = self.get_user_by_id(user_id)
        if not user:
            return None

        changes = user_data.model_dump(exclude_unset=True)
        email = changes.get("email")
        if email:
            existing = self.db.query(User).filter(
                User.email == email,
                User.id != user_id,
            ).first()
            if existing:
                raise ValueError("该邮箱已被其他账号使用")

        for field, value in changes.items():
            setattr(user, field, value)

        self.db.commit()
        self.db.refresh(user)
        return user

    def change_password(
        self, user_id: int, current_password: str, new_password: str
    ) -> bool:
        """Replace a password only after verifying the current one."""
        user = self.get_user_by_id(user_id)
        if not user:
            raise ValueError("用户不存在")
        if not self.verify_password(current_password, user.password_hash):
            raise ValueError("当前密码不正确")
        if current_password == new_password:
            raise ValueError("新密码不能与当前密码相同")

        user.password_hash = self.hash_password(new_password)
        self.db.commit()
        return True
    
    def update_user_stats(self, user_id: int, **stats) -> Optional[User]:
        """更新用户学习统计"""
        user = self.get_user_by_id(user_id)
        if not user:
            return None
        
        # 更新统计数据
        for field, value in stats.items():
            if hasattr(user, field):
                setattr(user, field, value)
        
        self.db.commit()
        self.db.refresh(user)
        
        return user
    
    def get_user_stats(self) -> dict:
        """获取用户统计信息"""
        total_users = self.db.query(User).count()
        active_users = self.db.query(User).filter(User.is_active == True).count()
        
        return {
            "total_users": total_users,
            "active_users": active_users,
            "inactive_users": total_users - active_users
        }
    
    @staticmethod
    def hash_password(password: str) -> str:
        """加密密码"""
        return pwd_context.hash(password)
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """验证密码"""
        return pwd_context.verify(plain_password, hashed_password)
    
    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
        """创建JWT访问令牌"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

        to_encode.update({"exp": expire, "type": "access"})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

        return encoded_jwt

    @staticmethod
    def create_refresh_token(data: dict) -> str:
        """创建刷新令牌"""
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)

        to_encode.update({"exp": expire, "type": "refresh"})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

        return encoded_jwt
    
    @staticmethod
    def verify_token(token: str, token_type: str = "access") -> Optional[dict]:
        """验证JWT令牌"""
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            username: str = payload.get("sub")
            user_id: int = payload.get("user_id")
            token_type_in_payload: str = payload.get("type")

            if username is None or user_id is None or token_type_in_payload != token_type:
                return None

            return {"username": username, "user_id": user_id}
        except JWTError:
            return None

    @staticmethod
    def is_token_expired(token: str) -> bool:
        """检查token是否即将过期（1小时内）"""
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            exp = payload.get("exp")
            if exp is None:
                return True

            # 检查是否在1小时内过期
            expire_time = datetime.fromtimestamp(exp, timezone.utc)
            current_time = datetime.now(timezone.utc)
            time_until_expire = expire_time - current_time

            return time_until_expire.total_seconds() < 3600  # 1小时
        except JWTError:
            return True

    def update_user_by_admin(self, user_id: int, user_update: 'UserUpdate') -> User:
        """
        管理员更新用户信息
        """
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError("用户不存在")

        # 更新用户信息
        if user_update.username is not None:
            # 检查用户名是否已存在
            existing_user = self.db.query(User).filter(
                User.username == user_update.username,
                User.id != user_id
            ).first()
            if existing_user:
                raise ValueError("用户名已存在")
            user.username = user_update.username

        if user_update.email is not None:
            # 检查邮箱是否已存在
            existing_user = self.db.query(User).filter(
                User.email == user_update.email,
                User.id != user_id
            ).first()
            if existing_user:
                raise ValueError("邮箱已存在")
            user.email = user_update.email

        if user_update.full_name is not None:
            user.full_name = user_update.full_name

        if user_update.age is not None:
            user.age = user_update.age

        if user_update.current_level is not None:
            user.current_level = user_update.current_level

        if user_update.is_active is not None:
            user.is_active = user_update.is_active

        if user_update.is_admin is not None:
            user.is_admin = user_update.is_admin

        self.db.commit()
        self.db.refresh(user)
        return user

    def reset_password_by_admin(self, user_id: int, new_password: str) -> User:
        """Set a new password after administrator authorization in the route."""
        user = self.get_user_by_id(user_id)
        if not user:
            raise ValueError("用户不存在")
        user.password_hash = self.hash_password(new_password)
        self.db.commit()
        self.db.refresh(user)
        return user

    def delete_user_by_admin(self, user_id: int) -> None:
        """Permanently remove an account and all records owned by it."""
        user = self.get_user_by_id(user_id)
        if not user:
            raise ValueError("用户不存在")

        try:
            for model in USER_OWNED_MODELS:
                self.db.query(model).filter(model.user_id == user_id).delete(
                    synchronize_session=False
                )
            self.db.delete(user)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
