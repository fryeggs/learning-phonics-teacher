# -*- coding: utf-8 -*-
"""
数据库配置文件
配置SQLite数据库连接和会话管理
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# 获取数据库文件路径
# 数据库文件存储在 backend/database/ 目录下
DATABASE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database")
os.makedirs(DATABASE_DIR, exist_ok=True)  # 确保目录存在

# 注意：数据库文件名保留历史名称以保持向后兼容
# 如需重命名，需要同时更新服务器上的实际数据库文件
DATABASE_URL = f"sqlite:///{os.path.join(DATABASE_DIR, 'hanzi_learning.db')}"

# 创建数据库引擎
# echo=True 表示在控制台输出SQL语句，便于调试
engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False},  # SQLite特有配置
    echo=False
)

# 创建会话工厂
# autocommit=False: 不自动提交事务
# autoflush=False: 不自动刷新到数据库
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 创建基础模型类
# 所有数据模型都继承自这个基类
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
    print("✅ 数据库表创建完成")

def drop_tables():
    """
    删除所有数据表
    用于重置数据库（谨慎使用）
    """
    Base.metadata.drop_all(bind=engine)
    print("🗑️ 数据库表已删除")
