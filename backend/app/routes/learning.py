# -*- coding: utf-8 -*-
"""
学习相关API路由
提供学习记录、学习会话等功能的API接口
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict, Any
from datetime import datetime, timedelta
import json
from ..models.database import get_db
from ..models.learning_record import LearningRecord
from ..models.recycle_bin import RecycleBin
from ..models.user import User
from ..services.learning_service import LearningService
from ..schemas.learning import (
    LearningRecordResponse,
    StudySession,
    StudySessionResponse
)
from ..schemas.user import UserResponse
from .auth import get_current_user_dependency

# 创建路由器
router = APIRouter(prefix="/learning", tags=["学习管理"])

@router.get("/session", response_model=Dict[str, Any], summary="开始学习会话")
async def start_study_session(
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """
    开始学习会话
    
    返回下一个需要学习的汉字和相关信息
    """
    learning_service = LearningService(db)
    session_data = learning_service.create_study_session(current_user.id)
    
    return session_data

@router.post("/record", response_model=LearningRecordResponse, summary="记录学习结果")
async def record_study_result(
    study_data: StudySession,
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """
    记录学习结果
    
    参数:
    - character_id: 汉字ID
    - is_correct: 是否正确
    - response_time: 反应时间（秒）
    - difficulty_rating: 难度评分（1-5）
    """
    learning_service = LearningService(db)
    
    # 记录学习结果
    record = learning_service.create_or_update_learning_record(
        user_id=current_user.id,
        character_id=study_data.character_id,
        is_correct=study_data.is_correct,
        response_time=study_data.response_time
    )
    
    return LearningRecordResponse.model_validate(record)

@router.get("/progress", summary="获取学习进度")
async def get_learning_progress(
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """
    获取用户学习进度统计
    """
    learning_service = LearningService(db)
    progress = learning_service.get_user_learning_progress(current_user.id)
    
    return progress

@router.get("/recommendations", summary="获取学习建议")
async def get_study_recommendations(
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """
    获取个性化学习建议
    """
    learning_service = LearningService(db)
    recommendations = learning_service.get_study_recommendations(current_user.id)
    
    return {"recommendations": recommendations}

@router.get("/analytics", summary="获取学习分析数据")
async def get_learning_analytics(
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """
    获取用户的详细学习分析数据
    包括学习趋势、难度分布、改进率等
    """
    learning_service = LearningService(db)
    analytics = learning_service.get_learning_analytics(current_user.id)

    return analytics

@router.get("/next-character", summary="获取下一个学习汉字")
async def get_next_character(
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """
    获取下一个需要学习的汉字
    """
    learning_service = LearningService(db)
    character = learning_service.get_next_character_for_study(current_user.id)
    
    if not character:
        return {"message": "恭喜！您已经完成了当前等级的所有汉字学习"}
    
    return {
        "character": {
            "id": character.id,
            "character": character.character,
            "pinyin": character.pinyin,
            "meaning": character.meaning,
            "difficulty": character.difficulty
        }
    }

@router.delete("/records/all", summary="清除所有学习记录")
async def clear_all_learning_records(
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """
    清除用户的所有学习记录，并保存到回收站30天
    """
    try:
        # 获取用户的所有学习记录
        learning_records = db.query(LearningRecord).filter(
            LearningRecord.user_id == current_user.id
        ).all()

        if not learning_records:
            return {
                "success": True,
                "message": "没有学习记录需要清除",
                "deleted_count": 0
            }

        # 将记录保存到回收站
        for record in learning_records:
            # 将学习记录转换为字典
            record_data = {
                "id": record.id,
                "user_id": record.user_id,
                "character_id": record.character_id,
                "correct_count": record.correct_count,
                "total_attempts": record.total_attempts,
                "error_count": record.error_count,
                "mastery_level": record.mastery_level,
                "learning_stage": record.learning_stage,
                "next_review": record.next_review.isoformat() if record.next_review else None,
                "last_studied": record.last_studied.isoformat() if record.last_studied else None,
                "last_correct": record.last_correct.isoformat() if record.last_correct else None,
                "efficiency_score": record.efficiency_score,
                "avg_response_time": record.avg_response_time,
                "needs_practice": record.needs_practice,
                "notes": record.notes,
                "created_at": record.created_at.isoformat() if record.created_at else None,
                "updated_at": record.updated_at.isoformat() if record.updated_at else None
            }

            # 创建回收站记录
            recycle_item = RecycleBin(
                user_id=current_user.id,
                data_type="learning_records",
                original_data=json.dumps(record_data, ensure_ascii=False),
                deletion_reason="用户主动清除所有学习记录",
                expires_at=datetime.now() + timedelta(days=30)
            )
            db.add(recycle_item)

        # 删除所有学习记录
        deleted_count = db.query(LearningRecord).filter(
            LearningRecord.user_id == current_user.id
        ).delete()

        # 重置用户统计数据
        user = db.query(User).filter(User.id == current_user.id).first()
        if user:
            user.total_learned = 0
            user.study_days = 0
            user.total_study_time = 0
            user.streak_days = 0
            user.total_points = 0

        db.commit()

        return {
            "success": True,
            "message": f"成功清除 {deleted_count} 条学习记录，数据已保存到回收站30天",
            "deleted_count": deleted_count
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"清除记录失败: {str(e)}")

@router.get("/recycle-bin", summary="获取回收站数据")
async def get_recycle_bin(
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """
    获取用户的回收站数据
    """
    try:
        # 获取用户的回收站记录，按删除时间倒序
        recycle_items = db.query(RecycleBin).filter(
            RecycleBin.user_id == current_user.id,
            RecycleBin.expires_at > datetime.now(),  # 只显示未过期的
            RecycleBin.is_restored == False  # 只显示未恢复的
        ).order_by(RecycleBin.deleted_at.desc()).all()

        items = []
        for item in recycle_items:
            items.append({
                "id": item.id,
                "data_type": item.data_type,
                "deletion_reason": item.deletion_reason,
                "deleted_at": item.deleted_at.isoformat(),
                "expires_at": item.expires_at.isoformat(),
                "days_remaining": (item.expires_at - datetime.now()).days,
                "record_count": len(json.loads(item.original_data)) if item.data_type == "learning_records" else 1
            })

        return {
            "success": True,
            "items": items,
            "total_items": len(items)
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取回收站数据失败: {str(e)}")

@router.post("/recycle-bin/{item_id}/restore", summary="恢复回收站数据")
async def restore_from_recycle_bin(
    item_id: int,
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """
    从回收站恢复数据
    """
    try:
        # 获取回收站记录
        recycle_item = db.query(RecycleBin).filter(
            RecycleBin.id == item_id,
            RecycleBin.user_id == current_user.id,
            RecycleBin.is_restored == False
        ).first()

        if not recycle_item:
            raise HTTPException(status_code=404, detail="回收站记录不存在或已恢复")

        if recycle_item.expires_at <= datetime.now():
            raise HTTPException(status_code=400, detail="数据已过期，无法恢复")

        # 恢复学习记录
        if recycle_item.data_type == "learning_records":
            original_data = json.loads(recycle_item.original_data)

            # 如果是单条记录，转换为列表
            if isinstance(original_data, dict):
                original_data = [original_data]

            restored_count = 0
            for record_data in original_data:
                # 检查是否已存在相同的学习记录
                existing_record = db.query(LearningRecord).filter(
                    LearningRecord.user_id == record_data["user_id"],
                    LearningRecord.character_id == record_data["character_id"]
                ).first()

                if not existing_record:
                    # 创建新的学习记录
                    new_record = LearningRecord(
                        user_id=record_data["user_id"],
                        character_id=record_data["character_id"],
                        correct_count=record_data["correct_count"],
                        total_attempts=record_data["total_attempts"],
                        error_count=record_data["error_count"],
                        mastery_level=record_data["mastery_level"],
                        learning_stage=record_data["learning_stage"],
                        next_review=datetime.fromisoformat(record_data["next_review"]) if record_data["next_review"] else None,
                        last_studied=datetime.fromisoformat(record_data["last_studied"]) if record_data["last_studied"] else None,
                        last_correct=datetime.fromisoformat(record_data["last_correct"]) if record_data["last_correct"] else None,
                        efficiency_score=record_data["efficiency_score"],
                        avg_response_time=record_data["avg_response_time"],
                        needs_practice=record_data["needs_practice"],
                        notes=record_data["notes"]
                    )
                    db.add(new_record)
                    restored_count += 1

            # 标记为已恢复
            recycle_item.is_restored = True
            recycle_item.restored_at = datetime.now()

            # 重新计算用户统计数据
            user = db.query(User).filter(User.id == current_user.id).first()
            if user:
                # 重新计算已掌握汉字数量
                mastered_count = db.query(LearningRecord).filter(
                    LearningRecord.user_id == current_user.id,
                    LearningRecord.mastery_level == "mastered"
                ).count()
                user.total_learned = mastered_count

            db.commit()

            return {
                "success": True,
                "message": f"成功恢复 {restored_count} 条学习记录",
                "restored_count": restored_count
            }

        else:
            raise HTTPException(status_code=400, detail="不支持的数据类型")

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"恢复数据失败: {str(e)}")

@router.delete("/recycle-bin/{item_id}", summary="永久删除回收站数据")
async def permanently_delete_from_recycle_bin(
    item_id: int,
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """
    永久删除回收站中的数据
    """
    try:
        # 获取回收站记录
        recycle_item = db.query(RecycleBin).filter(
            RecycleBin.id == item_id,
            RecycleBin.user_id == current_user.id
        ).first()

        if not recycle_item:
            raise HTTPException(status_code=404, detail="回收站记录不存在")

        # 删除回收站记录
        db.delete(recycle_item)
        db.commit()

        return {
            "success": True,
            "message": "数据已永久删除"
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"永久删除失败: {str(e)}")
