"""
Demo script — Simulates the full user journey.

Run this to see how the agent system works end-to-end
without needing the actual app or database.

Usage:
  cd student_agent
  python demo.py

(Requires ANTHROPIC_API_KEY in environment)
"""

import asyncio
import sys
import os

# Add parent to path so imports work
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv(override=True)

from orchestrator import process_message
from database.db import get_user_store
from models.state import UserProfile, TimeSlot, CourseInfo, ExamDate


async def seed_demo_users():
    """Pre-populate the DB with a few fake users so matching works."""
    store = get_user_store()

    users = [
        UserProfile(
            user_id="user_alice",
            name="Alice Kim",
            age=20,
            year="sophomore",
            major="Computer Science",
            interests=["basketball", "coding", "anime"],
            courses=[
                CourseInfo(name="Data Structures", code="CS201"),
                CourseInfo(name="Linear Algebra", code="MATH301"),
            ],
            availability=[
                TimeSlot(day="tuesday", start="14:00", end="17:00"),
                TimeSlot(day="thursday", start="14:00", end="17:00"),
            ],
        ),
        UserProfile(
            user_id="user_bob",
            name="Bob Martinez",
            age=21,
            year="junior",
            major="Mechanical Engineering",
            interests=["basketball", "gym", "hiking"],
            courses=[
                CourseInfo(
                    name="Thermodynamics", code="MECH301",
                    exam_dates=[ExamDate(exam_type="midterm", date="2026-04-14", description="Midterm Exam")],
                ),
                CourseInfo(
                    name="Linear Algebra", code="MATH301",
                    exam_dates=[ExamDate(exam_type="midterm", date="2026-04-15", description="Midterm Exam")],
                ),
            ],
            availability=[
                TimeSlot(day="tuesday", start="15:00", end="18:00"),
                TimeSlot(day="friday", start="10:00", end="14:00"),
            ],
        ),
        UserProfile(
            user_id="user_carol",
            name="Carol Zhang",
            age=22,
            year="senior",
            major="Biomedical Engineering",
            interests=["basketball", "photography", "cooking"],
            courses=[
                CourseInfo(name="Biomechanics", code="BME401"),
            ],
            availability=[
                TimeSlot(day="tuesday", start="13:00", end="16:00"),
                TimeSlot(day="wednesday", start="09:00", end="12:00"),
            ],
        ),
        UserProfile(
            user_id="user_dave",
            name="Dave Patel",
            age=19,
            year="sophomore",
            major="Computer Science",
            interests=["gaming", "chess", "coding"],
            courses=[
                CourseInfo(name="Data Structures", code="CS201"),
                CourseInfo(name="Physics II", code="PHYS202"),
            ],
            availability=[
                TimeSlot(day="monday", start="16:00", end="19:00"),
                TimeSlot(day="tuesday", start="16:00", end="19:00"),
            ],
        ),
    ]

    for user in users:
        await store.upsert_profile(user)
    print(f"✅ Seeded {len(users)} demo users\n")


async def simulate_conversation():
    """Walk through the full user journey."""

    print("=" * 60)
    print("🎓 STUDENT MATCHING AGENT — DEMO")
    print("=" * 60)

    await seed_demo_users()

    user_id = "user_jueseok"
    history = []

    # Simulate a sequence of messages
    messages = [
        # Step 1: New user triggers onboarding
        "Hey, what's up?",

        # Step 2: Provide name and year
        "I'm Jueseok, I'm a grad student",

        # Step 3: Major and classes
        "I'm in Mechanical Engineering, taking MECH301 and MATH301 this semester",

        # Step 4: Interests
        "I like basketball, pickleball, and coding",

        # Step 5: Availability
        "I'm free Tuesdays from 3 to 5pm and Fridays after 2",

        # Step 6: Now make a match request!
        "I want to play basketball Tuesday afternoon with people around my level",

        # Step 7: Confirm the match
        # "Yes, create the group chat!",
    ]

    needs_confirm = False
    confirm_ctx = {}

    for msg in messages:
        print(f"\n👤 User: {msg}")
        print("-" * 40)

        result = await process_message(
            user_id=user_id,
            message=msg,
            conversation_history=history,
            needs_confirmation=needs_confirm,
            confirmation_context=confirm_ctx,
        )

        print(f"🤖 Bot: {result['response']}")
        print(f"   [intent: {result['intent']}]")

        if result["actions_taken"]:
            print(f"   [actions: {result['actions_taken']}]")
        if result["group_chat_id"]:
            print(f"   [group_chat: {result['group_chat_id']}]")

        # Update conversation history
        history.append({"role": "user", "content": msg})
        history.append({"role": "assistant", "content": result["response"]})

        # Track confirmation state
        needs_confirm = result["needs_confirmation"]
        confirm_ctx = result.get("confirmation_context", {})

    print("\n" + "=" * 60)
    print("✅ Demo complete!")
    print("=" * 60)

    # Show final profile
    store = get_user_store()
    profile = await store.get_profile(user_id)
    if profile:
        print(f"\n📋 Final profile for {profile.name}:")
        print(f"   Year: {profile.year}")
        print(f"   Major: {profile.major}")
        print(f"   Courses: {[c.code or c.name for c in profile.courses]}")
        print(f"   Interests: {profile.interests}")
        print(f"   Availability: {[(s.day, s.start, s.end) for s in profile.availability]}")


async def demo_checkin_system():
    """
    Demonstrate the proactive check-in flow.

    Scenario: It's Tuesday at 12:00 (lunchtime). Jueseok already has a profile.
    The bot reaches out FIRST, then Jueseok replies and the system matches him.
    """
    from datetime import datetime as dt
    from agents.checkin_agent import generate_checkin_message

    print("\n" + "=" * 60)
    print("PROACTIVE CHECK-IN DEMO")
    print("Scenario: Tuesday, 12:00pm — bot initiates conversation")
    print("=" * 60)

    store = get_user_store()

    # Jueseok's profile already exists from the onboarding demo above.
    # The bot checks in at lunchtime on Tuesday.
    user_id = "user_jueseok"
    profile = await store.get_profile(user_id)

    if not profile:
        print("(Jueseok's profile not found — run the onboarding demo first)")
        return

    # Simulate Tuesday at noon
    tuesday_noon = dt(2026, 4, 7, 12, 0)  # a Tuesday

    # --- Bot initiates: social check-in ---
    print(f"\n[Tuesday 12:00pm — Scheduler triggers check-in for {profile.name}]")
    print("-" * 40)

    checkin_msg = await generate_checkin_message(
        profile, checkin_type="social", simulated_time=tuesday_noon,
    )
    print(f"🤖 Bot: {checkin_msg}")
    print(f"   [STUB] Sent to dm_{user_id}")

    # --- Jueseok replies ---
    history = [
        {"role": "assistant", "content": checkin_msg},
    ]

    replies = [
        "Yeah I'm down for basketball! Can you find me people?",
    ]

    for msg in replies:
        print(f"\n👤 User: {msg}")
        print("-" * 40)

        result = await process_message(
            user_id=user_id,
            message=msg,
            conversation_history=history,
        )

        print(f"🤖 Bot: {result['response']}")
        print(f"   [intent: {result['intent']}]")

        if result["actions_taken"]:
            print(f"   [actions: {result['actions_taken']}]")

        history.append({"role": "user", "content": msg})
        history.append({"role": "assistant", "content": result["response"]})

    # --- Scenario 2: Midterm reminder (1 week before exam) ---
    print("\n" + "=" * 60)
    print("MIDTERM REMINDER DEMO")
    print("Scenario: Tuesday, 12:00pm — MECH301 midterm in 7 days")
    print("=" * 60)

    # Add midterm exam dates to Jueseok's courses too
    from models.state import ExamDate as ExamDateModel
    for course in profile.courses:
        if course.code == "MECH301":
            course.exam_dates = [
                ExamDateModel(exam_type="midterm", date="2026-04-14", description="Midterm Exam")
            ]
        elif course.code == "MATH301":
            course.exam_dates = [
                ExamDateModel(exam_type="midterm", date="2026-04-15", description="Midterm Exam")
            ]
    await store.upsert_profile(profile)

    print(f"\n[Tuesday 12:00pm — Scheduler detects MECH301 midterm in 7 days]")
    print("-" * 40)

    midterm_msg = await generate_checkin_message(
        profile, checkin_type="study", simulated_time=tuesday_noon,
    )
    print(f"🤖 Bot: {midterm_msg}")
    print(f"   [STUB] Sent to dm_{user_id}")

    # Jueseok replies wanting a study group
    history2 = [{"role": "assistant", "content": midterm_msg}]

    replies2 = [
        "Yeah, can you find people in MECH301 to study with?",
    ]

    for msg in replies2:
        print(f"\n👤 User: {msg}")
        print("-" * 40)

        result = await process_message(
            user_id=user_id,
            message=msg,
            conversation_history=history2,
        )

        print(f"🤖 Bot: {result['response']}")
        print(f"   [intent: {result['intent']}]")

        if result["actions_taken"]:
            print(f"   [actions: {result['actions_taken']}]")

        history2.append({"role": "user", "content": msg})
        history2.append({"role": "assistant", "content": result["response"]})

    print("\n" + "=" * 60)
    print("All demos complete!")
    print("=" * 60)


async def main():
    await simulate_conversation()
    await demo_checkin_system()


if __name__ == "__main__":
    asyncio.run(main())
