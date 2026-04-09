"""
Cross-Reference Agent — The matching engine.

This is the core differentiator. It takes a user's request
("I want to play basketball Tuesday afternoon") and:
  1. Parses the request into structured constraints
  2. Queries the DB for candidates matching those constraints
  3. Scores and ranks candidates
  4. Returns top matches with explanations
"""

from __future__ import annotations
import json
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_anthropic import ChatAnthropic
from models.state import AgentState, MatchResult, MatchCandidate
from database.db import get_user_store


llm = ChatAnthropic(model="claude-sonnet-4-20250514", temperature=0)

CONSTRAINT_EXTRACTION_PROMPT = """You are a constraint parser for a student matching system.
Given a user's request, extract the matching constraints.

Return ONLY valid JSON:
{
  "query_type": "social|study|general",
  "activity": "string (what they want to do)",
  "interests": ["relevant interest keywords"],
  "course_code": "string or null (if looking for study partners)",
  "day": "monday|tuesday|...|null",
  "start_time": "HH:MM or null",
  "end_time": "HH:MM or null",
  "year_preference": "freshman|sophomore|junior|senior|grad|same|null",
  "group_size": int or null,
  "additional_notes": "any other relevant context"
}

Examples:
- "I want to play basketball Tuesday from 3 to 5" →
  {"query_type":"social","activity":"basketball","interests":["basketball"],"day":"tuesday","start_time":"15:00","end_time":"17:00",...}
- "Looking for a study group for MECH601" →
  {"query_type":"study","activity":"study group","course_code":"MECH601",...}
- "Anyone want to grab dinner tonight around 7?" →
  {"query_type":"social","activity":"dinner","day":"today","start_time":"19:00","end_time":"21:00",...}
"""


async def run_crossref_agent(state: AgentState) -> AgentState:
    """
    Main entry for cross-reference agent.
    Only runs when intent is 'match_request'.
    """

    if state.intent != "match_request":
        return state

    store = get_user_store()

    # Step 1: Parse user request into constraints
    constraints = await _extract_constraints(state.user_message)

    if not constraints:
        state.response = (
            "I'd love to help you find people! Could you be a bit more specific? "
            "For example: 'I want to play basketball Tuesday afternoon' or "
            "'Looking for study partners for MECH601'"
        )
        return state

    # Step 2: Query for matches
    candidates = await store.find_matches(
        exclude_user_id=state.user_id,
        interests=constraints.get("interests"),
        course_code=constraints.get("course_code"),
        day=constraints.get("day"),
        start_time=constraints.get("start_time"),
        end_time=constraints.get("end_time"),
        year=_resolve_year_pref(constraints.get("year_preference"), state.user_profile),
        max_results=constraints.get("group_size") or 5,
    )

    # Step 3: Build match result
    state.match_result = MatchResult(
        candidates=candidates,
        query_type=constraints.get("query_type", "social"),
        activity=constraints.get("activity", ""),
        constraints_used=constraints,
    )

    # Step 4: Generate response based on results
    if not candidates:
        state.response = (
            f"I searched for people interested in {constraints.get('activity', 'that')} "
            f"but couldn't find great matches right now. "
            "I'll keep an eye out and notify you when someone matching pops up! "
            "Want me to set that up?"
        )
    elif len(candidates) == 1:
        c = candidates[0]
        state.response = (
            f"I found 1 person who might be a great match for "
            f"{constraints.get('activity', 'this')}:\n\n"
            f"• **{c.name}** (match score: {int(c.score * 100)}%) — "
            f"{', '.join(c.match_reasons)}\n\n"
            "Want me to create a group chat with them?"
        )
        state.needs_confirmation = True
        state.confirmation_context = {"action": "create_group", "candidates": [c.user_id]}
    else:
        lines = []
        for i, c in enumerate(candidates, 1):
            lines.append(
                f"{i}. **{c.name}** ({int(c.score * 100)}% match) — "
                f"{', '.join(c.match_reasons)}"
            )

        state.response = (
            f"Found {len(candidates)} people for "
            f"{constraints.get('activity', 'this')}!\n\n"
            + "\n".join(lines)
            + "\n\nWant me to create a group chat with all of them, "
            "or would you like to pick specific people?"
        )
        state.needs_confirmation = True
        state.confirmation_context = {
            "action": "create_group",
            "candidates": [c.user_id for c in candidates],
        }

    return state


# ── Helpers ─────────────────────────────────────────────────────────────────

async def _extract_constraints(message: str) -> dict | None:
    """Use LLM to parse natural language into structured matching constraints."""

    response = await llm.ainvoke([
        SystemMessage(content=CONSTRAINT_EXTRACTION_PROMPT),
        HumanMessage(content=message),
    ])

    try:
        text = response.content.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1].rsplit("```", 1)[0]
        return json.loads(text)
    except (json.JSONDecodeError, IndexError):
        return None


def _resolve_year_pref(pref: str | None, profile) -> str | None:
    """Resolve 'same' year preference to actual year."""
    if pref == "same" and profile and profile.year:
        return profile.year
    if pref and pref != "same":
        return pref
    return None
