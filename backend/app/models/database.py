# -*- coding: utf-8 -*-
"""Database configuration and session management."""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database")
os.makedirs(DATABASE_DIR, exist_ok=True)

DEFAULT_SQLITE_URL = f"sqlite:///{os.path.join(DATABASE_DIR, 'hanzi_learning.db')}"
DATABASE_URL = os.environ.get("DATABASE_URL", DEFAULT_SQLITE_URL)
IS_SQLITE = DATABASE_URL.startswith("sqlite:")

engine_kwargs = {
    "echo": os.environ.get("SQL_ECHO", "false").lower() == "true",
    "pool_pre_ping": True,
}
if IS_SQLITE:
    engine_kwargs["connect_args"] = {"check_same_thread": False}

engine = create_engine(DATABASE_URL, **engine_kwargs)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    """
    获取数据库会话
    这是一个依赖注入函数，用于FastAPI路由中获取数据库连接
    使用yield确保会话在使用后正确关闭
    """
    db = SessionLocal()
    try:
        yield db  # 返回数据库会话
    finally:
        db.close()  # 确保会话关闭

def create_tables():
    """
    创建所有数据表
    在应用启动时调用，根据模型定义创建数据库表
    """
    Base.metadata.create_all(bind=engine)
    print("数据库表创建完成")

def drop_tables():
    """
    删除所有数据表
    用于重置数据库（谨慎使用）
    """
    Base.metadata.drop_all(bind=engine)
    print("数据库表已删除")
