"""NHS Referral Triage & Routing — Web Application.

Flask server that provides an NHS-styled web interface for submitting
GP referral letters to the deployed Foundry agent and viewing triage results.

The webapp runs the Triage → Routing workflow directly using the
agent-framework SDK and Azure AI (GPT-4o).
"""

import asyncio
import json
import os
import sys
import logging

from dotenv import load_dotenv
from flask import Flask, Response, render_template, request, stream_with_context

# Ensure the project root is importable (for agents/, tools/, etc.)
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

load_dotenv(os.path.join(PROJECT_ROOT, ".env"), override=False)

# Import the workflow factory from the main agent module
from app import create_workflow  # noqa: E402

app = Flask(__name__)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger("webapp")


# ── Pages ────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    """Landing page with referral submission form."""
    return render_template("index.html")


@app.route("/about")
def about():
    """About page describing the service."""
    return render_template("about.html")


# ── API ──────────────────────────────────────────────────────────────────

@app.route("/api/triage-sync", methods=["POST"])
def triage_sync():
    """Submit a referral letter for triage (non-streaming).

    Runs the Triage → Routing workflow directly and returns the final output.
    """
    data = request.get_json(silent=True) or {}
    referral_text = (data.get("referral_text") or "").strip()

    if not referral_text:
        return {"error": "No referral text provided."}, 400

    try:
        workflow = create_workflow()
        output_parts: list[str] = []

        async def _run():
            result = workflow.run(referral_text, stream=True)
            async for event in result:
                if event.type == "output":
                    output_parts.append(event.data)

        asyncio.run(_run())

        result_text = "\n".join(output_parts) if output_parts else "No output returned."
        return {"result": result_text}
    except Exception as exc:
        logger.exception("Triage workflow failed")
        return {"error": str(exc)}, 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5050, debug=True)
