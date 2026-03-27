/**
 * NHS Referral Triage & Routing — Client-side JavaScript
 *
 * Handles form submission, sample loading, SSE streaming,
 * and result rendering.
 */

/* ── Sample referral texts ─────────────────────────────── */

const SAMPLES = {
  "2ww": `Dear Colleague,

Re: Mr Robert Williams, DOB: 03/11/1966 (Age 59)
NHS Number: 558 203 7761
Address: 22 Church Lane, Salford, M7 4EF

2-WEEK WAIT REFERRAL — SUSPECTED LOWER GI MALIGNANCY

I am referring Mr Williams under the 2-week wait pathway for suspected lower gastrointestinal malignancy.

Presenting Complaint:
Mr Williams presents with a 6-week history of change in bowel habit. He reports previously regular bowel movements (once daily) that have changed to alternating constipation and loose stools, occurring 3-4 times daily. He has noticed intermittent rectal bleeding — bright red blood mixed with stool, occurring approximately 3 times per week for the past 4 weeks. He also reports a 4kg unintentional weight loss over the past 2 months.

He additionally complains of lower abdominal discomfort, predominantly left-sided, described as a dull ache. He reports reduced appetite and increased fatigue over the past month.

Past Medical History:
- Diverticular disease (diagnosed 2019)
- Hypercholesterolaemia
- Father diagnosed with colorectal cancer age 63

Current Medications:
- Simvastatin 40mg ON
- Ispaghula husk sachets BD

Examination:
Abdomen: Soft, mild tenderness left iliac fossa. No palpable masses abdominally.
DRE: No palpable rectal mass. Stool noted to be positive for occult blood.
General: Patient appears to have lost weight. No palpable lymphadenopathy. No jaundice or pallor.

Investigations:
FBC: Hb 108 g/L (low — MCV 72, suggesting iron deficiency),
Ferritin 8 μg/L (low). Other bloods: LFTs normal, CEA 8.2 (mildly elevated).
FIT test: 342 μg Hb/g faeces (positive, threshold >10).

This patient meets NICE NG12 criteria for 2-week wait referral:
- Age ≥40 with change in bowel habit AND rectal bleeding
- Unexplained iron deficiency anaemia (Hb <110 in male)
- Positive FIT test
- Family history of colorectal cancer

I would be grateful for urgent assessment under the 2-week wait pathway.`,

  "routine": `Dear Colleague,

Re: Mrs Margaret Thompson, DOB: 15/03/1958 (Age 67)
NHS Number: 943 815 2074
Address: 14 Elm Grove, Stockport, SK4 2PQ

I would be grateful for your opinion regarding Mrs Thompson who has been experiencing bilateral knee pain for approximately 3 months.

Presenting Complaint:
Mrs Thompson reports gradual onset of bilateral knee pain, worse on the right side, exacerbated by walking and climbing stairs. She describes morning stiffness lasting approximately 20 minutes. There is no history of trauma, locking, or giving way. She has not experienced any night pain or rest pain.

Past Medical History:
- Hypertension (well controlled)
- Type 2 Diabetes Mellitus (diet controlled, HbA1c 48)
- Hypercholesterolaemia

Current Medications:
- Amlodipine 5mg OD
- Atorvastatin 20mg ON
- Paracetamol 1g QDS PRN

Examination:
Bilateral knee crepitus on flexion. Full range of movement. No effusion. Ligaments stable. BMI 31.

Investigations:
X-ray bilateral knees: Mild to moderate degenerative changes bilaterally, more marked on the right. No fracture or significant effusion.

I would appreciate your assessment regarding management options. She has tried regular paracetamol and topical NSAIDs with limited benefit. She is keen to explore further options including physiotherapy referral and potential injection therapy.

Yours sincerely,
Dr Sarah Mitchell
Heaton Mersey Medical Practice`,

  "urgent": `Dear Colleague,

Re: Mr James Crawford, DOB: 22/07/1971 (Age 54)
NHS Number: 721 459 8833
Address: 8 Victoria Road, Manchester, M20 3FH

URGENT REFERRAL

I am writing to urgently refer Mr Crawford who presented today with new-onset palpitations and breathlessness on exertion over the past 10 days.

Presenting Complaint:
Mr Crawford reports intermittent palpitations occurring several times daily, each episode lasting 30 minutes to 2 hours. He describes associated breathlessness on moderate exertion (can manage one flight of stairs but becomes breathless on the second). He has also noticed reduced exercise tolerance — previously able to jog 5km, now struggles with brisk walking. No chest pain, syncope, or presyncope. No orthopnoea or PND.

Past Medical History:
- Asthma (mild, well controlled)
- Appendicectomy age 19

Current Medications:
- Salbutamol 100mcg inhaler PRN
- No regular medications

Examination:
Irregularly irregular pulse, rate approximately 110-130 bpm. BP 138/82. No murmurs. Chest clear. No peripheral oedema. JVP not elevated.

Investigations:
ECG performed in surgery: Atrial fibrillation with fast ventricular response, rate 124bpm. No ST changes or acute ischaemic features.
Bloods: TSH normal (2.1), FBC normal, U&Es normal, HbA1c 39.

I have commenced rate control with Bisoprolol 2.5mg OD and referred for anticoagulation assessment (CHA2DS2-VASc score 1). Given the new onset AF with significant symptoms and fast ventricular response, I would be grateful for urgent cardiology review to consider rhythm control strategy and further investigation including echocardiography.

Yours sincerely,
Dr Ahmed Hassan
Didsbury Medical Centre`
};

/* ── DOM references ────────────────────────────────────── */

const textarea    = document.getElementById("referral-text");
const submitBtn   = document.getElementById("submit-btn");
const processing  = document.getElementById("processing");
const resultsPanel = document.getElementById("results-panel");
const resultContent = document.getElementById("result-content");
const resetBtn    = document.getElementById("reset-btn");

/* ── Sample buttons ────────────────────────────────────── */

document.querySelectorAll("[data-sample]").forEach(btn => {
  btn.addEventListener("click", () => {
    const key = btn.getAttribute("data-sample");
    if (SAMPLES[key]) {
      textarea.value = SAMPLES[key];
      textarea.focus();
    }
  });
});

/* ── Submit handler ────────────────────────────────────── */

submitBtn.addEventListener("click", async () => {
  const text = textarea.value.trim();
  if (!text) {
    textarea.classList.add("nhsuk-textarea--error");
    return;
  }
  textarea.classList.remove("nhsuk-textarea--error");

  // Show processing, hide previous results
  submitBtn.disabled = true;
  processing.style.display = "block";
  resultsPanel.style.display = "none";
  resultContent.innerHTML = "";

  try {
    const resp = await fetch("/api/triage-sync", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ referral_text: text }),
    });

    const data = await resp.json();

    if (data.error) {
      resultContent.innerHTML = `<p class="result-error">${escapeHtml(data.error)}</p>`;
    } else {
      resultContent.innerHTML = renderResult(data.result || "No output returned.");
    }
  } catch (err) {
    resultContent.innerHTML = `<p class="result-error">Request failed: ${escapeHtml(err.message)}</p>`;
  } finally {
    processing.style.display = "none";
    resultsPanel.style.display = "block";
    submitBtn.disabled = false;
    resultsPanel.scrollIntoView({ behavior: "smooth" });
  }
});

/* ── Reset button ──────────────────────────────────────── */

resetBtn.addEventListener("click", () => {
  resultsPanel.style.display = "none";
  resultContent.innerHTML = "";
  textarea.value = "";
  textarea.focus();
  window.scrollTo({ top: 0, behavior: "smooth" });
});

/* ── Result renderer ───────────────────────────────────── */

/**
 * Try to extract JSON from the agent output (which may be wrapped
 * in ```json ... ``` code fences) and render it as an NHS-styled card.
 * Falls back to simple markdown rendering if JSON parsing fails.
 */
function renderResult(text) {
  const parsed = tryParseJson(text);
  if (parsed) return renderTriageCard(parsed);
  return renderMarkdown(text);
}

/** Strip code fences and try to parse JSON from the text. */
function tryParseJson(text) {
  // Strip ```json ... ``` or ``` ... ```
  let cleaned = text.replace(/^```(?:json)?\s*\n?/i, "").replace(/\n?```\s*$/i, "").trim();
  try { return JSON.parse(cleaned); } catch (_) { /* ignore */ }
  // Try the raw text as-is
  try { return JSON.parse(text.trim()); } catch (_) { return null; }
}

/** Map priority keywords to NHS urgency badge classes. */
function urgencyClass(priority) {
  const p = (priority || "").toLowerCase();
  if (p.includes("critical") || p.includes("2")) return "urgency-2ww";
  if (p.includes("high") || p.includes("urgent")) return "urgency-urgent";
  return "urgency-routine";
}

/** Render a parsed triage JSON object as a simple, easy-to-read summary. */
function renderTriageCard(obj) {
  const e = escapeHtml;
  const priority = obj.priority_level || "Unknown";
  const badge = `<span class="urgency-badge ${urgencyClass(priority)}">${e(priority)}</span>`;
  const summary = obj.triage_summary;

  let html = `<div class="triage-card">`;

  // ── Top: big badge + specialty ──
  html += `<div class="triage-topline">${badge}`;
  if (obj.target_specialty) {
    html += ` <span class="triage-specialty">${e(obj.target_specialty)}</span>`;
  }
  html += `</div>`;

  // ── Simple detail rows ──
  html += `<table class="triage-details"><tbody>`;
  if (obj.recommended_pathway) {
    html += `<tr><td class="triage-label">Pathway</td><td>${e(obj.recommended_pathway)}</td></tr>`;
  }
  if (obj.recommended_timeframe) {
    html += `<tr><td class="triage-label">Timeframe</td><td>${e(obj.recommended_timeframe)}</td></tr>`;
  }
  html += `</tbody></table>`;

  // ── Summary paragraph ──
  if (summary) {
    const summaryText = typeof summary === "string"
      ? summary
      : summary["Referral Summary"] || "";
    if (summaryText) {
      html += `<h3 class="nhsuk-heading-s">Summary</h3><p>${e(summaryText)}</p>`;
    }
  }

  // ── Key findings as a bullet list ──
  if (summary && summary["Key Clinical Findings"]) {
    const findings = summary["Key Clinical Findings"];
    const items = Array.isArray(findings) ? findings : [findings];
    html += `<h3 class="nhsuk-heading-s">Key findings</h3><ul class="nhsuk-list nhsuk-list--bullet">`;
    items.forEach(f => { html += `<li>${e(f)}</li>`; });
    html += `</ul>`;
  }

  // ── Recommended action (one line) ──
  const action = summary && typeof summary === "object" ? summary["Recommended Action"] : null;
  if (action) {
    html += `<h3 class="nhsuk-heading-s">Recommended action</h3><p>${e(action)}</p>`;
  }

  // ── Disclaimer (small text at bottom) ──
  if (obj.safety_disclaimer) {
    html += `<p class="triage-disclaimer">${e(obj.safety_disclaimer)}</p>`;
  }

  html += `</div>`;
  return html;
}

/* ── Lightweight markdown → HTML renderer (fallback) ───── */

function renderMarkdown(text) {
  let html = escapeHtml(text);

  // Headings (### → h3, ## → h2, # → h1)
  html = html.replace(/^### (.+)$/gm, "<h3>$1</h3>");
  html = html.replace(/^## (.+)$/gm, "<h2>$1</h2>");
  html = html.replace(/^# (.+)$/gm, "<h1>$1</h1>");

  // Bold **text**
  html = html.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");

  // Horizontal rules
  html = html.replace(/^---$/gm, "<hr>");

  // Unordered list items
  html = html.replace(/^- (.+)$/gm, "<li>$1</li>");
  html = html.replace(/(<li>.*<\/li>\n?)+/g, match => `<ul>${match}</ul>`);

  // Paragraphs — double newlines
  html = html.replace(/\n{2,}/g, "</p><p>");
  html = `<p>${html}</p>`;

  // Clean up empty paragraphs around block elements
  html = html.replace(/<p>\s*(<h[1-3]>)/g, "$1");
  html = html.replace(/(<\/h[1-3]>)\s*<\/p>/g, "$1");
  html = html.replace(/<p>\s*(<ul>)/g, "$1");
  html = html.replace(/(<\/ul>)\s*<\/p>/g, "$1");
  html = html.replace(/<p>\s*(<hr>)\s*<\/p>/g, "$1");
  html = html.replace(/<p>\s*<\/p>/g, "");

  return html;
}

/* ── HTML escaping (security) ──────────────────────────── */

function escapeHtml(str) {
  const div = document.createElement("div");
  div.appendChild(document.createTextNode(str));
  return div.innerHTML;
}
