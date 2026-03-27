# NHS Referral Triage & Routing Agent

AI-powered multi-agent workflow for NHS GP referral triage and routing, built with Microsoft Agent Framework and deployed on Azure AI Foundry.

## What It Does

Takes a GP referral letter (text or PDF) and:

1. **Extracts** key clinical information (symptoms, history, medications, red flags)
2. **Classifies** urgency: **Routine** / **Urgent** / **2-Week Wait**
3. **Routes** to the correct NHS specialty
4. **Generates** a triage summary with safety disclaimers

## Architecture

```
GP Referral Input (text/PDF)
        │
        ▼
┌─ Sequential Workflow ─────────────────────┐
│                                            │
│  [1] Triage Agent                          │
│      - Extracts clinical data              │
│      - Classifies urgency (NHS criteria)   │
│      - Applies NICE NG12 2WW guidance      │
│                                            │
│  [2] Routing Agent                         │
│      - Maps to specialty department        │
│      - Determines referral pathway         │
│      - Generates triage summary            │
│      - Appends safety disclaimer           │
│                                            │
└────────────────────────────────────────────┘
        │
        ▼
  Structured Triage & Routing Output (JSON)
```

## Foundry Features Demonstrated

- **Agent orchestration** — Triage Agent + Routing Agent in sequential workflow
- **Content understanding** — Document processing (text + PDF extraction)
- **Prompt grounding** — NHS referral guidance (NICE NG12) embedded in system prompts
- **Observability** — Structured logging of agent reasoning at each step
- **Safety & guardrails** — Medical disclaimers, no-diagnosis policy, input validation

## Quick Start

### Prerequisites

- Python 3.10+
- Azure AI Foundry project with gpt-4o deployed
- Azure CLI authenticated (`az login`)

### Setup

```bash
# Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Configure environment
# Edit .env with your Foundry project endpoint
```

### Run Locally

```bash
python app.py
```

Server starts on `http://localhost:8088`. Send a test request:

```bash
curl -X POST http://localhost:8088/responses \
  -H "Content-Type: application/json" \
  -d '{"input": "Dear Colleague, Re: Mr Robert Williams... [referral text]"}'
```

### Debug with AI Toolkit

Use the VS Code launch configuration "Debug NHS Referral Agent (HTTP Server)" to start with the Agent Inspector for interactive testing and step-through debugging.

## Project Structure

```
├── app.py                         # Main entrypoint — workflow + hosting adapter
├── agents/
│   ├── triage_agent.py            # Triage Agent configuration
│   └── routing_agent.py           # Routing Agent configuration
├── tools/
│   └── pdf_extractor.py           # PDF text extraction (pdfplumber)
├── prompts/
│   ├── triage_system.md           # Triage system prompt + NHS guidance
│   └── routing_system.md          # Routing prompt + specialty mappings
├── data/
│   ├── mock_referrals/            # Mock GP referral letters
│   └── nhs_guidance.md            # NHS referral pathway guidance
├── models/
│   └── schemas.py                 # Pydantic data models
├── .foundry/agent-metadata.yaml   # Foundry workspace metadata
├── agent.yaml                     # Foundry agent manifest
├── Dockerfile                     # Container build spec
├── requirements.txt               # Python dependencies
└── .env                           # Environment configuration
```

## Mock Referral Cases

| File | Urgency | Specialty | Description |
|------|---------|-----------|-------------|
| `referral_routine.txt` | Routine | Orthopaedics | Bilateral knee OA, 67yo female |
| `referral_urgent.txt` | Urgent | Cardiology | New-onset AF, 54yo male |
| `referral_2ww.txt` | 2-Week Wait | Colorectal Surgery | Suspected lower GI malignancy, 59yo male |

## Safety

This agent includes mandatory safety guardrails:

- **No diagnosis**: The agent explicitly states it is performing administrative triage, not clinical diagnosis
- **Mandatory disclaimer**: Every output includes a disclaimer that all decisions must be reviewed by a qualified healthcare professional
- **Input validation**: Non-referral inputs are flagged
- **No PII in logs**: Patient data is not logged

## Deployment

Deploy to Azure AI Foundry using the `microsoft-foundry` deploy skill or manually:

```bash
# Build container (must use linux/amd64)
docker build --platform linux/amd64 -t nhs-referral-triage-routing .

# Tag and push to ACR
docker tag nhs-referral-triage-routing <your-acr>.azurecr.io/nhs-referral-triage-routing:latest
docker push <your-acr>.azurecr.io/nhs-referral-triage-routing:latest
```

## SDK Versions

- `agent-framework-azure-ai==1.0.0rc3`
- `agent-framework-core==1.0.0rc3`
- `azure-ai-agentserver-agentframework==1.0.0b16`
- `azure-ai-agentserver-core==1.0.0b16`
