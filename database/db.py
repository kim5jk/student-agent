"""
Database layer — Postgres + pgvector.
Handles both structured queries and vector similarity search.

In production, swap the in-memory store for actual Postgres connections.
For MVP/testing, this uses an in-memory dict so you can run without a DB.
"""

from __future__ import annotations
import json
from datetime import datetime, timedelta
from typing import Optional
from models.state import UserProfile, TimeSlot, MatchCandidate, CheckInPreferences, CheckInLog


class UserStore:
    """
    Abstraction over user storage.
    MVP: in-memory dict. Production: swap internals for SQLAlchemy + pgvector.
    """

    def __init__(self):
        # In-memory store for MVP — replace with Postgres in production
        self._profiles: dict[str, UserProfile] = {}
        self._embeddings: dict[str, list[float]] = {}  # user_id -> vector
        self._checkin_logs: dict[str, list[CheckInLog]] = {}  # user_id -> logs

    # ── CRUD ────────────────────────────────────────────────────────────────

    async def get_profile(self, user_id: str) -> UserProfile | None:
        return self._profiles.get(user_id)

    async def upsert_profile(self, profile: UserProfile) -> UserProfile:
        profile.updated_at = datetime.utcnow()
        self._profiles[profile.user_id] = profile
        return profile

    async def update_profile_fields(self, user_id: str, updates: dict) -> UserProfile | None:
        """Partial update — only change specified fields."""
        profile = self._profiles.get(user_id)
        if not profile:
            return None

        for key, value in updates.items():
            if hasattr(profile, key):
                setattr(profile, key, value)

        profile.updated_at = datetime.utcnow()
        self._profiles[user_id] = profile
        return profile

    async def delete_profile(self, user_id: str) -> bool:
        return self._profiles.pop(user_id, None) is not None

    # ── Structured Queries ──────────────────────────────────────────────────

    async def find_by_course(self, course_code: str) -> list[UserProfile]:
        """Find all users enrolled in a specific course."""
        results = []
        for profile in self._profiles.values():
            if not profile.privacy_settings.get("discoverable", True):
                continue
            for course in profile.courses:
                if course.code and course.code.upper() == course_code.upper():
                    results.append(profile)
                    break
        return results

    async def find_by_availability(
        self,
        day: str,
        start: str,
        end: str,
    ) -> list[UserProfile]:
        """Find users available during a specific time window."""
        results = []
        for profile in self._profiles.values():
            if not profile.privacy_settings.get("discoverable", True):
                continue
            if not profile.privacy_settings.get("share_schedule", True):
                continue
            for slot in profile.availability:
                if (
                    slot.day.lower() == day.lower()
                    and slot.start <= start
                    and slot.end >= end
                ):
                    results.append(profile)
                    break
        return results

    async def find_by_interest(self, interest: str) -> list[UserProfile]:
        """Find users who share a specific interest."""
        interest_lower = interest.lower()
        results = []
        for profile in self._profiles.values():
            if not profile.privacy_settings.get("discoverable", True):
                continue
            if not profile.privacy_settings.get("share_interests", True):
                continue
            if any(interest_lower in i.lower() for i in profile.interests):
                results.append(profile)
        return results

    async def find_matches(
        self,
        exclude_user_id: str,
        interests: list[str] | None = None,
        course_code: str | None = None,
        day: str | None = None,
        start_time: str | None = None,
        end_time: str | None = None,
        year: str | None = None,
        max_results: int = 10,
    ) -> list[MatchCandidate]:
        """
        Multi-criteria matching. Scores each candidate based on how many
        constraints they satisfy. This is the core matching logic.

        In production, this becomes a SQL query with pgvector similarity
        joined with structured WHERE clauses.
        """
        candidates: list[MatchCandidate] = []

        for profile in self._profiles.values():
            if profile.user_id == exclude_user_id:
                continue
            if not profile.privacy_settings.get("discoverable", True):
                continue

            score = 0.0
            reasons: list[str] = []
            max_possible = 0

            # Interest match
            if interests:
                max_possible += 1
                matched_interests = [
                    i for i in interests
                    if any(i.lower() in pi.lower() for pi in profile.interests)
                ]
                if matched_interests:
                    score += 1
                    reasons.append(f"shared interests: {', '.join(matched_interests)}")

            # Course match
            if course_code:
                max_possible += 1
                for c in profile.courses:
                    if c.code and c.code.upper() == course_code.upper():
                        score += 1
                        reasons.append(f"same class: {course_code}")
                        break

            # Availability match
            if day and start_time and end_time:
                max_possible += 1
                if profile.privacy_settings.get("share_schedule", True):
                    for slot in profile.availability:
                        if (
                            slot.day.lower() == day.lower()
                            and slot.start <= start_time
                            and slot.end >= end_time
                        ):
                            score += 1
                            reasons.append(f"available {day} {start_time}-{end_time}")
                            break

            # Year match
            if year:
                max_possible += 0.5  # lower weight
                if profile.year == year:
                    score += 0.5
                    reasons.append(f"same year: {year}")

            # Normalize score
            if max_possible > 0 and score > 0:
                normalized = score / max_possible
                candidates.append(MatchCandidate(
                    user_id=profile.user_id,
                    name=profile.name,
                    score=round(normalized, 2),
                    match_reasons=reasons,
                ))

        # Sort by score descending, take top N
        candidates.sort(key=lambda c: c.score, reverse=True)
        return candidates[:max_results]

    # ── Check-in Methods ────────────────────────────────────────────────────

    async def update_checkin_preferences(
        self, user_id: str, prefs: CheckInPreferences
    ) -> bool:
        profile = self._profiles.get(user_id)
        if not profile:
            return False
        profile.checkin_preferences = prefs
        profile.updated_at = datetime.utcnow()
        self._profiles[user_id] = profile
        return True

    async def log_checkin(self, log: CheckInLog) -> None:
        if log.user_id not in self._checkin_logs:
            self._checkin_logs[log.user_id] = []
        self._checkin_logs[log.user_id].append(log)

    async def get_recent_checkins(
        self, user_id: str, hours: int = 24
    ) -> list[CheckInLog]:
        """Get check-ins sent in the last N hours to prevent spam."""
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        logs = self._checkin_logs.get(user_id, [])
        return [log for log in logs if log.sent_at > cutoff]

    async def get_users_due_for_checkin(self) -> list[UserProfile]:
        """
        Return all users whose check-in preferences indicate they
        should receive a check-in now.
        """
        now = datetime.utcnow()
        current_time = now.strftime("%H:%M")
        due_users = []

        for uid, profile in self._profiles.items():
            prefs = profile.checkin_preferences
            if not prefs or not prefs.enabled:
                continue
            if not profile.name:
                continue

            # Check quiet hours
            if self._in_quiet_hours(current_time, prefs):
                continue

            # Check if already sent recently
            recent = await self.get_recent_checkins(uid, hours=4)
            if prefs.frequency == "once_daily" and len(recent) >= 1:
                continue
            if prefs.frequency == "twice_daily" and len(recent) >= 2:
                continue

            # Check if near a preferred time (within 30-min window)
            for pref_time in prefs.preferred_times:
                if self._within_window(current_time, pref_time, window_minutes=30):
                    due_users.append(profile)
                    break

        return due_users

    @staticmethod
    def _in_quiet_hours(current: str, prefs: CheckInPreferences) -> bool:
        quiet_start = prefs.quiet_hours_start
        quiet_end = prefs.quiet_hours_end
        if quiet_start > quiet_end:  # spans midnight
            return current >= quiet_start or current < quiet_end
        return quiet_start <= current < quiet_end

    @staticmethod
    def _within_window(current: str, target: str, window_minutes: int = 30) -> bool:
        from datetime import datetime as dt
        c = dt.strptime(current, "%H:%M")
        t = dt.strptime(target, "%H:%M")
        diff = abs((c - t).total_seconds()) / 60
        return diff <= window_minutes

    # ── Vector Search (placeholder for pgvector) ────────────────────────────

    async def store_embedding(self, user_id: str, embedding: list[float]):
        """Store user preference embedding for semantic search."""
        self._embeddings[user_id] = embedding

    async def semantic_search(
        self,
        query_embedding: list[float],
        exclude_user_id: str,
        top_k: int = 10,
    ) -> list[tuple[str, float]]:
        """
        Find similar users by embedding distance.
        MVP: cosine similarity in Python.
        Production: pgvector <=> operator.
        """
        import math

        def cosine_sim(a: list[float], b: list[float]) -> float:
            dot = sum(x * y for x, y in zip(a, b))
            norm_a = math.sqrt(sum(x * x for x in a))
            norm_b = math.sqrt(sum(x * x for x in b))
            if norm_a == 0 or norm_b == 0:
                return 0.0
            return dot / (norm_a * norm_b)

        results = []
        for uid, emb in self._embeddings.items():
            if uid == exclude_user_id:
                continue
            sim = cosine_sim(query_embedding, emb)
            results.append((uid, sim))

        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]


# ── Singleton for the app ───────────────────────────────────────────────────

_store: UserStore | None = None


def get_user_store() -> UserStore:
    global _store
    if _store is None:
        _store = UserStore()
    return _store
