from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from sqlalchemy.sql import func
from .database import Base

class RecycleBin(Base):
    """回收站模型 - 存储被删除的数据"""
    __tablename__ = "recycle_bin"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=False)
    data_type = Column(String(50), nullable=False)  # 数据类型：learning_records, characters等
    original_data = Column(Text, nullable=False)  # 原始数据的JSON字符串
    deletion_reason = Column(String(200))  # 删除原因
    deleted_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)  # 过期时间（30天后）
    is_restored = Column(Boolean, default=False)  # 是否已恢复
    restored_at = Column(DateTime(timezone=True))  # 恢复时间
