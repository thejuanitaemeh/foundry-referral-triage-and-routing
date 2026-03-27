"""Triage Agent — extracts clinical information and classifies referral urgency."""

import os
from pathlib import Path

TRIAGE_SYSTEM_PROMPT = (Path(__file__).parent.parent / "prompts" / "triage_system.md").read_text(encoding="utf-8")


def get_triage_instructions() -> str:
    """Return the full triage agent system prompt."""
    return TRIAGE_SYSTEM_PROMPT


def get_triage_agent_name() -> str:
    return "nhs-triage-agent"


def get_triage_model() -> str:
    return os.getenv("FOUNDRY_MODEL_DEPLOYMENT_NAME", "gpt-4o")
