#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试已掌握汉字功能的API路由
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Dict, Any, Optional
from pydantic import BaseModel
import sqlite3
import os
from datetime import datetime

from ..models.database import get_db
from ..services.user_service import UserService

router = APIRouter(prefix="/api/test", tags=["test"])

# JWT认证
security = HTTPBearer()

async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """获取当前用户"""
    user_service = UserService(db)

    try:
        # 验证令牌
        token_data = user_service.verify_token(credentials.credentials)
        if not token_data:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="无效的令牌",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # 获取用户信息
        username = token_data.get("username")
        user = user_service.get_user_by_username(username)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"用户不存在: {username}",
                headers={"WWW-Authenticate": "Bearer"},
            )

        return user
    except Exception as e:
        print(f"认证错误: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"认证失败: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )

def get_db_connection():
    """获取数据库连接"""
    db_path = os.path.join(os.path.dirname(__file__), '..', 'database', 'hanzi_learning.db')
    return sqlite3.connect(db_path)

class TestResultRequest(BaseModel):
    character_id: int
    level: int
    mastery_status: str

@router.get("/levels")
async def get_test_levels(current_user = Depends(get_current_user)):
    """获取各级别汉字统计信息"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        levels_info = []
        
        for level in [1, 2, 3]:
            # 获取该级别汉字总数
            cursor.execute(
                "SELECT COUNT(*) FROM characters WHERE level = ? AND pinyin IS NOT NULL AND meaning IS NOT NULL",
                (level,)
            )
            total_count = cursor.fetchone()[0]
            
            # 获取用户已测试的汉字数量
            cursor.execute(
                "SELECT COUNT(*) FROM user_character_mastery WHERE user_id = ? AND level = ?",
                (current_user.id, level)
            )
            tested_count = cursor.fetchone()[0]
            
            # 获取用户已掌握的汉字数量
            cursor.execute(
                "SELECT COUNT(*) FROM user_character_mastery WHERE user_id = ? AND level = ? AND mastery_status = 'mastered'",
                (current_user.id, level)
            )
            mastered_count = cursor.fetchone()[0]

            # 获取用户熟悉的汉字数量
            cursor.execute(
                "SELECT COUNT(*) FROM user_character_mastery WHERE user_id = ? AND level = ? AND mastery_status = 'familiar'",
                (current_user.id, level)
            )
            familiar_count = cursor.fetchone()[0]
            
            # 获取测试进度
            cursor.execute(
                "SELECT current_position, status FROM user_test_progress WHERE user_id = ? AND level = ?",
                (current_user.id, level)
            )
            progress_result = cursor.fetchone()
            current_position = progress_result[0] if progress_result else 0
            test_status = progress_result[1] if progress_result else 'not_started'
            
            levels_info.append({
                "level": level,
                "total_characters": total_count,
                "tested_count": tested_count,
                "mastered_count": mastered_count,
                "familiar_count": familiar_count,
                "current_position": current_position,
                "test_status": test_status,
                "progress_percentage": round((tested_count / total_count * 100), 1) if total_count > 0 else 0
            })
        
        conn.close()
        return {"levels": levels_info}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取级别信息失败: {str(e)}")

@router.get("/progress/{level}")
async def get_test_progress(level: int, current_user = Depends(get_current_user)):
    """获取指定级别的测试进度"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 获取测试进度
        cursor.execute(
            "SELECT current_position, total_characters, status, last_updated FROM user_test_progress WHERE user_id = ? AND level = ?",
            (current_user.id, level)
        )
        progress_result = cursor.fetchone()
        
        if not progress_result:
            # 如果没有进度记录，创建一个
            cursor.execute(
                "SELECT COUNT(*) FROM characters WHERE level = ? AND pinyin IS NOT NULL AND meaning IS NOT NULL",
                (level,)
            )
            total_count = cursor.fetchone()[0]
            
            cursor.execute(
                "INSERT INTO user_test_progress (user_id, level, current_position, total_characters) VALUES (?, ?, 0, ?)",
                (current_user.id, level, total_count)
            )
            conn.commit()
            
            progress_result = (0, total_count, 'in_progress', datetime.now().isoformat())
        
        # 获取已掌握数量
        cursor.execute(
            "SELECT COUNT(*) FROM user_character_mastery WHERE user_id = ? AND level = ? AND mastery_status = 'mastered'",
            (current_user.id, level)
        )
        mastered_count = cursor.fetchone()[0]
        
        # 获取已测试数量
        cursor.execute(
            "SELECT COUNT(*) FROM user_character_mastery WHERE user_id = ? AND level = ?",
            (current_user.id, level)
        )
        tested_count = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "level": level,
            "current_position": progress_result[0],
            "total_characters": progress_result[1],
            "status": progress_result[2],
            "last_updated": progress_result[3],
            "tested_count": tested_count,
            "mastered_count": mastered_count,
            "progress_percentage": round((tested_count / progress_result[1] * 100), 1) if progress_result[1] > 0 else 0
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取测试进度失败: {str(e)}")

@router.post("/start/{level}")
async def start_test(level: int, current_user = Depends(get_current_user)):
    """开始或继续指定级别的测试"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 获取该级别汉字总数
        cursor.execute(
            "SELECT COUNT(*) FROM characters WHERE level = ? AND pinyin IS NOT NULL AND meaning IS NOT NULL",
            (level,)
        )
        total_count = cursor.fetchone()[0]
        
        if total_count == 0:
            raise HTTPException(status_code=400, detail=f"级别{level}没有可用的汉字")
        
        # 检查或创建测试进度
        cursor.execute(
            "SELECT current_position, status FROM user_test_progress WHERE user_id = ? AND level = ?",
            (current_user.id, level)
        )
        progress_result = cursor.fetchone()
        
        if not progress_result:
            # 创建新的测试进度
            cursor.execute(
                "INSERT INTO user_test_progress (user_id, level, current_position, total_characters) VALUES (?, ?, 0, ?)",
                (current_user.id, level, total_count)
            )
            current_position = 0
            status = 'in_progress'
        else:
            current_position = progress_result[0]
            status = progress_result[1]
            
            # 如果已完成，重置进度
            if status == 'completed':
                cursor.execute(
                    "UPDATE user_test_progress SET current_position = 0, status = 'in_progress', last_updated = CURRENT_TIMESTAMP WHERE user_id = ? AND level = ?",
                    (current_user.id, level)
                )
                current_position = 0
        
        conn.commit()
        conn.close()
        
        return {
            "level": level,
            "current_position": current_position,
            "total_characters": total_count,
            "status": 'in_progress',
            "message": "测试已开始"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"开始测试失败: {str(e)}")

@router.get("/next-character/{level}")
async def get_next_character(level: int, current_user = Depends(get_current_user)):
    """获取下一个待测试汉字"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 获取测试进度
        cursor.execute(
            "SELECT current_position, total_characters, status FROM user_test_progress WHERE user_id = ? AND level = ?",
            (current_user.id, level)
        )
        progress_result = cursor.fetchone()
        
        if not progress_result:
            raise HTTPException(status_code=400, detail="请先开始测试")
        
        current_position, total_characters, status = progress_result
        
        if status == 'completed':
            return {"completed": True, "message": "测试已完成"}
        
        # 获取下一个未测试的汉字
        cursor.execute('''
        SELECT c.id, c.character, c.pinyin, c.meaning 
        FROM characters c
        WHERE c.level = ? 
        AND c.pinyin IS NOT NULL 
        AND c.meaning IS NOT NULL
        AND c.id NOT IN (
            SELECT character_id 
            FROM user_character_mastery 
            WHERE user_id = ? AND level = ?
        )
        ORDER BY c.id
        LIMIT 1
        ''', (level, current_user.id, level))
        
        character_result = cursor.fetchone()
        
        if not character_result:
            # 没有更多汉字，标记为完成
            cursor.execute(
                "UPDATE user_test_progress SET status = 'completed', last_updated = CURRENT_TIMESTAMP WHERE user_id = ? AND level = ?",
                (current_user.id, level)
            )
            conn.commit()
            conn.close()
            return {"completed": True, "message": "测试已完成"}
        
        # 获取已测试数量
        cursor.execute(
            "SELECT COUNT(*) FROM user_character_mastery WHERE user_id = ? AND level = ?",
            (current_user.id, level)
        )
        tested_count = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "character": {
                "id": character_result[0],
                "character": character_result[1],
                "pinyin": character_result[2],
                "meaning": character_result[3]
            },
            "progress": {
                "current": tested_count + 1,
                "total": total_characters,
                "percentage": round(((tested_count + 1) / total_characters * 100), 1)
            },
            "completed": False
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取下一个汉字失败: {str(e)}")

@router.post("/record-result")
async def record_test_result(
    request: TestResultRequest,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """记录测试结果并同步到学习记录"""
    try:
        if request.mastery_status not in ['mastered', 'familiar', 'not_mastered']:
            raise HTTPException(status_code=400, detail="无效的掌握状态")

        # 1. 记录到测试表（SQLite）
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute('''
        INSERT OR REPLACE INTO user_character_mastery
        (user_id, character_id, level, mastery_status, test_time)
        VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        ''', (current_user.id, request.character_id, request.level, request.mastery_status))

        # 更新测试进度
        cursor.execute(
            "SELECT COUNT(*) FROM user_character_mastery WHERE user_id = ? AND level = ?",
            (current_user.id, request.level)
        )
        tested_count = cursor.fetchone()[0]

        cursor.execute(
            "UPDATE user_test_progress SET current_position = ?, last_updated = CURRENT_TIMESTAMP WHERE user_id = ? AND level = ?",
            (tested_count, current_user.id, request.level)
        )

        conn.commit()
        conn.close()

        # 2. 同步到学习记录表（SQLAlchemy）
        from ..services.learning_service import LearningService
        learning_service = LearningService(db)

        # 根据测试结果确定学习参数
        if request.mastery_status == 'mastered':
            is_correct = True
            confidence = 5  # 认识
        elif request.mastery_status == 'familiar':
            is_correct = True
            confidence = 3  # 熟悉
        else:  # not_mastered
            is_correct = False
            confidence = 1  # 不认识

        # 创建或更新学习记录
        learning_service.create_or_update_learning_record(
            user_id=current_user.id,
            character_id=request.character_id,
            is_correct=is_correct,
            response_time=3.0,  # 默认反应时间
            confidence=confidence
        )

        db.commit()

        return {
            "success": True,
            "message": "测试结果已记录并同步",
            "tested_count": tested_count
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"记录测试结果失败: {str(e)}")

@router.get("/statistics/{level}")
async def get_test_statistics(level: int, current_user = Depends(get_current_user)):
    """获取指定级别的掌握统计"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 获取总数
        cursor.execute(
            "SELECT COUNT(*) FROM characters WHERE level = ? AND pinyin IS NOT NULL AND meaning IS NOT NULL",
            (level,)
        )
        total_count = cursor.fetchone()[0]
        
        # 获取已学会数量
        cursor.execute(
            "SELECT COUNT(*) FROM user_character_mastery WHERE user_id = ? AND level = ? AND mastery_status = 'mastered'",
            (current_user.id, level)
        )
        mastered_count = cursor.fetchone()[0]

        # 获取熟悉数量
        cursor.execute(
            "SELECT COUNT(*) FROM user_character_mastery WHERE user_id = ? AND level = ? AND mastery_status = 'familiar'",
            (current_user.id, level)
        )
        familiar_count = cursor.fetchone()[0]

        # 获取未掌握数量
        cursor.execute(
            "SELECT COUNT(*) FROM user_character_mastery WHERE user_id = ? AND level = ? AND mastery_status = 'not_mastered'",
            (current_user.id, level)
        )
        not_mastered_count = cursor.fetchone()[0]

        # 获取已测试数量
        tested_count = mastered_count + familiar_count + not_mastered_count
        
        # 获取未测试数量
        untested_count = total_count - tested_count
        
        conn.close()
        
        return {
            "level": level,
            "total_characters": total_count,
            "tested_count": tested_count,
            "untested_count": untested_count,
            "mastered_count": mastered_count,
            "familiar_count": familiar_count,
            "not_mastered_count": not_mastered_count,
            "mastery_rate": round((mastered_count / tested_count * 100), 1) if tested_count > 0 else 0,
            "familiar_rate": round((familiar_count / tested_count * 100), 1) if tested_count > 0 else 0,
            "test_completion_rate": round((tested_count / total_count * 100), 1) if total_count > 0 else 0
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取统计信息失败: {str(e)}")
