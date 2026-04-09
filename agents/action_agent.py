"""
Action Agent — Executes actions based on matching results.

Responsibilities:
  - Create group chats via the host app's API
  - Send invitation messages to matched users
  - Handle RSVPs and confirmations
  - Log all actions for analytics
"""

from __future__ import annotations
import uuid
from datetime import datetime
from models.state import AgentState


# ── App Integration Interface ───────────────────────────────────────────────
# In production, these call the host app's actual API endpoints.
# For now, they're stubs that simulate the behavior.

class AppAPIClient:
    """
    Interface to the host application's API.
    Replace these stubs with actual HTTP calls to the app's endpoints.
    """

    async def create_group_chat(
        self,
        name: str,
        member_ids: list[str],
        created_by: str,
    ) -> str:
        """Create a group chat in the host app. Returns chat_id."""
        # TODO: Replace with actual API call
        # response = await httpx.post(
        #     f"{APP_BASE_URL}/api/v1/chats/group",
        #     json={"name": name, "members": member_ids, "created_by": created_by},
        #     headers={"Authorization": f"Bearer {API_KEY}"},
        # )
        # return response.json()["chat_id"]

        chat_id = f"gc_{uuid.uuid4().hex[:8]}"
        print(f"[STUB] Created group chat: {chat_id} with members: {member_ids}")
        return chat_id

    async def send_message_to_chat(
        self,
        chat_id: str,
        message: str,
        sender_id: str = "system",
    ) -> bool:
        """Send a message to a chat in the host app."""
        # TODO: Replace with actual API call
        print(f"[STUB] Sent to {chat_id}: {message}")
        return True

    async def send_invite_notification(
        self,
        user_id: str,
        title: str,
        body: str,
        action_url: str | None = None,
    ) -> bool:
        """Send a push notification to a user."""
        # TODO: Replace with actual push notification call
        print(f"[STUB] Push to {user_id}: {title} — {body}")
        return True


# ── Singleton ───────────────────────────────────────────────────────────────

_client: AppAPIClient | None = None


def get_app_client() -> AppAPIClient:
    global _client
    if _client is None:
        _client = AppAPIClient()
    return _client


# ── Action Agent ────────────────────────────────────────────────────────────

async def run_action_agent(state: AgentState) -> AgentState:
    """
    Execute actions when the user confirms a match.
    Only triggers when there's a confirmation context and the user said yes.
    """

    if not state.needs_confirmation:
        # Check if this is a confirmation response to a previous prompt
        return state

    if not state.confirmation_context:
        return state

    action = state.confirmation_context.get("action")

    if action == "create_group":
        return await _create_group_and_invite(state)
    elif action == "notify_later":
        return await _set_watch(state)
    else:
        return state


async def _create_group_and_invite(state: AgentState) -> AgentState:
    """Create group chat and send invitations."""
    client = get_app_client()
    match = state.match_result

    if not match or not match.candidates:
        state.response = "Something went wrong — no candidates to invite. Try searching again?"
        return state

    # Build member list (requester + all candidates)
    member_ids = [state.user_id] + [c.user_id for c in match.candidates]
    member_names = [c.name for c in match.candidates]

    # Generate chat name
    activity = match.activity or "Hangout"
    chat_name = f"{activity.title()} Group"

    # Create the group chat
    chat_id = await client.create_group_chat(
        name=chat_name,
        member_ids=member_ids,
        created_by=state.user_id,
    )
    state.group_chat_id = chat_id

    # Send welcome message to the group
    requester_name = state.user_profile.name if state.user_profile else "Someone"
    welcome = (
        f"Hey everyone! {requester_name} is looking to "
        f"{match.activity or 'hang out'}. "
    )
    if match.constraints_used.get("day"):
        day = match.constraints_used["day"].title()
        start = match.constraints_used.get("start_time", "")
        end = match.constraints_used.get("end_time", "")
        welcome += f"Proposed time: {day} {start}-{end}. "
    welcome += "Confirm if you're in!"

    await client.send_message_to_chat(chat_id, welcome)

    # Send push notifications to each candidate
    for candidate in match.candidates:
        await client.send_invite_notification(
            user_id=candidate.user_id,
            title=f"New {activity.title()} invite!",
            body=f"{requester_name} wants to {match.activity} — tap to join!",
            action_url=f"/chat/{chat_id}",
        )

    state.actions_taken = ["group_chat_created", "invites_sent"]
    state.needs_confirmation = False

    state.response = (
        f"Done! I created a group chat called **{chat_name}** "
        f"with {', '.join(member_names)}. "
        f"Everyone's been notified. Check your chats!"
    )

    return state


async def _set_watch(state: AgentState) -> AgentState:
    """
    Set up a background watch for future matches.
    When new users match the criteria, send a notification.
    """
    # TODO: Store this in a "watches" table and run periodic matching
    constraints = state.confirmation_context.get("constraints", {})

    state.actions_taken = ["watch_created"]
    state.needs_confirmation = False
    state.response = (
        f"Got it! I'll keep an eye out for people who match your criteria "
        f"and notify you when I find someone. "
    )
    return state
