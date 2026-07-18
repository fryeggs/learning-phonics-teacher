# -*- coding: utf-8 -*-
"""
学习进度相关API路由
提供详细的学习进度分析和统计功能
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta
from ..models.database import get_db
from ..models.learning_record import LearningRecord
from ..models.character import Character
from ..services.learning_service import LearningService
from ..services.character_service import CharacterService
from ..schemas.user import UserResponse
from .auth import get_current_user_dependency

# 创建路由器
router = APIRouter(prefix="/progress", tags=["学习进度"])

@router.get("/dashboard", summary="获取学习仪表板")
async def get_learning_dashboard(
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """
    获取用户学习仪表板数据
    包含学习进度、统计信息、推荐等
    """
    learning_service = LearningService(db)
    char_service = CharacterService(db)
    
    # 获取学习进度
    progress = learning_service.get_user_learning_progress(current_user.id)
    
    # 获取学习建议
    recommendations = learning_service.get_study_recommendations(current_user.id)
    
    # 获取推荐学习的汉字 - 使用新的优先级算法
    recommended_chars = learning_service.get_characters_for_review_with_priority(current_user.id, limit=5)

    # 获取下一个学习汉字 - 也使用优先级算法
    next_chars = learning_service.get_characters_for_review_with_priority(current_user.id, limit=1)
    next_character = next_chars[0] if next_chars else None
    
    return {
        "user_info": {
            "username": current_user.username,
            "current_level": current_user.current_level,
            "total_learned": progress["mastery_levels"]["mastered"],  # 使用实际的已学会汉字数量
            "study_days": current_user.study_days,
            "streak_days": current_user.streak_days,
            "total_points": current_user.total_points
        },
        "learning_progress": progress,
        "recommendations": recommendations,
        "recommended_characters": [
            {
                "id": char.id,
                "character": char.character,
                "pinyin": char.pinyin,
                "meaning": char.meaning,
                "difficulty": char.difficulty
            } for char in recommended_chars
        ],
        "next_character": {
            "id": next_character.id,
            "character": next_character.character,
            "pinyin": next_character.pinyin,
            "meaning": next_character.meaning,
            "difficulty": next_character.difficulty
        } if next_character else None
    }

@router.get("/weekly", summary="获取周学习报告")
async def get_weekly_progress(
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """
    获取用户过去一周的学习报告
    """
    from ..models.learning_record import LearningRecord
    from sqlalchemy import func, and_
    
    # 计算一周前的日期
    week_ago = datetime.now() - timedelta(days=7)
    
    # 统计每日学习数据
    daily_stats = {}
    for i in range(7):
        date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
        daily_stats[date] = {
            "characters_studied": 0,
            "correct_answers": 0,
            "total_attempts": 0,
            "accuracy": 0.0
        }

    # 查询过去一周每天的学习记录，按日期分组
    for i in range(7):
        date = datetime.now() - timedelta(days=i)
        date_start = date.replace(hour=0, minute=0, second=0, microsecond=0)
        date_end = date_start + timedelta(days=1)
        date_str = date.strftime('%Y-%m-%d')

        # 查询当天的不重复汉字数量
        daily_characters = db.query(LearningRecord.character_id).filter(
            and_(
                LearningRecord.user_id == current_user.id,
                LearningRecord.last_studied >= date_start,
                LearningRecord.last_studied < date_end
            )
        ).distinct().count()

        # 查询当天的学习统计
        daily_records = db.query(LearningRecord).filter(
            and_(
                LearningRecord.user_id == current_user.id,
                LearningRecord.last_studied >= date_start,
                LearningRecord.last_studied < date_end
            )
        ).all()

        total_correct = sum(record.correct_count for record in daily_records)
        total_attempts = sum(record.total_attempts for record in daily_records)

        daily_stats[date_str] = {
            "characters_studied": daily_characters,
            "correct_answers": total_correct,
            "total_attempts": total_attempts,
            "accuracy": (total_correct / total_attempts * 100) if total_attempts > 0 else 0.0
        }

    # 计算总结数据
    total_characters_week = db.query(LearningRecord.character_id).filter(
        and_(
            LearningRecord.user_id == current_user.id,
            LearningRecord.last_studied >= week_ago
        )
    ).distinct().count()

    study_days_count = len([d for d in daily_stats.values() if d["characters_studied"] > 0])
    avg_accuracy = sum(d["accuracy"] for d in daily_stats.values()) / 7 if daily_stats else 0

    return {
        "period": "past_7_days",
        "daily_stats": daily_stats,
        "summary": {
            "total_characters": total_characters_week,  # 本周学习的不重复汉字数量
            "total_study_days": study_days_count,      # 实际学习的天数
            "average_accuracy": round(avg_accuracy, 2)
        }
    }

@router.get("/monthly", summary="获取月学习报告")
async def get_monthly_progress(
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """
    获取用户过去一个月的学习报告 - 按周统计
    """
    from ..models.learning_record import LearningRecord
    from sqlalchemy import func, and_

    # 计算一个月前的日期
    month_ago = datetime.now() - timedelta(days=30)

    # 统计每周学习数据
    weekly_stats = {}
    for i in range(4):  # 过去4周
        week_start = datetime.now() - timedelta(days=(i+1)*7)
        week_end = datetime.now() - timedelta(days=i*7)
        week_key = f"第{4-i}周"

        # 查询该周的不重复汉字数量
        weekly_characters = db.query(LearningRecord.character_id).filter(
            and_(
                LearningRecord.user_id == current_user.id,
                LearningRecord.last_studied >= week_start,
                LearningRecord.last_studied < week_end
            )
        ).distinct().count()

        # 查询该周的学习统计
        weekly_records = db.query(LearningRecord).filter(
            and_(
                LearningRecord.user_id == current_user.id,
                LearningRecord.last_studied >= week_start,
                LearningRecord.last_studied < week_end
            )
        ).all()

        # 计算该周有学习活动的天数
        study_days = set()
        total_correct = 0
        total_attempts = 0

        for record in weekly_records:
            if record.last_studied:
                study_days.add(record.last_studied.strftime('%Y-%m-%d'))
                total_correct += record.correct_count
                total_attempts += record.total_attempts

        weekly_stats[week_key] = {
            "characters_studied": weekly_characters,
            "study_days": len(study_days),
            "accuracy": (total_correct / total_attempts * 100) if total_attempts > 0 else 0.0
        }

    # 计算月度总结
    total_characters_month = db.query(LearningRecord.character_id).filter(
        and_(
            LearningRecord.user_id == current_user.id,
            LearningRecord.last_studied >= month_ago
        )
    ).distinct().count()

    # 计算本月实际学习天数
    month_study_days = db.query(
        func.date(LearningRecord.last_studied)
    ).filter(
        and_(
            LearningRecord.user_id == current_user.id,
            LearningRecord.last_studied >= month_ago
        )
    ).distinct().count()

    # 计算平均准确率
    avg_accuracy = sum(week["accuracy"] for week in weekly_stats.values()) / 4 if weekly_stats else 0

    return {
        "period": "past_30_days",
        "weekly_stats": weekly_stats,
        "summary": {
            "total_characters": total_characters_month,  # 本月学习的不重复汉字数量
            "total_study_days": month_study_days,        # 本月实际学习的天数
            "average_accuracy": round(avg_accuracy, 2)
        }
    }

@router.get("/all-time", summary="获取全部学习报告")
async def get_all_time_progress(
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """
    获取用户从开始到现在的全部学习报告
    """
    from ..models.learning_record import LearningRecord
    from sqlalchemy import func, and_

    # 查询用户的第一条学习记录
    first_record = db.query(LearningRecord).filter(
        LearningRecord.user_id == current_user.id
    ).order_by(LearningRecord.created_at.asc()).first()

    if not first_record:
        return {
            "period": "all_time",
            "summary": {
                "total_characters": 0,
                "total_study_days": 0,
                "average_accuracy": 0.0,
                "study_period_days": 0
            }
        }

    # 计算学习总天数（从第一次学习到现在）
    study_period_days = (datetime.now() - first_record.created_at).days + 1

    # 统计全部不重复汉字数量
    total_characters = db.query(LearningRecord.character_id).filter(
        LearningRecord.user_id == current_user.id
    ).distinct().count()

    # 统计实际学习天数
    actual_study_days = db.query(
        func.date(LearningRecord.last_studied)
    ).filter(
        LearningRecord.user_id == current_user.id,
        LearningRecord.last_studied.isnot(None)
    ).distinct().count()

    # 计算总体准确率
    all_records = db.query(LearningRecord).filter(
        LearningRecord.user_id == current_user.id
    ).all()

    total_correct = sum(record.correct_count for record in all_records)
    total_attempts = sum(record.total_attempts for record in all_records)
    overall_accuracy = (total_correct / total_attempts * 100) if total_attempts > 0 else 0.0

    # 按掌握程度统计
    mastery_distribution = {}
    for record in all_records:
        level = record.mastery_level
        if level not in mastery_distribution:
            mastery_distribution[level] = 0
        mastery_distribution[level] += 1

    return {
        "period": "all_time",
        "summary": {
            "total_characters": total_characters,      # 总共学习的不重复汉字数量
            "total_study_days": actual_study_days,     # 实际学习的天数
            "average_accuracy": round(overall_accuracy, 2),
            "study_period_days": study_period_days,    # 学习周期总天数
            "mastery_distribution": mastery_distribution
        }
    }

@router.get("/achievements", summary="获取学习成就")
async def get_user_achievements(
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """
    获取用户的学习成就和里程碑
    """
    achievements = []
    
    # 基于学习天数的成就
    if current_user.study_days >= 1:
        achievements.append({
            "id": "first_day",
            "name": "初学者",
            "description": "完成第一天学习",
            "icon": "🎯",
            "unlocked": True
        })
    
    if current_user.study_days >= 7:
        achievements.append({
            "id": "week_warrior",
            "name": "一周坚持",
            "description": "连续学习7天",
            "icon": "📅",
            "unlocked": True
        })
    
    if current_user.study_days >= 30:
        achievements.append({
            "id": "month_master",
            "name": "月度大师",
            "description": "连续学习30天",
            "icon": "🏆",
            "unlocked": True
        })
    
    # 基于学会汉字数量的成就
    if current_user.total_learned >= 10:
        achievements.append({
            "id": "ten_chars",
            "name": "十字达人",
            "description": "学会10个汉字",
            "icon": "🔟",
            "unlocked": True
        })

    if current_user.total_learned >= 50:
        achievements.append({
            "id": "fifty_chars",
            "name": "五十强者",
            "description": "学会50个汉字",
            "icon": "⭐",
            "unlocked": True
        })

    if current_user.total_learned >= 100:
        achievements.append({
            "id": "hundred_chars",
            "name": "百字英雄",
            "description": "学会100个汉字",
            "icon": "🌟",
            "unlocked": True
        })
    
    # 基于连续学习天数的成就
    if current_user.streak_days >= 3:
        achievements.append({
            "id": "three_streak",
            "name": "三日连击",
            "description": "连续3天学习",
            "icon": "🔥",
            "unlocked": True
        })
    
    if current_user.streak_days >= 7:
        achievements.append({
            "id": "week_streak",
            "name": "一周连击",
            "description": "连续7天学习",
            "icon": "🚀",
            "unlocked": True
        })
    
    # 添加未解锁的成就
    next_achievements = []
    if current_user.total_learned < 200:
        next_achievements.append({
            "id": "two_hundred_chars",
            "name": "双百勇士",
            "description": "掌握200个汉字",
            "icon": "💎",
            "unlocked": False,
            "progress": current_user.total_learned,
            "target": 200
        })
    
    return {
        "unlocked_achievements": achievements,
        "next_achievements": next_achievements,
        "total_unlocked": len(achievements)
    }

@router.get("/characters/{category}", summary="获取分类汉字列表")
async def get_characters_by_category(
    category: str,
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db),
    page: int = Query(1, ge=1, description="页码"),
    limit: int = Query(20, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词")
):
    """
    获取指定分类的汉字列表

    分类说明：
    - studied: 已学过的汉字（所有有学习记录的汉字）
    - mastered: 已学会的汉字 (mastery_level = 'mastered')
    - reviewing: 复习中的汉字 (mastery_level = 'reviewing')
    - forgotten: 需加强的汉字 (mastery_level = 'forgotten')
    """
    try:
        # 验证分类参数
        valid_categories = ['studied', 'mastered', 'reviewing', 'forgotten']
        if category not in valid_categories:
            raise HTTPException(status_code=400, detail=f"无效的分类，支持的分类：{valid_categories}")

        # 计算偏移量
        offset = (page - 1) * limit

        # 构建基础查询
        if category == 'studied':
            # 已学过：所有有学习记录的汉字
            query = db.query(Character).join(LearningRecord).filter(
                LearningRecord.user_id == current_user.id,
                Character.is_active == True
            )
            count_query = db.query(LearningRecord).filter(
                LearningRecord.user_id == current_user.id
            )
        else:
            # 其他分类：根据掌握程度筛选
            query = db.query(Character).join(LearningRecord).filter(
                LearningRecord.user_id == current_user.id,
                LearningRecord.mastery_level == category,
                Character.is_active == True
            )
            count_query = db.query(LearningRecord).filter(
                LearningRecord.user_id == current_user.id,
                LearningRecord.mastery_level == category
            )

        # 添加搜索条件
        if search:
            search_filter = (
                Character.character.contains(search) |
                Character.pinyin.contains(search) |
                Character.meaning.contains(search)
            )
            query = query.filter(search_filter)
            count_query = count_query.join(Character).filter(search_filter)

        # 获取总数
        total = count_query.count()

        # 获取分页数据
        characters = query.order_by(Character.frequency_rank.asc()).offset(offset).limit(limit).all()

        # 构建返回数据
        character_list = []
        for char in characters:
            # 获取该汉字的学习记录
            learning_record = db.query(LearningRecord).filter(
                LearningRecord.user_id == current_user.id,
                LearningRecord.character_id == char.id
            ).first()

            character_list.append({
                "id": char.id,
                "character": char.character,
                "pinyin": char.pinyin,
                "meaning": char.meaning,
                "level": char.level,
                "difficulty": char.difficulty,
                "mastery_level": learning_record.mastery_level if learning_record else 'new',
                "correct_count": learning_record.correct_count if learning_record else 0,
                "total_attempts": learning_record.total_attempts if learning_record else 0,
                "last_studied": learning_record.last_studied.isoformat() if learning_record and learning_record.last_studied else None
            })

        return {
            "success": True,
            "category": category,
            "characters": character_list,
            "pagination": {
                "page": page,
                "limit": limit,
                "total": total,
                "pages": (total + limit - 1) // limit
            }
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取汉字列表失败: {str(e)}")
