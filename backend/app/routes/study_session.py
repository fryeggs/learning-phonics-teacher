# -*- coding: utf-8 -*-
"""
学习会话API路由
提供实时学习会话功能，包括智能出题、答题记录、实时反馈
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid
from ..models.database import get_db
from ..models.character import Character
from ..services.learning_service import LearningService
from ..services.character_service import CharacterService
from ..utils.sentence_generator import SentenceGenerator
from ..utils.learning_algorithm import SpacedRepetitionAlgorithm, FamiliarCharacterStrategy
from ..schemas.user import UserResponse
from ..schemas.learning import StudySession
from .auth import get_current_user_dependency

# 创建路由器
router = APIRouter(prefix="/study", tags=["学习会话"])

# 存储活跃的学习会话（实际项目中应使用Redis等缓存）
active_sessions: Dict[str, Dict[str, Any]] = {}

from pydantic import BaseModel
from typing import Optional

class StartSessionRequest(BaseModel):
    session_type: str = "adaptive"
    target_count: int = 10
    character_id: Optional[int] = None  # 指定特定汉字ID

@router.post("/session/start", summary="开始学习会话")
async def start_study_session(
    request: StartSessionRequest,
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """
    开始新的学习会话
    
    参数:
    - session_type: 会话类型（adaptive=自适应, review=复习, new_characters=新字学习）
    - target_count: 目标学习汉字数量
    """
    learning_service = LearningService(db)
    char_service = CharacterService(db)
    
    # 生成会话ID
    session_id = str(uuid.uuid4())
    
    # 根据会话类型获取学习汉字 - 使用新的优先级策略
    if request.character_id:
        # 指定特定汉字学习
        character = db.query(Character).filter(Character.id == request.character_id).first()
        if not character:
            raise HTTPException(status_code=404, detail="指定的汉字不存在")
        characters = [character]
    elif request.session_type == "review":
        characters = learning_service.get_characters_for_review_with_priority(current_user.id, request.target_count)
    elif request.session_type == "new_characters":
        characters = char_service.get_recommended_characters(current_user.id, request.target_count)
    else:  # adaptive - 使用新的优先级算法
        characters = learning_service.get_characters_for_study(current_user.id, request.target_count)
    
    if not characters:
        raise HTTPException(status_code=404, detail="没有找到合适的学习汉字")
    
    # 创建会话数据
    session_data = {
        "session_id": session_id,
        "user_id": current_user.id,
        "session_type": request.session_type,
        "characters": [
            {
                "id": char.id,
                "character": char.character,
                "pinyin": char.pinyin,
                "meaning": char.meaning,
                "difficulty": char.difficulty
            } for char in characters
        ],
        "current_index": 0,
        "correct_count": 0,
        "total_attempts": 0,
        "start_time": datetime.now().isoformat(),
        "answers": []
    }
    
    # 存储会话
    active_sessions[session_id] = session_data
    
    # 生成第一个汉字的学习内容
    first_character = session_data["characters"][0]
    learning_content = await _generate_learning_content(
        first_character, current_user.id, db
    )
    
    return {
        "session_id": session_id,
        "session_type": request.session_type,
        "total_characters": len(characters),
        "current_character": first_character,
        "learning_content": learning_content,
        "progress": {
            "current": 1,
            "total": len(characters),
            "correct": 0,
            "percentage": 0
        }
    }

@router.get("/session/{session_id}", summary="获取学习会话状态")
async def get_session_status(
    session_id: str,
    current_user: UserResponse = Depends(get_current_user_dependency)
):
    """获取学习会话的当前状态"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="学习会话不存在")
    
    session = active_sessions[session_id]
    
    if session["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="无权访问此会话")
    
    current_char = session["characters"][session["current_index"]]
    
    return {
        "session_id": session_id,
        "current_character": current_char,
        "progress": {
            "current": session["current_index"] + 1,
            "total": len(session["characters"]),
            "correct": session["correct_count"],
            "percentage": round((session["current_index"] / len(session["characters"])) * 100, 1)
        },
        "session_stats": {
            "total_attempts": session["total_attempts"],
            "accuracy": round((session["correct_count"] / session["total_attempts"]) * 100, 1) if session["total_attempts"] > 0 else 0,
            "elapsed_time": _calculate_elapsed_time(session["start_time"])
        }
    }

@router.post("/session/{session_id}/answer", summary="提交答案")
async def submit_answer(
    session_id: str,
    answer_data: Dict[str, Any],
    background_tasks: BackgroundTasks,
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """
    提交学习答案
    
    参数:
    - is_correct: 是否正确
    - response_time: 反应时间（秒）
    - confidence: 信心程度（1-5）
    """
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="学习会话不存在")
    
    session = active_sessions[session_id]
    
    if session["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="无权访问此会话")
    
    # 获取当前汉字
    current_char = session["characters"][session["current_index"]]
    is_correct = answer_data.get("is_correct", False)
    response_time = answer_data.get("response_time", 0)
    confidence = answer_data.get("confidence", 3)
    
    # 记录答案
    answer_record = {
        "character_id": current_char["id"],
        "character": current_char["character"],
        "is_correct": is_correct,
        "response_time": response_time,
        "confidence": confidence,
        "timestamp": datetime.now().isoformat()
    }
    
    session["answers"].append(answer_record)
    session["total_attempts"] += 1
    
    if is_correct:
        session["correct_count"] += 1
    
    # 后台更新学习记录
    background_tasks.add_task(
        _update_learning_record,
        db, current_user.id, current_char["id"], is_correct, response_time, confidence
    )
    
    # 移动到下一个汉字
    session["current_index"] += 1
    
    # 检查是否完成会话
    if session["current_index"] >= len(session["characters"]):
        # 会话完成
        session_summary = _generate_session_summary(session)
        
        # 清理会话
        del active_sessions[session_id]
        
        return {
            "session_completed": True,
            "summary": session_summary
        }
    
    # 继续下一个汉字
    next_character = session["characters"][session["current_index"]]
    learning_content = await _generate_learning_content(
        next_character, current_user.id, db
    )
    
    return {
        "session_completed": False,
        "feedback": _generate_answer_feedback(is_correct, current_char),
        "next_character": next_character,
        "learning_content": learning_content,
        "progress": {
            "current": session["current_index"] + 1,
            "total": len(session["characters"]),
            "correct": session["correct_count"],
            "percentage": round((session["current_index"] / len(session["characters"])) * 100, 1)
        }
    }

@router.post("/session/{session_id}/pause", summary="暂停学习会话")
async def pause_session(
    session_id: str,
    current_user: UserResponse = Depends(get_current_user_dependency)
):
    """暂停学习会话"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="学习会话不存在")
    
    session = active_sessions[session_id]
    
    if session["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="无权访问此会话")
    
    session["paused_at"] = datetime.now().isoformat()
    
    return {"message": "会话已暂停", "session_id": session_id}

@router.post("/session/{session_id}/resume", summary="恢复学习会话")
async def resume_session(
    session_id: str,
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db)
):
    """恢复学习会话"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="学习会话不存在")
    
    session = active_sessions[session_id]
    
    if session["user_id"] != current_user.id:
        raise HTTPException(status_code=403, detail="无权访问此会话")
    
    if "paused_at" in session:
        del session["paused_at"]
    
    # 获取当前汉字的学习内容
    current_char = session["characters"][session["current_index"]]
    learning_content = await _generate_learning_content(
        current_char, current_user.id, db
    )
    
    return {
        "message": "会话已恢复",
        "current_character": current_char,
        "learning_content": learning_content
    }

async def _generate_learning_content(
    character: Dict[str, Any],
    user_id: int,
    db: Session
) -> Dict[str, Any]:
    """生成学习内容"""
    sentence_generator = SentenceGenerator(db)
    
    # 生成学习句子
    sentences = sentence_generator.generate_learning_sentences(
        user_id, character["id"], count=3
    )
    
    return {
        "character_info": character,
        "sentences": sentences,
        "learning_tips": _generate_learning_tips(character),
        "media_urls": {
            "audio": f"/media/audio/{character['character']}.mp3",
            "video": f"/media/video/{character['character']}_writing.mp4",
            "image": f"/media/images/{character['character']}.png"
        }
    }

def _generate_learning_tips(character: Dict[str, Any]) -> List[str]:
    """生成学习提示"""
    tips = [
        f"这个字是'{character['character']}'，读音是{character['pinyin']}",
        f"意思是：{character['meaning']}",
        "仔细观察这个字的结构和笔画",
        "试着在心里默写这个字几遍"
    ]
    
    return tips

def _generate_answer_feedback(is_correct: bool, character: Dict[str, Any]) -> Dict[str, Any]:
    """生成答案反馈"""
    if is_correct:
        return {
            "type": "success",
            "message": f"太棒了！你答对了'{character['character']}'字！",
            "encouragement": "继续保持，你做得很好！"
        }
    else:
        return {
            "type": "error",
            "message": f"这个字是'{character['character']}'，读音是{character['pinyin']}",
            "hint": f"意思是：{character['meaning']}",
            "encouragement": "没关系，多练习几次就会记住的！"
        }

def _generate_session_summary(session: Dict[str, Any]) -> Dict[str, Any]:
    """生成会话总结"""
    total_chars = len(session["characters"])
    correct_count = session["correct_count"]
    total_attempts = session["total_attempts"]
    accuracy = (correct_count / total_attempts) * 100 if total_attempts > 0 else 0
    
    return {
        "total_characters": total_chars,
        "correct_answers": correct_count,
        "total_attempts": total_attempts,
        "accuracy_rate": round(accuracy, 1),
        "session_duration": _calculate_elapsed_time(session["start_time"]),
        "performance_level": _get_performance_level(accuracy),
        "recommendations": _generate_recommendations(accuracy, session["answers"])
    }

def _calculate_elapsed_time(start_time: str) -> str:
    """计算经过时间"""
    start = datetime.fromisoformat(start_time)
    elapsed = datetime.now() - start
    minutes = int(elapsed.total_seconds() // 60)
    seconds = int(elapsed.total_seconds() % 60)
    return f"{minutes}分{seconds}秒"

def _get_performance_level(accuracy: float) -> str:
    """获取表现等级"""
    if accuracy >= 90:
        return "优秀"
    elif accuracy >= 80:
        return "良好"
    elif accuracy >= 70:
        return "一般"
    else:
        return "需要加强"

def _generate_recommendations(accuracy: float, answers: List[Dict]) -> List[str]:
    """生成学习建议"""
    recommendations = []
    
    if accuracy < 70:
        recommendations.append("建议放慢学习节奏，多花时间理解每个汉字")
        recommendations.append("可以重复练习错误的汉字")
    elif accuracy < 85:
        recommendations.append("表现不错！可以适当增加学习难度")
    else:
        recommendations.append("表现优秀！可以尝试学习更多新汉字")
    
    # 分析反应时间
    avg_response_time = sum(a.get("response_time", 0) for a in answers) / len(answers) if answers else 0
    
    if avg_response_time > 8:
        recommendations.append("反应时间较长，建议多练习提高熟练度")
    elif avg_response_time < 3:
        recommendations.append("反应很快！说明掌握得很好")
    
    return recommendations

async def _update_learning_record(
    db: Session,
    user_id: int,
    character_id: int,
    is_correct: bool,
    response_time: float,
    confidence: int = 3
):
    """后台更新学习记录"""
    learning_service = LearningService(db)
    learning_service.create_or_update_learning_record(
        user_id, character_id, is_correct, response_time, confidence
    )
