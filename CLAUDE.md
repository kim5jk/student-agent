# Project Memory

This file captures context, conventions, and decisions for the Student Matching Agent project so future sessions can pick up where we left off.

## Project Overview

An AI assistant for university students, designed to be deployed inside an existing campus app (2-3K students). The assistant learns student profiles through conversation, matches them for activities and study groups, creates group chats, and proactively checks in before exams and free time.

The target deployment: a host app owner (software engineer) integrates via REST API. The pitch emphasizes ~1 day of integration effort.

## Owner

Jueseok Kim — grad student, Mechanical Engineering background. Building this to propose to someone who runs an existing campus app.

## Tech Stack

- **Orchestrator**: LangGraph `StateGraph` — deterministic routing, each node is an agent
- **LLMs**: Claude via `langchain-anthropic`
  - `claude-haiku-4-5-20251001` — intent classification (fast, cheap)
  - `claude-sonnet-4-20250514` — profile extraction, constraint parsing, check-in messages, general chat
- **API**: FastAPI with async endpoints
- **Database**: In-memory `UserStore` (MVP). Production target: Postgres + pgvector
- **Scheduler**: APScheduler `AsyncIOScheduler` (in-process, runs alongside FastAPI)
- **Env**: Python 3.12 venv at `./venv/`, API key in `.env` loaded with `python-dotenv`

## Available Models (on this API key)

```
claude-sonnet-4-6
claude-opus-4-6
claude-opus-4-5-20251101
claude-haiku-4-5-20251001
claude-sonnet-4-5-20250929
claude-opus-4-1-20250805
claude-opus-4-20250514
claude-sonnet-4-20250514
claude-3-haiku-20240307
```

Note: `claude-3-5-haiku-20241022` is NOT available on this key. Use `claude-haiku-4-5-20251001` for Haiku.

## Code Conventions

- **Singleton pattern** for shared resources: `get_user_store()`, `get_app_client()`, `get_orchestrator()`
- **Async everywhere**: all agent functions, store methods, and API endpoints are `async def`
- **Pydantic v2**: all data models use `BaseModel` from pydantic v2
- **LLM calls**: use `langchain_anthropic.ChatAnthropic` with `SystemMessage`/`HumanMessage`
- **JSON extraction from LLM**: strip markdown code fences, then `json.loads()`
- **LangGraph returns dicts**: use `result.get("key", default)` not `result.key`
- **Import style**: package imports (`from models.state import ...`, `from agents.profile_agent import ...`)
- **Entry points** (`demo.py`, `main.py`): must have `from dotenv import load_dotenv; load_dotenv(override=True)` at top

## Key Models (models/state.py)

- `TimeSlot` — day + start/end times
- `ExamDate` — exam_type (midterm/final/quiz), date, description
- `CourseInfo` — name, code, professor, schedule, exam_dates
- `CheckInPreferences` — enabled, frequency, preferred_times, quiet_hours, focus_areas
- `CheckInLog` — log_id, user_id, sent_at, message, check_in_type
- `UserProfile` — user_id, name, year, major, courses, interests, availability, checkin_preferences, privacy_settings
- `MatchCandidate` — user_id, name, score, match_reasons
- `MatchResult` — candidates, query_type, activity, constraints_used
- `AgentState` — the central state flowing through LangGraph (input, routing, agent outputs, response)

## What's Implemented vs Stubbed

### Fully Working
- Intent classification (Haiku)
- Onboarding flow (4-step conversational)
- Profile extraction from natural language
- Multi-criteria matching engine (interests + courses + schedule + year)
- Cross-reference agent (constraint parsing + scoring)
- Proactive check-in system (scheduled, context-aware, exam-aware)
- Check-in preference CRUD endpoints
- Syllabus image parsing (Claude Vision)
- FastAPI server with all endpoints
- Demo script (onboarding + matching + social check-in + midterm reminder)
- Pitch page generator (pitch.html)

### Stubbed (needs real implementation for production)
- `AppAPIClient.create_group_chat()` — returns mock chat_id
- `AppAPIClient.send_message_to_chat()` — prints to console
- `AppAPIClient.send_invite_notification()` — prints to console
- Database is in-memory (needs Postgres + pgvector swap)
- No authentication on API endpoints
- No Redis caching
- `_set_watch()` in action_agent — background matching not implemented
- Cross-ref feedback loop — mentioned in pitch, not yet implemented in code

## Architecture Decisions

1. **APScheduler over Celery** — MVP doesn't need a separate worker process + Redis broker. APScheduler runs in-process with FastAPI. Can upgrade to Celery later if needed.

2. **Haiku for classification, Sonnet for extraction** — classification is high-volume, simple task. Extraction needs nuance. This keeps costs low and quality high.

3. **Check-in agent outside LangGraph** — it's one-directional (bot → user), doesn't need the orchestrator's routing. Runs independently on a schedule. When users reply, replies flow through normal POST /chat → orchestrator pipeline.

4. **Exam dates on CourseInfo** — kept simple as a list of `ExamDate` objects. The check-in agent scans for exams within 10 days and includes them in the LLM context.

5. **simulated_time parameter** — `generate_checkin_message()` accepts an optional `simulated_time` so demos always show Tuesday lunchtime scenarios regardless of when you run them.

## Demo Scenarios

The demo (`python demo.py`) shows three flows:
1. **Onboarding + match** — user chats, builds profile, requests basketball match
2. **Social check-in** — bot initiates at Tuesday noon, suggests basketball, user replies, gets 3 matches
3. **Midterm reminder** — bot detects MECH301 midterm in 7 days, suggests study group, finds Bob (same class)

## Files Changed From Original Scaffold

The original scaffold had all files flat at root with incorrect imports. Changes made:
- Created `agents/`, `models/`, `database/` package directories
- Moved files into packages (imports were already correct)
- Fixed `claude-haiku-3-5-20241022` → `claude-haiku-4-5-20251001` (model not on this key)
- Fixed LangGraph dict access (`result.response` → `result.get("response", "")`)
- Fixed `CourseInfo` requiring `name` when LLM only returns `code`
- Added `load_dotenv(override=True)` to entry points
- Added all check-in system files (checkin_agent.py, scheduler.py)
- Added ExamDate model and exam awareness
- Added generate_pitch.py
