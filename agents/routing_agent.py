"""Routing Agent — routes triaged referrals to the correct specialty and generates summaries."""

import os
from pathlib import Path

ROUTING_SYSTEM_PROMPT = (Path(__file__).parent.parent / "prompts" / "routing_system.md").read_text(encoding="utf-8")


def get_routing_instructions() -> str:
    """Return the full routing agent system prompt."""
    return ROUTING_SYSTEM_PROMPT


def get_routing_agent_name() -> str:
    return "nhs-routing-agent"


def get_routing_model() -> str:
    return os.getenv("FOUNDRY_MODEL_DEPLOYMENT_NAME", "gpt-4o")
