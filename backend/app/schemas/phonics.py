# -*- coding: utf-8 -*-
"""Pydantic schemas for phonics APIs."""

from typing import Optional

from pydantic import BaseModel, Field


class StartPhonicsSessionRequest(BaseModel):
    session_type: str = Field("adaptive", description="adaptive or review")
    target_count: int = Field(10, ge=1, le=60)
    learner_stage: str = Field("auto", pattern=r"^(auto|new|some|confident)$")
    self_report: Optional[str] = Field(None, max_length=40)


class SubmitPhonicsAnswerRequest(BaseModel):
    answer: str = Field("", description="Learner answer")
    response_time: Optional[float] = None
    used_hint: bool = False


class PronunciationAttemptRequest(BaseModel):
    target_word: str = Field(..., min_length=1, max_length=80, pattern=r"^[A-Za-z']+$")
    transcript: str = Field("", max_length=200)
    is_recognized: bool


class CompleteFoundationSoundRequest(BaseModel):
    heard_count: int = Field(..., ge=1, le=20)
    repetition_count: int = Field(..., ge=3, le=20)
    blend_completed: bool = False
