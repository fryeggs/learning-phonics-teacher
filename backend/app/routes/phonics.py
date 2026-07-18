# -*- coding: utf-8 -*-
"""Phonics curriculum, study session, and progress routes."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..models.database import get_db
from ..schemas.phonics import (
    CompleteFoundationSoundRequest,
    PronunciationAttemptRequest,
    StartPhonicsSessionRequest,
    SubmitPhonicsAnswerRequest,
)
from ..schemas.user import UserResponse
from ..services.phonics_service import PhonicsService
from .auth import get_current_user_dependency

router = APIRouter(prefix="/phonics", tags=["自然拼读英语老师"])


@router.get("/curriculum", summary="Get phonics curriculum")
async def get_curriculum(db: Session = Depends(get_db)):
    service = PhonicsService(db)
    return {"units": service.get_curriculum()}


@router.get("/rules", summary="Get all phonics rules")
async def get_rules(db: Session = Depends(get_db)):
    service = PhonicsService(db)
    units = service.get_curriculum()
    return {"rules": [rule for unit in units for rule in unit["rules"]]}


@router.get("/search", summary="Search phonics rules")
async def search_rules(q: str = Query("", description="grapheme, phoneme, word, or keyword"), db: Session = Depends(get_db)):
    service = PhonicsService(db)
    return {"results": service.search(q)}


@router.get("/analyze", summary="Analyze a word with known phonics rules")
async def analyze_word(word: str = Query(..., min_length=1, description="English word to decode"), db: Session = Depends(get_db)):
    service = PhonicsService(db)
    try:
        return service.analyze_word(word)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/dashboard", summary="Get phonics dashboard")
async def get_dashboard(
    daily_goal: int = Query(10, ge=1, le=60),
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db),
):
    service = PhonicsService(db)
    return service.get_dashboard(current_user.id, daily_goal=daily_goal)


@router.get("/progress", summary="Get phonics progress")
async def get_progress(
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db),
):
    service = PhonicsService(db)
    return service.get_progress(current_user.id)


@router.get("/learning-path", summary="Get evidence-based phonics learning path")
async def get_learning_path(
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db),
):
    service = PhonicsService(db)
    return service.get_learning_path(current_user.id)


@router.get("/foundation", summary="Get foundation sound introduction status")
async def get_foundation_status(
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db),
):
    return PhonicsService(db).get_foundation_status(current_user.id)


@router.post("/foundation/{rule_id}/complete", summary="Complete one foundation sound introduction")
async def complete_foundation_sound(
    rule_id: int,
    request: CompleteFoundationSoundRequest,
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db),
):
    try:
        return PhonicsService(db).complete_foundation_sound(
            current_user.id,
            rule_id,
            request.heard_count,
            request.repetition_count,
            request.blend_completed,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/session/start", summary="Start phonics study session")
async def start_session(
    request: StartPhonicsSessionRequest,
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db),
):
    service = PhonicsService(db)
    if request.session_type == "teacher" and not service.get_foundation_status(current_user.id)["is_complete"]:
        raise HTTPException(status_code=409, detail="请先完成起步声音导入，再开始老师带练")
    try:
        return service.start_session(
            current_user.id,
            request.session_type,
            request.target_count,
            learner_stage=request.learner_stage,
            self_report=request.self_report,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.get("/session/current", summary="Recover the learner's active phonics session")
async def get_current_session(
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db),
):
    service = PhonicsService(db)
    return {"session": service.get_current_session(current_user.id)}


@router.post("/pronunciation-attempts", summary="Record browser pronunciation recognition evidence")
async def record_pronunciation_attempt(
    request: PronunciationAttemptRequest,
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db),
):
    service = PhonicsService(db)
    try:
        return service.record_pronunciation_attempt(
            current_user.id,
            request.target_word,
            request.transcript,
            request.is_recognized,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/session/{session_id}/answer", summary="Submit phonics answer")
async def submit_answer(
    session_id: str,
    request: SubmitPhonicsAnswerRequest,
    current_user: UserResponse = Depends(get_current_user_dependency),
    db: Session = Depends(get_db),
):
    service = PhonicsService(db)
    try:
        return service.submit_answer(current_user.id, session_id, request.answer, request.response_time, request.used_hint)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
