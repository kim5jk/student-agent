"""
Shared state definitions for the multi-agent orchestrator.
This is the "memory" that flows between agents in the graph.
"""

from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel, Field
from datetime import datetime, date


# ── User Profile (stored in DB, loaded into state when needed) ──────────────

class TimeSlot(BaseModel):
    day: str  # "monday", "tuesday", etc.
    start: str  # "14:00"
    end: str  # "16:00"


class ExamDate(BaseModel):
    exam_type: str  # "midterm", "final", "quiz", "project_due"
    date: date
    description: str | None = None


class CourseInfo(BaseModel):
    name: str
    code: str | None = None
    professor: str | None = None
    schedule: list[TimeSlot] = []
    semester: str | None = None
    exam_dates: list[ExamDate] = []


class CheckInPreferences(BaseModel):
    """User-configurable check-in settings."""
    enabled: bool = True
    frequency: Literal["once_daily", "twice_daily", "weekly"] = "once_daily"
    preferred_times: list[str] = Field(
        default_factory=lambda: ["09:00"]
    )  # HH:MM format
    quiet_hours_start: str = "22:00"
    quiet_hours_end: str = "08:00"
    focus_areas: list[Literal["social", "study", "both"]] = Field(
        default_factory=lambda: ["both"]
    )
    timezone: str = "America/New_York"


class CheckInLog(BaseModel):
    """Record of a single check-in sent to a user."""
    log_id: str
    user_id: str
    sent_at: datetime
    message: str
    check_in_type: Literal["social", "study", "both"]
    context_used: dict = {}


class UserProfile(BaseModel):
    user_id: str
    name: str
    age: int | None = None
    year: Literal["freshman", "sophomore", "junior", "senior", "grad"] | None = None
    major: str | None = None
    courses: list[CourseInfo] = []
    interests: list[str] = []
    availability: list[TimeSlot] = []
    bio: str | None = None
    checkin_preferences: CheckInPreferences | None = None
    privacy_settings: dict = Field(default_factory=lambda: {
        "share_schedule": True,
        "share_interests": True,
        "share_age": True,
        "discoverable": True,
    })
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


# ── Match Result ────────────────────────────────────────────────────────────

class MatchCandidate(BaseModel):
    user_id: str
    name: str
    score: float  # 0.0 - 1.0
    match_reasons: list[str]  # ["same class: MECH601", "available Tue 3-5pm"]


class MatchResult(BaseModel):
    candidates: list[MatchCandidate] = []
    query_type: str = ""  # "social", "study", "general"
    activity: str = ""
    constraints_used: dict = {}


# ── The Graph State (flows through every node in LangGraph) ─────────────────

class AgentState(BaseModel):
    """
    Central state object that every agent reads from and writes to.
    LangGraph passes this through each node in the workflow.
    """

    # ── Input ──
    user_id: str
    user_message: str
    conversation_history: list[dict] = []

    # ── Routing ──
    intent: Literal[
        "onboarding",
        "profile_update",
        "match_request",
        "general_chat",
        "unknown",
    ] = "unknown"

    # ── Profile Agent Output ──
    user_profile: UserProfile | None = None
    profile_updates: dict = {}  # partial updates extracted from message
    onboarding_step: int = 0
    onboarding_complete: bool = False

    # ── Cross-Reference Agent Output ──
    match_result: MatchResult | None = None

    # ── Action Agent Output ──
    actions_taken: list[str] = []  # ["group_chat_created", "invites_sent"]
    group_chat_id: str | None = None

    # ── Response ──
    response: str = ""
    needs_confirmation: bool = False
    confirmation_context: dict = {}

    class Config:
        arbitrary_types_allowed = True
