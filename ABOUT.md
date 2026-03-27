# About This App — NHS Referral Triage & Routing Agent

## Table of Contents

1. [What Does This App Do?](#what-does-this-app-do)
2. [The Problem It Solves](#the-problem-it-solves)
3. [How It Was Built](#how-it-was-built)
4. [How the Agents Work](#how-the-agents-work)
5. [The Triage Agent — In Detail](#the-triage-agent--in-detail)
6. [The Routing Agent — In Detail](#the-routing-agent--in-detail)
7. [Clinical Terms Explained](#clinical-terms-explained)
8. [The Web App](#the-web-app)
9. [Project Structure](#project-structure)
10. [Why This Matters for Healthcare](#why-this-matters-for-healthcare)

---

## What Does This App Do?

This app uses AI to read GP referral letters and do two things:

1. **Triage** — Decide how urgent the referral is (Routine, Urgent, or 2-Week Wait).
2. **Route** — Decide which hospital specialty the patient should be sent to (e.g., Cardiology, Gastroenterology, Breast Surgery).

It mimics the work of a human referral triage team — but does it in seconds rather than hours.

### A Simple Example

A GP writes a letter saying:

> "Mr Williams, age 59, has had rectal bleeding and a change in bowel habit for 6 weeks, with 4kg weight loss. His FIT test is strongly positive."

The app reads this and outputs:

- **Urgency**: 2-Week Wait (suspected cancer)
- **Specialty**: Gastroenterology / Colorectal Surgery
- **Pathway**: 2WW Suspected Cancer Pathway
- **Timeframe**: Seen within 14 calendar days

It also produces a structured triage summary and a disclaimer that a human must review the decision.

---

## The Problem It Solves

### The NHS Referral Bottleneck

When a GP decides a patient needs to see a hospital specialist, they write a **referral letter**. This letter is sent to the hospital, where a **triage team** reads it and decides:

- How urgent is this?
- Which department should see the patient?
- How quickly should they be seen?

This process is called **referral triage and routing**, and it is one of the biggest bottlenecks in the NHS.

### Why It's a Problem

- **Volume**: The NHS handles millions of GP referrals per year. Each one needs to be read, assessed, and routed by a human.
- **Delays**: Triage teams are often understaffed. Referrals can sit unread for days or weeks, delaying care for patients who may be seriously ill.
- **Inconsistency**: Different triage staff may classify the same referral differently. There is no guarantee that a 2-week wait case is always caught as 2-week wait.
- **Cancer pathways at risk**: The **2-Week Wait (2WW)** pathway exists so that patients with suspected cancer are seen within 14 days. If a referral is not correctly identified as 2WW, the patient may wait months instead of days. This can be the difference between early and late-stage diagnosis.
- **Administrative burden**: Clinicians and admin staff spend significant time on repetitive document processing instead of patient care.

### How This App Helps

This app does not replace clinical judgement. It assists the triage team by:

- **Reading the letter instantly** — extracting symptoms, history, medications, red flags, and test results.
- **Applying NHS guidelines automatically** — checking the referral against NICE NG12 criteria and NHS urgency categories.
- **Flagging urgent cases** — ensuring suspected cancer referrals are never accidentally classified as routine.
- **Routing to the right specialty** — matching the clinical presentation to the correct department.
- **Producing a structured summary** — so the receiving team gets a clean, standardised overview instead of a free-text letter.

The human triage team still makes the final decision. The AI gives them a head start.

---

## How It Was Built

### Technology Stack

| Component | Technology |
|-----------|-----------|
| AI Model | **GPT-4o** (OpenAI, hosted on Azure) |
| Agent Framework | **Microsoft Agent Framework** (Python SDK, v1.0.0rc3) |
| Cloud Platform | **Azure AI Foundry** (model hosting, agent deployment) |
| Web App | **Flask** (Python web framework) |
| Frontend Styling | **NHS.UK Frontend** (official NHS design system, v9.6.0) |
| PDF Processing | **pdfplumber** (Python library for extracting text from PDFs) |
| Containerisation | **Docker** (for cloud deployment) |
| Container Registry | **Azure Container Registry (ACR)** |
| Authentication | **Azure Identity** (DefaultAzureCredential) |

### How the Pieces Fit Together

```
┌─────────────────────────────────────────────────────────┐
│                    Web App (Flask)                       │
│                                                         │
│   User pastes referral letter → clicks "Submit"         │
│                        │                                │
│                        ▼                                │
│              ┌─── Agent Workflow ───┐                   │
│              │                      │                   │
│              │  ① Triage Agent      │ ← reads the       │
│              │     (GPT-4o)         │   letter, extracts │
│              │                      │   data, classifies │
│              │         │            │   urgency          │
│              │         ▼            │                    │
│              │  ② Routing Agent     │ ← takes triage     │
│              │     (GPT-4o)         │   output, routes   │
│              │                      │   to specialty,    │
│              │                      │   writes summary   │
│              └──────────────────────┘                    │
│                        │                                │
│                        ▼                                │
│             Result displayed as NHS-styled card          │
└─────────────────────────────────────────────────────────┘
```

### Step-by-Step: How It Was Built

1. **Designed the agents** — Wrote detailed system prompts defining the triage and routing agent's roles, rules, and expected JSON output format.
2. **Embedded NHS clinical guidelines** — The triage agent's system prompt contains the full NICE NG12 suspected cancer criteria and NHS referral urgency categories, so the AI applies real clinical rules.
3. **Built the multi-agent workflow** — Used the Microsoft Agent Framework to chain the two agents in a sequential pipeline: Triage first, then Routing. The framework manages state passing between them.
4. **Connected to Azure AI Foundry** — The agents call GPT-4o via the Azure AI Foundry project endpoint using the `AzureAIClient` from the SDK.
5. **Created mock referral letters** — Wrote three realistic GP referral letters (routine, urgent, 2-week wait) for testing.
6. **Built the web app** — Created a Flask backend that runs the workflow and renders results. The frontend uses the official NHS.UK design system so it looks and feels like a real NHS service.
7. **Containerised for deployment** — Packaged the agent in a Docker container and deployed it to Azure AI Foundry via Azure Container Registry.

---

## How the Agents Work

This app uses a **multi-agent architecture**. Instead of one big AI doing everything, the work is split between two specialised agents that run one after the other:

### Agent 1: The Triage Agent

**Job**: Read the GP referral letter and classify how urgent it is.

- Extracts patient demographics (age, gender)
- Identifies symptoms and their duration
- Notes relevant medical history and medications
- Spots **red flag symptoms** (e.g., unexplained weight loss, rectal bleeding)
- Checks test results (blood tests, imaging, etc.)
- Classifies urgency as **Routine**, **Urgent**, or **2-Week Wait**
- Provides reasoning and a confidence score

### Agent 2: The Routing Agent

**Job**: Take the triage output and decide where the patient should go.

- Routes to the correct NHS specialty (e.g., Cardiology, Dermatology, Colorectal Surgery)
- Determines the referral pathway (Routine Outpatient, Urgent, or 2WW Cancer Pathway)
- Sets the expected timeframe (6–12 weeks, 2 weeks, or 14 days)
- Writes a professional triage summary suitable for clinical documentation
- Appends a mandatory safety disclaimer

### How They Talk to Each Other

The Microsoft Agent Framework handles communication between the agents:

1. The **Triage Agent** processes the referral letter and produces a JSON result.
2. This result is stored in a shared **workflow state** and sent as a message to the next agent.
3. The **Routing Agent** receives the triage JSON, analyses it, and produces the final output.

In code, this looks like:

```python
triage = TriageExecutor(id="triage")
routing = RoutingExecutor(id="routing")

workflow = (
    WorkflowBuilder(start_executor=triage)
    .add_edge(triage, routing)
    .build()
)
```

The `WorkflowBuilder` creates a directed graph — triage feeds into routing. When the workflow runs, the framework automatically pipes the output of one agent into the input of the next.

---

## The Triage Agent — In Detail

### What It Extracts

From a GP referral letter, the Triage Agent pulls out:

| Field | Example |
|-------|---------|
| Patient Age | 59 |
| Patient Gender | Male |
| Presenting Symptoms | Change in bowel habit, rectal bleeding, weight loss |
| Symptom Duration | 6 weeks |
| Past Medical History | Diverticular disease, hypercholesterolaemia |
| Current Medications | Simvastatin 40mg, Ispaghula husk |
| Red Flags | Rectal bleeding + bowel habit change, weight loss, iron deficiency anaemia |
| Investigation Results | Hb 108 (low), Ferritin 8 (low), CEA 8.2 (elevated), FIT 342 (positive) |
| GP's Concerns | Suspected lower GI malignancy |

### Urgency Classification Rules

The agent classifies urgency based on NHS guidelines:

**Routine** — The patient has a stable, chronic condition with no red flags. Example: a 67-year-old with knee arthritis. Seen within 6–12 weeks.

**Urgent** — The patient has significant symptoms needing quick specialist review, but it's not a suspected cancer. Example: new-onset atrial fibrillation with a fast heart rate. Seen within 2 weeks.

**2-Week Wait (2WW)** — The patient has symptoms that match the NICE NG12 suspected cancer criteria. Example: a 59-year-old man with rectal bleeding, bowel habit change, and a positive FIT test. Must be seen within 14 calendar days.

### What Is NICE NG12?

NICE NG12 is a guideline published by the **National Institute for Health and Care Excellence (NICE)**. Its full title is *"Suspected cancer: recognition and referral"*. It lists the specific symptom combinations that should trigger an urgent cancer referral. The Triage Agent's system prompt contains these criteria so the AI can check each referral against them.

---

## The Routing Agent — In Detail

### Specialty Routing Map

The Routing Agent uses this mapping to decide which hospital department should receive the referral:

| Symptoms / Presentation | Routed To |
|--------------------------|-----------|
| Chest pain, palpitations, arrhythmia, heart failure | Cardiology |
| Change in bowel habit, rectal bleeding, abdominal mass | Gastroenterology / Colorectal Surgery |
| Dysphagia, upper GI symptoms | Upper GI Surgery / Gastroenterology |
| Breast lump, breast skin changes | Breast Surgery |
| Haemoptysis, persistent cough, abnormal CXR | Respiratory Medicine |
| Skin lesions, suspicious moles | Dermatology |
| Joint pain, swelling, stiffness | Rheumatology / Orthopaedics |
| Headache, neurological symptoms, seizures | Neurology |
| Haematuria, prostate symptoms | Urology |
| Neck lump, hoarseness, throat symptoms | ENT (Ear, Nose & Throat) |
| Post-menopausal bleeding, pelvic mass | Gynaecology |
| Unexplained lymphadenopathy, splenomegaly | Haematology |
| Thyroid nodule, endocrine symptoms | Endocrinology |
| Visual disturbance, eye symptoms | Ophthalmology |
| Back pain with red flags | Spinal Surgery / Neurosurgery |

### Pathways and Timeframes

| Urgency | Pathway Name | Priority | Timeframe |
|---------|-------------|----------|-----------|
| Routine | Routine Outpatient Referral | Standard | 6–12 weeks |
| Urgent | Urgent Referral | High | Within 2 weeks |
| 2-Week Wait | 2WW Suspected Cancer Pathway (NICE NG12) | Critical | Within 14 calendar days |

### The Triage Summary

The Routing Agent writes a professional summary with four sections:

1. **Referral Summary** — A brief description of the patient and presenting complaint.
2. **Key Clinical Findings** — Bullet points of the important clinical information.
3. **Urgency Classification** — The assigned urgency with a brief justification.
4. **Recommended Action** — Which specialty and pathway the referral should follow.

Every output also includes a **safety disclaimer** stating that the AI output is for administrative routing only and must be reviewed by a qualified healthcare professional.

---

## Clinical Terms Explained

If you're not from a medical background, here's a plain-English glossary of the clinical terms used in this app:

### Referral and Triage Terms

| Term | What It Means |
|------|--------------|
| **GP** | General Practitioner — a family doctor. The first point of contact in the NHS. |
| **Referral** | When a GP sends a patient to a hospital specialist because the patient needs care beyond what the GP can provide. |
| **Triage** | The process of deciding how urgent a case is and prioritising it accordingly. Borrowed from battlefield medicine. |
| **Routing** | Directing the referral to the correct hospital department (specialty). |
| **2-Week Wait (2WW)** | An NHS fast-track pathway for patients with suspected cancer. They must be seen by a specialist within 14 calendar days of the GP's referral. |
| **NICE** | The National Institute for Health and Care Excellence — a UK body that publishes clinical guidelines. |
| **NICE NG12** | The specific NICE guideline titled "Suspected cancer: recognition and referral". It lists the symptoms that should trigger a 2WW referral. |

### Symptoms and Red Flags

| Term | What It Means |
|------|--------------|
| **Red flag symptoms** | Warning signs that suggest a serious underlying condition (often cancer). These require urgent investigation. |
| **Dysphagia** | Difficulty swallowing. A red flag for oesophageal (food pipe) cancer. |
| **Haemoptysis** | Coughing up blood. A red flag for lung cancer. |
| **Haematuria** | Blood in the urine. Can be visible or found on testing. A red flag for bladder or kidney cancer. |
| **Rectal bleeding** | Blood from the back passage. Combined with a change in bowel habit, it's a red flag for bowel cancer. |
| **Change in bowel habit** | A significant, persistent change in how often or how you go to the toilet (e.g., new diarrhoea or constipation). |
| **Post-menopausal bleeding** | Vaginal bleeding after menopause. A red flag for uterine (womb) cancer. |
| **Lymphadenopathy** | Swollen lymph nodes (glands), often in the neck, armpit, or groin. Can indicate lymphoma or other cancers. |
| **Splenomegaly** | An enlarged spleen. Can indicate blood cancers like lymphoma or leukaemia. |
| **Night sweats** | Drenching sweats at night, unrelated to room temperature. A "B symptom" associated with lymphoma. |
| **Unintentional weight loss** | Losing more than 5% of body weight in 3 months without trying. A red flag across many cancer types. |
| **ABCDE criteria** | A checklist for suspicious moles: **A**symmetry, **B**order irregularity, **C**olour variation, **D**iameter >6mm, **E**volving. |
| **Atrial fibrillation (AF)** | An irregular heart rhythm. Not cancer-related, but classified as "Urgent" because it can cause strokes if untreated. |
| **Cauda equina syndrome** | Compression of the nerves at the base of the spinal cord. A surgical emergency. |

### Blood Tests and Investigations

| Term | What It Means |
|------|--------------|
| **FBC** | Full Blood Count — a routine blood test measuring red cells, white cells, and platelets. |
| **Hb** (Haemoglobin) | The protein in red blood cells that carries oxygen. Low Hb = anaemia. |
| **MCV** | Mean Corpuscular Volume — the average size of red blood cells. Low MCV suggests iron deficiency. |
| **Ferritin** | A blood marker for iron stores. Low ferritin confirms iron deficiency. |
| **CEA** | Carcinoembryonic Antigen — a tumour marker. Mildly elevated levels can suggest bowel cancer (but can also be raised in other conditions). |
| **FIT test** | Faecal Immunochemical Test — checks for hidden blood in stool. A positive result (>10 μg Hb/g) is a strong indicator of bowel pathology. |
| **PSA** | Prostate-Specific Antigen — a blood test used to screen for prostate cancer. |
| **CXR** | Chest X-ray. Used to look for lung abnormalities including tumours. |
| **ECG** | Electrocardiogram — a test that records the electrical activity of the heart. Used to diagnose arrhythmias (abnormal heart rhythms). |
| **HbA1c** | A blood test measuring average blood sugar over 2–3 months. Used to monitor diabetes. |
| **TSH** | Thyroid-Stimulating Hormone — a blood test for thyroid function. |
| **LFTs** | Liver Function Tests — blood tests checking how well the liver is working. |
| **U&Es** | Urea and Electrolytes — blood tests for kidney function. |
| **DRE** | Digital Rectal Examination — a physical examination of the rectum using a gloved finger. |
| **CHA₂DS₂-VASc** | A scoring system that estimates stroke risk in patients with atrial fibrillation. Used to decide whether the patient needs blood-thinning medication. |

### Medical Abbreviations

| Abbreviation | Meaning |
|-------------|---------|
| **OD** | Once daily |
| **BD** | Twice daily |
| **QDS** | Four times daily |
| **ON** | At night |
| **PRN** | As needed |
| **PND** | Paroxysmal Nocturnal Dyspnoea — waking up breathless at night |
| **JVP** | Jugular Venous Pressure — a measure of pressure in the neck veins, indicates heart function |
| **BMI** | Body Mass Index — a measurement of body fat based on height and weight |
| **PPI** | Proton Pump Inhibitor — a type of acid-reducing medication (e.g., omeprazole) |
| **GI** | Gastrointestinal — relating to the stomach and intestines |
| **ENT** | Ear, Nose & Throat |
| **TIA** | Transient Ischaemic Attack — a "mini stroke" |

---

## The Web App

### What It Looks Like

The web app is styled using the **NHS.UK Frontend design system** — the same design framework used by real NHS digital services (like the NHS website and NHS App). This means:

- The **NHS blue header** with the NHS logo
- Clean, accessible typography
- NHS design patterns for forms, buttons, and content layout

### How to Run It

```bash
# From the project root, with the virtual environment activated:
cd webapp
python server.py
```

The app runs at `http://127.0.0.1:5050`.

### How It Works

1. **User opens the page** — sees a form with a text area and three sample referral buttons.
2. **User pastes a referral letter** (or clicks a sample) — the text fills the text area.
3. **User clicks "Submit for Triage"** — the browser sends the text to the Flask backend.
4. **The backend runs the full agent workflow** — Triage Agent → Routing Agent, using GPT-4o via Azure AI Foundry.
5. **The result comes back as JSON** — containing specialty, urgency, pathway, timeframe, summary, and disclaimer.
6. **The frontend renders a clean card** — showing the urgency badge, specialty, pathway, timeframe, key findings, and recommended action in a simple, readable format.

### Sample Referrals Included

The app comes with three built-in sample referral letters you can try with one click:

| Sample | Patient | Urgency | What Happens |
|--------|---------|---------|-------------|
| **2-Week Wait** | Mr Robert Williams, 59, rectal bleeding + bowel habit change + weight loss + positive FIT test | 2-Week Wait | Routed to Colorectal Surgery via 2WW cancer pathway, seen within 14 days |
| **Routine** | Mrs Margaret Thompson, 67, bilateral knee pain for 3 months, no red flags | Routine | Routed to Orthopaedics via routine outpatient referral, seen within 6–12 weeks |
| **Urgent** | Mr James Crawford, 54, new-onset atrial fibrillation with fast heart rate | Urgent | Routed to Cardiology via urgent referral, seen within 2 weeks |

---

## Project Structure

```
foundry-referral-triage-and-routing/
│
├── app.py                          # Main entrypoint — defines the two agents 
│                                   #   and the sequential workflow
│
├── agents/
│   ├── triage_agent.py             # Loads the triage system prompt, provides
│   │                               #   agent name and model config
│   └── routing_agent.py            # Loads the routing system prompt, provides
│                                   #   agent name and model config
│
├── prompts/
│   ├── triage_system.md            # Full system prompt for the Triage Agent
│   │                               #   (includes NICE NG12 criteria, red flags,
│   │                               #   JSON output format)
│   └── routing_system.md           # Full system prompt for the Routing Agent
│                                   #   (includes specialty map, pathways,
│                                   #   summary template, JSON output format)
│
├── data/
│   ├── nhs_guidance.md             # NHS referral classification guidance
│   │                               #   (reference document)
│   └── mock_referrals/
│       ├── referral_2ww.txt        # Sample 2-Week Wait referral (lower GI)
│       ├── referral_urgent.txt     # Sample Urgent referral (new-onset AF)
│       └── referral_routine.txt    # Sample Routine referral (knee OA)
│
├── models/
│   └── schemas.py                  # Pydantic data models for referral data
│
├── tools/
│   └── pdf_extractor.py            # Extracts text from base64-encoded PDFs
│
├── webapp/
│   ├── server.py                   # Flask backend — runs the workflow and
│   │                               #   serves the web interface
│   ├── templates/
│   │   ├── base.html               # Base template with NHS header/footer
│   │   ├── index.html              # Main page — referral form + results
│   │   └── about.html              # About page
│   └── static/
│       ├── css/app.css             # Custom styles (urgency badges, cards)
│       └── js/app.js               # Frontend logic (form handling, JSON 
│                                   #   parsing, result rendering)
│
├── Dockerfile                      # Container build for cloud deployment
├── agent.yaml                      # Azure AI Foundry agent manifest
├── requirements.txt                # Python dependencies
├── .env                            # Environment variables (Foundry endpoint,
│                                   #   model deployment name)
└── .foundry/
    └── agent-metadata.yaml         # Foundry workspace metadata
```

---

## Why This Matters for Healthcare

### The Bigger Picture

The NHS is under enormous pressure. Waiting lists are at record highs. Clinical staff are stretched thin. Referral triage is a manual, time-consuming task that creates a bottleneck between primary care (GPs) and secondary care (hospitals).

AI cannot and should not replace clinicians. But it can handle the repetitive, pattern-matching parts of the referral process — reading letters, extracting key information, checking against guidelines, and flagging urgent cases.

### What This App Demonstrates

1. **Speed** — A referral that might sit unread for days can be triaged in seconds.
2. **Consistency** — The AI applies the same NHS guidelines every time. Human triage can vary depending on who reads the letter, how busy they are, and how tired they are.
3. **Safety net for cancer pathways** — The 2-Week Wait pathway exists because early cancer detection saves lives. An AI that systematically checks every referral against NICE NG12 criteria reduces the risk of a cancer referral being accidentally downgraded.
4. **Structured output** — Instead of free-text letters being manually interpreted, the AI produces standardised JSON output that can feed directly into hospital referral management systems.
5. **Scalability** — The system can process thousands of referrals simultaneously, something no human triage team can do.

### What This App Does NOT Do

- It does **not** diagnose patients.
- It does **not** make final clinical decisions.
- It does **not** replace the triage team — it assists them.
- Every output includes a disclaimer stating that a qualified healthcare professional must review and confirm the triage decision.

### The Vision

A system like this could sit between the GP's referral and the hospital's triage team. It pre-processes every referral, flags urgency, routes to the right department, and presents the triage team with a clean summary. The human team then reviews and confirms (or overrides) the AI's suggestion. The result: faster triage, fewer missed urgent cases, and less administrative burden on clinical staff.

---

*Built with Microsoft Agent Framework, Azure AI Foundry, and GPT-4o.*
