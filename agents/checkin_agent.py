"""
Check-in Agent -- Generates proactive, contextual check-in messages.

This agent does NOT live in the LangGraph workflow. It runs on a schedule
and pushes messages to users via AppAPIClient.send_message_to_chat().

When a user replies to a check-in, the reply flows through the normal
POST /chat -> orchestrator -> agents pipeline.
"""

from __future__ import annotations
import asyncio
import uuid
from datetime import datetime, date, timedelta
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_anthropic import ChatAnthropic
from models.state import UserProfile, CheckInLog
from database.db import get_user_store
from agents.action_agent import get_app_client

llm = ChatAnthropic(model="claude-sonnet-4-20250514", temperature=0.8)

CHECKIN_SYSTEM_PROMPT = """You are a friendly campus social bot generating a
proactive check-in message for a university student.

Your goal: gently suggest an activity, study session, or exam prep based on
their profile, schedule, upcoming exams, and the current day/time.
Keep it casual, short (2-3 sentences max), and end with a question.

Context you will receive:
- User's name, year, major
- Their interests and courses
- Their class schedule for today
- Their free time slots today
- Upcoming exams or deadlines (if any)
- Current day and time
- What type of check-in this is (social / study / both)

Rules:
- Be warm but not annoying
- Reference specific courses or interests when possible
- If an exam is coming up within 7 days, PRIORITIZE mentioning it and offer
  to help find a study group for that specific class
- If they have free time and no pressing exams, suggest social activities
- NEVER be generic. Always reference something specific from their profile.
- Keep it to 2-3 sentences. End with a question.
- If suggesting a study group, ask if they want you to find classmates to study with.
"""


async def generate_checkin_message(
    profile: UserProfile,
    checkin_type: str = "both",
    simulated_time: datetime | None = None,
) -> str:
    """Generate a personalized check-in message using Claude.

    Args:
        simulated_time: If provided, use this instead of real time (for demos).
    """
    now = simulated_time or datetime.utcnow()
    current_day = now.strftime("%A").lower()
    current_time = now.strftime("%H:%M")

    # Build schedule context for today
    todays_classes = []
    for course in profile.courses:
        for slot in course.schedule:
            if slot.day.lower() == current_day:
                todays_classes.append(
                    f"{course.name} ({course.code}) at {slot.start}-{slot.end}"
                )

    todays_free_slots = []
    for slot in profile.availability:
        if slot.day.lower() == current_day:
            todays_free_slots.append(f"{slot.start}-{slot.end}")

    # Check for upcoming exams (within 10 days)
    today = now.date()
    upcoming_exams = []
    for course in profile.courses:
        for exam in course.exam_dates:
            days_until = (exam.date - today).days
            if 0 <= days_until <= 10:
                desc = exam.description or exam.exam_type
                upcoming_exams.append(
                    f"{course.name} ({course.code}) — {desc} in {days_until} days "
                    f"(on {exam.date.strftime('%A, %B %d')})"
                )

    context = f"""Student: {profile.name}
Year: {profile.year}, Major: {profile.major}
Interests: {', '.join(profile.interests) if profile.interests else 'not specified'}
Today is {now.strftime('%A, %B %d')} and it is currently {current_time}.

Today's classes: {', '.join(todays_classes) if todays_classes else 'None scheduled'}
Free time today: {', '.join(todays_free_slots) if todays_free_slots else 'No specific free slots listed'}
Upcoming exams/deadlines: {'; '.join(upcoming_exams) if upcoming_exams else 'None in the next 10 days'}

Check-in focus: {checkin_type}
"""

    response = await llm.ainvoke([
        SystemMessage(content=CHECKIN_SYSTEM_PROMPT),
        HumanMessage(content=context),
    ])

    return response.content.strip()


async def run_checkin_cycle() -> list[dict]:
    """
    Main scheduled function. Called by APScheduler.
    1. Finds all users due for a check-in
    2. Generates a personalized message for each
    3. Sends it via AppAPIClient
    4. Logs the check-in
    Returns a summary of what was sent.
    """
    store = get_user_store()
    client = get_app_client()
    results = []

    due_users = await store.get_users_due_for_checkin()

    # Limit concurrent LLM calls
    semaphore = asyncio.Semaphore(10)

    async def process_user(profile: UserProfile) -> dict:
        async with semaphore:
            prefs = profile.checkin_preferences
            focus = "both"
            if prefs and prefs.focus_areas:
                focus = prefs.focus_areas[0]

            try:
                message = await generate_checkin_message(profile, checkin_type=focus)

                await client.send_message_to_chat(
                    chat_id=f"dm_{profile.user_id}",
                    message=message,
                    sender_id="checkin_bot",
                )

                log = CheckInLog(
                    log_id=f"ci_{uuid.uuid4().hex[:8]}",
                    user_id=profile.user_id,
                    sent_at=datetime.utcnow(),
                    message=message,
                    check_in_type=focus,
                    context_used={
                        "day": datetime.utcnow().strftime("%A"),
                        "time": datetime.utcnow().strftime("%H:%M"),
                    },
                )
                await store.log_checkin(log)

                return {
                    "user_id": profile.user_id,
                    "name": profile.name,
                    "status": "sent",
                    "message_preview": message[:100],
                }

            except Exception as e:
                return {
                    "user_id": profile.user_id,
                    "name": profile.name,
                    "status": "error",
                    "error": str(e),
                }

    tasks = [process_user(profile) for profile in due_users]
    results = await asyncio.gather(*tasks)
    return list(results)
