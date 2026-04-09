"""
FastAPI entry point — the REST API that the host app integrates with.

The host app sends user messages here via webhook, and this returns
the bot's response + any actions taken.

Endpoints:
  POST /chat          — Process a user message
  GET  /profile/{id}  — Get a user's profile
  POST /syllabus      — Upload & parse a syllabus image
  GET  /health        — Health check
"""

from __future__ import annotations
import base64
from dotenv import load_dotenv
load_dotenv(override=True)

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from contextlib import asynccontextmanager

from orchestrator import process_message
from database.db import get_user_store
from scheduler import start_scheduler, shutdown_scheduler


# ── App Lifecycle ───────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup/shutdown hooks."""
    print("Starting Student Agent API...")
    start_scheduler()
    yield
    print("Shutting down...")
    shutdown_scheduler()


app = FastAPI(
    title="Student Matching Agent API",
    version="0.1.0",
    lifespan=lifespan,
)


# ── Request/Response Models ─────────────────────────────────────────────────

class ChatRequest(BaseModel):
    user_id: str
    message: str
    conversation_history: list[dict] = []
    # For continuing a confirmation flow
    needs_confirmation: bool = False
    confirmation_context: dict = {}


class ChatResponse(BaseModel):
    response: str
    intent: str
    needs_confirmation: bool = False
    confirmation_context: dict = {}
    actions_taken: list[str] = []
    group_chat_id: str | None = None


class SyllabusUploadRequest(BaseModel):
    user_id: str
    image_base64: str  # base64-encoded image
    filename: str | None = None


class ProfileResponse(BaseModel):
    user_id: str
    name: str
    year: str | None
    major: str | None
    interests: list[str]
    courses: list[dict]
    availability: list[dict]


# ── Endpoints ───────────────────────────────────────────────────────────────

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(req: ChatRequest):
    """
    Main chat endpoint. The host app sends every user message here.

    The orchestrator classifies intent, routes to the right agent,
    and returns a response + any side effects (group chats, invites).
    """
    result = await process_message(
        user_id=req.user_id,
        message=req.message,
        conversation_history=req.conversation_history,
        needs_confirmation=req.needs_confirmation,
        confirmation_context=req.confirmation_context,
    )
    return ChatResponse(**result)


@app.get("/profile/{user_id}", response_model=ProfileResponse)
async def get_profile(user_id: str):
    """Retrieve a user's profile."""
    store = get_user_store()
    profile = await store.get_profile(user_id)

    if not profile:
        raise HTTPException(status_code=404, detail="User profile not found")

    return ProfileResponse(
        user_id=profile.user_id,
        name=profile.name,
        year=profile.year,
        major=profile.major,
        interests=profile.interests,
        courses=[c.model_dump() for c in profile.courses],
        availability=[s.model_dump() for s in profile.availability],
    )


@app.post("/syllabus")
async def upload_syllabus(req: SyllabusUploadRequest):
    """
    Parse a syllabus image using Claude Vision and update the user's courses.

    The host app sends the image as base64, we parse it, and update
    the user's profile with extracted course info.
    """
    from langchain_anthropic import ChatAnthropic
    from langchain_core.messages import HumanMessage
    import json

    store = get_user_store()
    profile = await store.get_profile(req.user_id)

    if not profile:
        raise HTTPException(status_code=404, detail="User not found. Complete onboarding first.")

    # Use Claude Vision to extract course info
    vision_llm = ChatAnthropic(model="claude-sonnet-4-20250514")

    response = await vision_llm.ainvoke([
        HumanMessage(content=[
            {
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": "image/png",
                    "data": req.image_base64,
                },
            },
            {
                "type": "text",
                "text": (
                    "Extract all courses from this syllabus/schedule image. "
                    "Return ONLY a JSON array of objects with fields: "
                    'name, code, professor, schedule (array of {day, start, end}). '
                    "If a field is not visible, omit it."
                ),
            },
        ])
    ])

    try:
        text = response.content.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0]
        courses_data = json.loads(text)
    except (json.JSONDecodeError, IndexError):
        raise HTTPException(status_code=422, detail="Could not parse syllabus image")

    # Update profile with extracted courses
    from models.state import CourseInfo, TimeSlot

    new_courses = []
    for cd in courses_data:
        schedule = []
        for s in cd.get("schedule", []):
            schedule.append(TimeSlot(day=s["day"], start=s["start"], end=s["end"]))

        new_courses.append(CourseInfo(
            name=cd.get("name", "Unknown"),
            code=cd.get("code"),
            professor=cd.get("professor"),
            schedule=schedule,
        ))

    # Merge with existing courses
    existing_codes = {c.code for c in profile.courses if c.code}
    for nc in new_courses:
        if nc.code and nc.code not in existing_codes:
            profile.courses.append(nc)
        elif not nc.code:
            profile.courses.append(nc)

    await store.upsert_profile(profile)

    return {
        "status": "success",
        "courses_extracted": len(new_courses),
        "courses": [c.model_dump() for c in new_courses],
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "0.1.0"}


# ── Check-in Preference Models ─────────────────────────────────────────────

class CheckInPreferencesRequest(BaseModel):
    enabled: bool = True
    frequency: str = "once_daily"
    preferred_times: list[str] = ["09:00"]
    quiet_hours_start: str = "22:00"
    quiet_hours_end: str = "08:00"
    focus_areas: list[str] = ["both"]
    timezone: str = "America/New_York"


# ── Check-in Endpoints ─────────────────────────────────────────────────────

@app.get("/checkin/preferences/{user_id}")
async def get_checkin_preferences(user_id: str):
    """Get a user's check-in preferences."""
    store = get_user_store()
    profile = await store.get_profile(user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User not found")
    prefs = profile.checkin_preferences
    if not prefs:
        return {"user_id": user_id, "preferences": None, "status": "not_configured"}
    return {
        "user_id": user_id,
        "preferences": prefs.model_dump(),
        "status": "active" if prefs.enabled else "paused",
    }


@app.put("/checkin/preferences/{user_id}")
async def update_checkin_preferences(user_id: str, req: CheckInPreferencesRequest):
    """Create or update a user's check-in preferences."""
    from models.state import CheckInPreferences

    store = get_user_store()
    profile = await store.get_profile(user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User not found")

    prefs = CheckInPreferences(
        enabled=req.enabled,
        frequency=req.frequency,
        preferred_times=req.preferred_times,
        quiet_hours_start=req.quiet_hours_start,
        quiet_hours_end=req.quiet_hours_end,
        focus_areas=req.focus_areas,
        timezone=req.timezone,
    )
    await store.update_checkin_preferences(user_id, prefs)
    return {
        "user_id": user_id,
        "preferences": prefs.model_dump(),
        "status": "active" if prefs.enabled else "paused",
    }


@app.delete("/checkin/preferences/{user_id}")
async def disable_checkin(user_id: str):
    """Disable check-ins for a user."""
    store = get_user_store()
    profile = await store.get_profile(user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="User not found")

    if profile.checkin_preferences:
        profile.checkin_preferences.enabled = False
        await store.upsert_profile(profile)

    return {"user_id": user_id, "status": "disabled"}


@app.get("/checkin/logs/{user_id}")
async def get_checkin_logs(user_id: str, hours: int = 48):
    """Get recent check-in logs for a user."""
    store = get_user_store()
    logs = await store.get_recent_checkins(user_id, hours=hours)
    return {
        "logs": [log.model_dump() for log in logs],
        "count": len(logs),
    }


@app.post("/checkin/trigger")
async def trigger_checkin_cycle():
    """Manually trigger a check-in cycle (for testing/debugging)."""
    from agents.checkin_agent import run_checkin_cycle
    results = await run_checkin_cycle()
    return {"results": results, "count": len(results)}


# ── Run ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
