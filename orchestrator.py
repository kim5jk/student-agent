"""
Orchestrator — LangGraph-based multi-agent workflow.

This is the brain of the system. It:
  1. Classifies user intent
  2. Routes to the appropriate agent
  3. Manages state transitions between agents
  4. Ensures proper handoffs (e.g., match → confirm → action)

Graph Flow:
  ┌──────────┐
  │ classify  │
  │  intent   │
  └─────┬─────┘
        │
   ┌────┴──────────────────────┐
   │          ROUTER            │
   ├────────┬──────────┬───────┤
   ▼        ▼          ▼       ▼
 profile  crossref   action  respond
  agent    agent      agent  (general)
   │        │          │       │
   └────────┴──────────┴───────┘
                │
          ┌─────┴─────┐
          │  respond   │
          └────────────┘
"""

from __future__ import annotations
import json
from typing import Literal
from langgraph.graph import StateGraph, END

from langchain_core.messages import SystemMessage, HumanMessage
from langchain_anthropic import ChatAnthropic

from models.state import AgentState
from agents.profile_agent import run_profile_agent
from agents.crossref_agent import run_crossref_agent
from agents.action_agent import run_action_agent
from database.db import get_user_store


# ── Intent Classifier ───────────────────────────────────────────────────────

classifier_llm = ChatAnthropic(model="claude-haiku-4-5-20251001", temperature=0)

CLASSIFIER_PROMPT = """You are an intent classifier for a university student social app.

Given the user's message and conversation context, classify the intent.

Return ONLY one of these exact strings:
- "onboarding" — user is new or providing initial profile info
- "profile_update" — user wants to change their profile, schedule, or interests
- "match_request" — user wants to find people (play sports, study together, hang out)
- "confirmation_yes" — user is confirming a previous suggestion (yes, sure, do it, go ahead)
- "confirmation_no" — user is declining a previous suggestion (no, nah, never mind)
- "general_chat" — general question, small talk, or unrelated

Return ONLY the classification string, nothing else.
"""


async def classify_intent(state: AgentState) -> AgentState:
    """Classify the user's intent to route to the correct agent."""

    context = ""
    if state.conversation_history:
        last_2 = state.conversation_history[-2:]
        context = "\n".join(
            f"{msg['role']}: {msg['content']}" for msg in last_2
        )

    # Check if user has a profile
    store = get_user_store()
    profile = await store.get_profile(state.user_id)
    has_profile = profile is not None and profile.name != ""

    user_msg = f"""Context (last messages):
{context}

Has existing profile: {has_profile}
Needs confirmation: {state.needs_confirmation}

Current message: {state.user_message}"""

    response = await classifier_llm.ainvoke([
        SystemMessage(content=CLASSIFIER_PROMPT),
        HumanMessage(content=user_msg),
    ])

    intent_raw = response.content.strip().lower().strip('"')

    # Map confirmation intents
    if intent_raw == "confirmation_yes" and state.needs_confirmation:
        state.intent = "match_request"  # continue the flow
        return state
    elif intent_raw == "confirmation_no":
        state.intent = "general_chat"
        state.needs_confirmation = False
        state.response = "No worries! Let me know whenever you want to find people."
        return state

    # Auto-route to onboarding if no profile
    if not has_profile and intent_raw not in ("general_chat",):
        state.intent = "onboarding"
    else:
        state.intent = intent_raw  # type: ignore

    # Load profile into state
    if profile:
        state.user_profile = profile

    return state


# ── Router ──────────────────────────────────────────────────────────────────

def route_by_intent(state: AgentState) -> str:
    """Determine which agent node to visit next based on classified intent."""

    # If we already have a response (e.g., from confirmation_no), go to end
    if state.response and state.intent == "general_chat":
        return "respond"

    intent_to_node = {
        "onboarding": "profile_agent",
        "profile_update": "profile_agent",
        "match_request": "crossref_agent",
        "general_chat": "respond",
        "unknown": "respond",
    }

    return intent_to_node.get(state.intent, "respond")


# ── Post-Match Router ──────────────────────────────────────────────────────

def route_after_crossref(state: AgentState) -> str:
    """After matching, decide if we need confirmation or can act immediately."""
    if state.needs_confirmation:
        return "respond"  # ask user first
    if state.match_result and state.match_result.candidates:
        return "action_agent"  # auto-act (for confirmed flows)
    return "respond"


# ── General Response Handler ────────────────────────────────────────────────

general_llm = ChatAnthropic(model="claude-sonnet-4-20250514", temperature=0.7)


async def generate_response(state: AgentState) -> AgentState:
    """Handle general chat or generate a response when no agent handled it."""

    if state.response:
        return state  # an agent already set the response

    response = await general_llm.ainvoke([
        SystemMessage(content=(
            "You are a friendly university campus assistant bot. "
            "Keep responses brief and helpful. If the user seems to want "
            "to connect with other students, suggest they tell you what "
            "they're looking for (activity, study group, etc.)."
        )),
        HumanMessage(content=state.user_message),
    ])

    state.response = response.content
    return state


# ── Build the Graph ─────────────────────────────────────────────────────────

def build_orchestrator() -> StateGraph:
    """
    Construct the LangGraph state machine.

    Flow:
      classify → route → [profile | crossref | respond]
      crossref → [action | respond]
      profile → respond
      action → respond
    """

    # We need to use a dict-based state for LangGraph
    # but our agents work with AgentState pydantic model
    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("classify", classify_intent)
    graph.add_node("profile_agent", run_profile_agent)
    graph.add_node("crossref_agent", run_crossref_agent)
    graph.add_node("action_agent", run_action_agent)
    graph.add_node("respond", generate_response)

    # Set entry point
    graph.set_entry_point("classify")

    # Add conditional edges from classifier
    graph.add_conditional_edges(
        "classify",
        route_by_intent,
        {
            "profile_agent": "profile_agent",
            "crossref_agent": "crossref_agent",
            "respond": "respond",
        },
    )

    # Profile agent always goes to respond
    graph.add_edge("profile_agent", "respond")

    # Cross-ref agent conditionally goes to action or respond
    graph.add_conditional_edges(
        "crossref_agent",
        route_after_crossref,
        {
            "action_agent": "action_agent",
            "respond": "respond",
        },
    )

    # Action agent goes to respond
    graph.add_edge("action_agent", "respond")

    # Respond is the terminal node
    graph.add_edge("respond", END)

    return graph.compile()


# ── Convenience Runner ──────────────────────────────────────────────────────

_orchestrator = None


def get_orchestrator():
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = build_orchestrator()
    return _orchestrator


async def process_message(
    user_id: str,
    message: str,
    conversation_history: list[dict] | None = None,
    needs_confirmation: bool = False,
    confirmation_context: dict | None = None,
) -> dict:
    """
    Process a single user message through the full agent pipeline.
    Returns the response and updated state.
    """
    orchestrator = get_orchestrator()

    initial_state = AgentState(
        user_id=user_id,
        user_message=message,
        conversation_history=conversation_history or [],
        needs_confirmation=needs_confirmation,
        confirmation_context=confirmation_context or {},
    )

    result = await orchestrator.ainvoke(initial_state)

    return {
        "response": result.get("response", ""),
        "intent": result.get("intent", "unknown"),
        "needs_confirmation": result.get("needs_confirmation", False),
        "confirmation_context": result.get("confirmation_context", {}),
        "actions_taken": result.get("actions_taken", []),
        "group_chat_id": result.get("group_chat_id"),
    }
