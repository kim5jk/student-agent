# Student Matching Agent

A multi-agent AI assistant that connects university students for social activities and study groups. Built with LangGraph + Claude, deployed as a REST API that plugs into any existing campus app.

## What It Does

- **Conversational onboarding** — learns each student's name, major, courses, interests, schedule through natural chat (no forms)
- **Intelligent matching** — "I want to play basketball Tuesday afternoon" scores candidates on interests, courses, schedule overlap, and year
- **Automated actions** — creates group chats, sends invites, pushes notifications through the host app's API
- **Proactive check-ins** — bot initiates conversations at lunchtime, before exams, during free time. Configurable per user.
- **Exam awareness** — detects upcoming midterms/finals and offers to create study groups with classmates

## Architecture

```
User Message (from host app)           Scheduled (every 15 min)
        |                                       |
        v                                       v
  +------------+                        +--------------+
  |  FastAPI   |  POST /chat            |  APScheduler |
  |  Gateway   |                        |              |
  +-----+------+                        +------+-------+
        |                                       |
        v                                       v
  +------------+                        +--------------+
  | Orchestrator|  LangGraph            | Check-in     |
  | (classify)  |  routes by intent     | Agent        |
  +-----+------+                        +--------------+
        |                                       |
   +----+----------+                            |
   v    v          v                            v
+------+------+--------+               +---------------+
|Profile|Cross-| Action |               | AppAPIClient  |
|Agent  | Ref  | Agent  |               | send_message  |
|       |Agent |        |               +---------------+
+---+---+--+---+---+----+
    |      |       |
    +------+-------+
           v
    +------------+
    |  Response   |
    |  to User    |
    +------------+
```

## Agents

| Agent | Model | Responsibility |
|-------|-------|---------------|
| **Intent Classifier** | Haiku 4.5 | Route messages to the right agent (fast, cheap) |
| **Profile Agent** | Sonnet 4 | Onboarding, profile updates, syllabus image parsing |
| **Cross-Reference Agent** | Sonnet 4 | Parse constraints, query DB, score & rank matches |
| **Action Agent** | No LLM | Create group chats, send invites via host app API |
| **Check-in Agent** | Sonnet 4 | Proactive scheduled messages (social + exam reminders) |

## Setup

```bash
# 1. Clone and install
cd student_agent
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 2. Set your API key (create .env file)
echo 'ANTHROPIC_API_KEY=sk-ant-...' > .env

# 3. Run the demo (no DB needed — uses in-memory store)
python demo.py

# 4. Run the API server
uvicorn main:app --reload --port 8000

# 5. Generate the pitch page
python generate_pitch.py
open pitch.html
```

## API Endpoints

### Core

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/chat` | Main endpoint — host app sends every user message here |
| `GET` | `/profile/{user_id}` | Retrieve a user's profile |
| `POST` | `/syllabus` | Upload & parse a syllabus image (base64) |
| `GET` | `/health` | Health check |

### Check-in Preferences

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/checkin/preferences/{user_id}` | Get user's check-in settings |
| `PUT` | `/checkin/preferences/{user_id}` | Create/update check-in settings |
| `DELETE` | `/checkin/preferences/{user_id}` | Disable check-ins for a user |
| `GET` | `/checkin/logs/{user_id}` | Recent check-in history |
| `POST` | `/checkin/trigger` | Manually trigger a check-in cycle (testing) |

### `POST /chat` Example

```json
{
  "user_id": "user_123",
  "message": "I want to play basketball Tuesday afternoon",
  "conversation_history": []
}
```

Response:
```json
{
  "response": "Found 3 people for basketball!...",
  "intent": "match_request",
  "needs_confirmation": true,
  "confirmation_context": {"action": "create_group", "candidates": ["..."]},
  "actions_taken": [],
  "group_chat_id": null
}
```

## File Structure

```
student_agent/
├── main.py                     # FastAPI entry point + all endpoints
├── orchestrator.py             # LangGraph workflow + intent classification
├── scheduler.py                # APScheduler for proactive check-ins
├── demo.py                     # End-to-end demo (onboarding + matching + check-ins)
├── generate_pitch.py           # Generates pitch.html
├── requirements.txt
├── .env                        # ANTHROPIC_API_KEY (not committed)
├── agents/
│   ├── profile_agent.py        # Onboarding + profile management
│   ├── crossref_agent.py       # Matching engine
│   ├── action_agent.py         # Group chat creation + invites + AppAPIClient
│   └── checkin_agent.py        # Proactive check-in message generation
├── models/
│   └── state.py                # Pydantic models: UserProfile, CourseInfo, ExamDate,
│                               #   CheckInPreferences, CheckInLog, AgentState, etc.
└── database/
    └── db.py                   # User store (in-memory MVP / Postgres prod)
```

## Production Checklist

- [ ] Replace in-memory `UserStore` with Postgres + pgvector
- [ ] Implement `AppAPIClient` methods with real host app API calls
- [ ] Add authentication and rate limiting to API endpoints
- [ ] Add FERPA-compliant consent flow
- [ ] Add Redis for conversation state caching
- [ ] Set up structured logging and analytics
- [ ] Load test the matching engine at scale
- [ ] Add background "watch" jobs for deferred matching
