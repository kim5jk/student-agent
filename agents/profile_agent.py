"""
Profile Agent — Handles user onboarding and profile updates.

Responsibilities:
  - Guide new users through onboarding conversation
  - Extract profile info from natural language messages
  - Parse syllabus images (via Claude Vision API)
  - Keep profiles up to date as users share new info
"""

from __future__ import annotations
import json
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_anthropic import ChatAnthropic
from models.state import AgentState, UserProfile, CourseInfo, TimeSlot
from database.db import get_user_store

# ── LLM for extraction ─────────────────────────────────────────────────────

llm = ChatAnthropic(model="claude-sonnet-4-20250514", temperature=0)

EXTRACTION_PROMPT = """You are a profile extraction agent for a university student app.
Given the user's message and their current profile, extract any NEW information.

Return ONLY valid JSON with these optional fields (omit fields not mentioned):
{
  "name": "string",
  "age": int,
  "year": "freshman|sophomore|junior|senior|grad",
  "major": "string",
  "interests": ["string"],
  "courses": [{"name": "string", "code": "string", "professor": "string"}],
  "availability": [{"day": "monday", "start": "14:00", "end": "16:00"}],
  "bio": "string"
}

Rules:
- Only include fields that the user explicitly mentioned or clearly implied
- For interests, return the full updated list (existing + new)
- For courses, return only NEW courses (not already in profile)
- For availability, return only NEW slots
- If the message contains no profile-relevant info, return {}
"""

ONBOARDING_STEPS = [
    {
        "step": 0,
        "ask": "Welcome! I'd love to help you connect with other students. What's your name, and what year are you?",
        "fields": ["name", "year"],
    },
    {
        "step": 1,
        "ask": "Nice to meet you! What's your major, and what classes are you taking this semester? (You can also upload a screenshot of your schedule later!)",
        "fields": ["major", "courses"],
    },
    {
        "step": 2,
        "ask": "What are some things you enjoy doing outside of class? Sports, gaming, music, anything goes!",
        "fields": ["interests"],
    },
    {
        "step": 3,
        "ask": "Last thing — when are you usually free to hang out or study? Like 'Tuesdays and Thursdays after 3pm'",
        "fields": ["availability"],
    },
]


async def run_profile_agent(state: AgentState) -> AgentState:
    """
    Main entry point for the profile agent.
    Routes between onboarding flow and ad-hoc profile updates.
    """
    store = get_user_store()
    profile = await store.get_profile(state.user_id)

    if state.intent == "onboarding" or (profile is None and state.intent != "general_chat"):
        return await _handle_onboarding(state, profile, store)
    elif state.intent == "profile_update":
        return await _handle_profile_update(state, profile, store)
    else:
        # Load profile into state for downstream agents
        state.user_profile = profile
        return state


async def _handle_onboarding(
    state: AgentState,
    existing_profile: UserProfile | None,
    store,
) -> AgentState:
    """Walk user through the onboarding steps."""

    # Create skeleton profile if new user
    if existing_profile is None:
        existing_profile = UserProfile(user_id=state.user_id, name="")
        await store.upsert_profile(existing_profile)

    # Extract info from current message
    updates = await _extract_profile_info(state.user_message, existing_profile)
    if updates:
        state.profile_updates = updates
        existing_profile = await _apply_updates(existing_profile, updates, store)

    state.user_profile = existing_profile

    # Determine which onboarding step we're on
    step = _get_onboarding_step(existing_profile)

    if step >= len(ONBOARDING_STEPS):
        state.onboarding_complete = True
        state.response = (
            f"You're all set, {existing_profile.name}! "
            "I now know your schedule, interests, and availability. "
            "Whenever you want to find people to hang out with or study with, "
            "just tell me — like 'I want to play basketball this Thursday afternoon' "
            "and I'll find people for you!"
        )
    else:
        state.onboarding_step = step
        state.response = ONBOARDING_STEPS[step]["ask"]

    return state


async def _handle_profile_update(
    state: AgentState,
    profile: UserProfile | None,
    store,
) -> AgentState:
    """Handle ad-hoc profile updates from conversation."""

    if profile is None:
        state.intent = "onboarding"
        return await _handle_onboarding(state, profile, store)

    updates = await _extract_profile_info(state.user_message, profile)

    if updates:
        state.profile_updates = updates
        profile = await _apply_updates(profile, updates, store)
        state.user_profile = profile

        changed = ", ".join(updates.keys())
        state.response = f"Got it! I've updated your {changed}. Anything else?"
    else:
        state.response = "I couldn't find any profile info to update in that message. What would you like to change?"

    return state


# ── Helpers ─────────────────────────────────────────────────────────────────

async def _extract_profile_info(message: str, current_profile: UserProfile) -> dict:
    """Use LLM to extract structured profile data from natural language."""

    profile_summary = json.dumps({
        "name": current_profile.name,
        "year": current_profile.year,
        "major": current_profile.major,
        "interests": current_profile.interests,
        "courses": [c.code or c.name for c in current_profile.courses],
    }, indent=2)

    response = await llm.ainvoke([
        SystemMessage(content=EXTRACTION_PROMPT),
        HumanMessage(content=f"Current profile:\n{profile_summary}\n\nUser message: {message}"),
    ])

    try:
        # Strip markdown fences if present
        text = response.content.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0]
        return json.loads(text)
    except (json.JSONDecodeError, IndexError):
        return {}


async def _apply_updates(
    profile: UserProfile,
    updates: dict,
    store,
) -> UserProfile:
    """Apply extracted updates to the profile and persist."""

    if "name" in updates:
        profile.name = updates["name"]
    if "age" in updates:
        profile.age = updates["age"]
    if "year" in updates:
        profile.year = updates["year"]
    if "major" in updates:
        profile.major = updates["major"]
    if "bio" in updates:
        profile.bio = updates["bio"]

    if "interests" in updates:
        # Merge, don't replace
        existing = set(i.lower() for i in profile.interests)
        for interest in updates["interests"]:
            if interest.lower() not in existing:
                profile.interests.append(interest)

    if "courses" in updates:
        existing_codes = set(
            c.code.upper() for c in profile.courses if c.code
        )
        for course_data in updates["courses"]:
            if not course_data.get("name"):
                course_data["name"] = course_data.get("code") or "Unknown"
            code = (course_data.get("code") or "").upper()
            if code and code not in existing_codes:
                profile.courses.append(CourseInfo(**course_data))
            elif not code:
                profile.courses.append(CourseInfo(**course_data))

    if "availability" in updates:
        for slot_data in updates["availability"]:
            profile.availability.append(TimeSlot(**slot_data))

    await store.upsert_profile(profile)
    return profile


def _get_onboarding_step(profile: UserProfile) -> int:
    """Determine which onboarding step to show based on profile completeness."""
    if not profile.name or not profile.year:
        return 0
    if not profile.major and not profile.courses:
        return 1
    if not profile.interests:
        return 2
    if not profile.availability:
        return 3
    return len(ONBOARDING_STEPS)  # done
