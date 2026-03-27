"""NHS Referral Triage & Routing Agent — Multi-agent workflow with Microsoft Agent Framework.

This is the main entrypoint. It creates a sequential workflow:
  1. Triage Agent — extracts clinical info and classifies urgency
  2. Routing Agent — routes to specialty and generates triage summary

The workflow is exposed as an HTTP server via the Foundry hosting adapter.
"""

import asyncio
import base64
import logging
import os
import sys

from dotenv import load_dotenv

load_dotenv(override=False)

from agent_framework import Executor, Message, WorkflowBuilder, WorkflowContext, handler
from agent_framework.azure import AzureAIClient
from azure.identity.aio import DefaultAzureCredential

from agents.triage_agent import get_triage_agent_name, get_triage_instructions
from agents.routing_agent import get_routing_agent_name, get_routing_instructions
from tools.pdf_extractor import extract_text_from_base64_pdf

# Configure logging for observability
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger("nhs-referral-agent")


# ---------------------------------------------------------------------------
# Tool: PDF text extraction — callable by the Triage Agent via function calling
# ---------------------------------------------------------------------------

def extract_pdf_text(base64_pdf: str) -> str:
    """Extract text content from a base64-encoded PDF referral letter.

    Use this tool when the referral input contains a base64-encoded PDF document.
    The tool will extract all text from the PDF and return it as plain text
    for analysis.

    Args:
        base64_pdf: The PDF document encoded as a base64 string.

    Returns:
        The extracted text content from the PDF.
    """
    try:
        text = extract_text_from_base64_pdf(base64_pdf)
        logger.info("PDF extraction successful: %d characters extracted", len(text))
        return text
    except Exception as e:
        logger.error("PDF extraction failed: %s", e)
        return f"Error extracting PDF text: {e}"


# ---------------------------------------------------------------------------
# Workflow node handlers
# ---------------------------------------------------------------------------


class TriageExecutor(Executor):
    """Triage Agent node — extracts clinical info and classifies urgency."""

    @handler
    async def handle(self, message: list[Message], ctx: WorkflowContext[str]) -> None:
        logger.info("=== TRIAGE AGENT START ===")

        # Extract text from the list of Message objects sent by the server adapter
        user_input = "\n".join(m.text for m in message if m.text) if message else "No referral text provided."

        # Check if input looks like it contains a base64 PDF
        if user_input.strip().startswith("JVBER") or "base64_pdf:" in user_input.lower():
            pdf_data = user_input.replace("base64_pdf:", "").strip()
            try:
                extracted = extract_text_from_base64_pdf(pdf_data)
                user_input = f"The following text was extracted from a PDF referral letter:\n\n{extracted}"
                logger.info("Processed PDF input, extracted %d characters", len(extracted))
            except Exception as e:
                logger.warning("PDF extraction attempt failed, treating as plain text: %s", e)

        logger.info("Triage input length: %d characters", len(user_input))

        # Create triage agent client and run
        credential = DefaultAzureCredential()
        try:
            async with AzureAIClient(
                project_endpoint=os.getenv("FOUNDRY_PROJECT_ENDPOINT", ""),
                model_deployment_name=os.getenv("FOUNDRY_MODEL_DEPLOYMENT_NAME", "gpt-4o"),
                credential=credential,
            ).as_agent(
                name=get_triage_agent_name(),
                instructions=get_triage_instructions(),
            ) as triage_agent:
                logger.info("Triage agent created, processing referral...")

                result = triage_agent.run(
                    f"Please triage the following GP referral letter:\n\n{user_input}",
                    stream=True,
                )

                triage_output_parts: list[str] = []
                async for chunk in result:
                    if chunk.text:
                        triage_output_parts.append(chunk.text)
                await result.get_final_response()

                triage_output = "".join(triage_output_parts)
                logger.info("=== TRIAGE AGENT COMPLETE ===")
                logger.info("Triage result length: %d characters", len(triage_output))

                # Store triage result in shared state and send to routing agent
                ctx.state.set("triage_result", triage_output)
                await ctx.send_message(triage_output)
        finally:
            await credential.close()


class RoutingExecutor(Executor):
    """Routing Agent node — routes to specialty and generates triage summary."""

    @handler
    async def handle(self, message: str, ctx: WorkflowContext[None, str]) -> None:
        logger.info("=== ROUTING AGENT START ===")

        # Get the triage result — sent as message from triage_handler
        triage_result = message
        if not triage_result:
            triage_result = ctx.state.get("triage_result", "")

        logger.info("Routing agent received triage result: %d characters", len(triage_result))

        credential = DefaultAzureCredential()
        try:
            async with AzureAIClient(
                project_endpoint=os.getenv("FOUNDRY_PROJECT_ENDPOINT", ""),
                model_deployment_name=os.getenv("FOUNDRY_MODEL_DEPLOYMENT_NAME", "gpt-4o"),
                credential=credential,
            ).as_agent(
                name=get_routing_agent_name(),
                instructions=get_routing_instructions(),
            ) as routing_agent:
                logger.info("Routing agent created, processing triage result...")

                result = routing_agent.run(
                    f"Based on the following triage assessment, route this referral to the "
                    f"appropriate specialty and generate a triage summary:\n\n{triage_result}",
                    stream=True,
                )

                routing_output_parts: list[str] = []
                async for chunk in result:
                    if chunk.text:
                        routing_output_parts.append(chunk.text)
                await result.get_final_response()

                routing_output = "".join(routing_output_parts)
                logger.info("=== ROUTING AGENT COMPLETE ===")
                logger.info("Routing result length: %d characters", len(routing_output))
                await ctx.yield_output(routing_output)
        finally:
            await credential.close()


# ---------------------------------------------------------------------------
# Build and run the workflow
# ---------------------------------------------------------------------------

def create_workflow():
    """Create the sequential Triage → Routing workflow."""
    triage = TriageExecutor(id="triage")
    routing = RoutingExecutor(id="routing")
    workflow = (
        WorkflowBuilder(start_executor=triage)
        .add_edge(triage, routing)
        .build()
    )
    return workflow


def main():
    """Start the hosted agent HTTP server."""
    logger.info("Starting NHS Referral Triage & Routing Agent...")
    logger.info("Project endpoint: %s", os.getenv("FOUNDRY_PROJECT_ENDPOINT", "NOT SET"))
    logger.info("Model deployment: %s", os.getenv("FOUNDRY_MODEL_DEPLOYMENT_NAME", "NOT SET"))

    # Local CLI test mode: pass referral text as argument or pipe via stdin
    if "--local" in sys.argv:
        workflow = create_workflow()

        # Gather input: from --file <path>, --text <text>, or stdin
        referral_text = ""
        if "--file" in sys.argv:
            file_path = sys.argv[sys.argv.index("--file") + 1]
            with open(file_path, "r", encoding="utf-8") as f:
                referral_text = f.read()
        elif "--text" in sys.argv:
            referral_text = sys.argv[sys.argv.index("--text") + 1]
        else:
            print("Reading referral from stdin (paste text, then Ctrl+Z + Enter on Windows):")
            referral_text = sys.stdin.read()

        async def run_local():
            result = workflow.run(referral_text, stream=True)
            async for event in result:
                if event.type == "output":
                    print(event.data)
                elif event.type == "executor_failed":
                    print(f"ERROR [{event.executor_id}]: {event.data}", file=sys.stderr)
            print()  # trailing newline

        asyncio.run(run_local())
    else:
        try:
            from azure.ai.agentserver.agentframework import from_agent_framework
            logger.info("Creating hosted agent server from workflow factory...")
            # Pass factory function — the adapter creates a fresh Workflow per request
            server = from_agent_framework(create_workflow)
            logger.info("Starting hosted agent server on port 8090...")
            sys.stdout.flush()
            sys.stderr.flush()
            server.run()
        except Exception as e:
            logger.error("Failed to start hosted agent server: %s", e, exc_info=True)
            sys.stdout.flush()
            sys.stderr.flush()
            raise


if __name__ == "__main__":
    main()
