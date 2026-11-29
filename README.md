# AegisOps: Modular AI Incident Commander & SRE Runbook Agent

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white)
![Google ADK](https://img.shields.io/badge/Google_ADK-2.13.0-4285F4?logo=googlecloud&logoColor=white)
![Vertex AI](https://img.shields.io/badge/Vertex_AI-Skills_Registry-34A853?logo=googlecloud&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

A production-oriented SRE operations agent built with **Google Agent Development Kit (ADK)** (`google-adk==2.13.0`) demonstrating **3-level progressive disclosure** through inline skills, file-based reference skills, self-extending meta-skills, and **Vertex AI Skills Registry** publishing.

## Architecture: Progressive Disclosure with ADK `SkillToolset`

Stuffing every runbook, severity matrix, and postmortem template into a single system prompt inflates token usage and degrades instruction following. AegisOps uses ADK's `SkillToolset` to keep baseline skill discovery to roughly **~100 tokens per skill**, loading full instructions and heavy templates strictly on demand:

```mermaid
flowchart TD
    U[User / On-Call SRE Prompt] --> A[AegisOps Agent<br/>gemini-3.5-flash]
    A --> ST[ADK SkillToolset]

    ST -->|L1: list_skills<br/>~100 tokens metadata| M{Select Relevant Skill}

    M -->|Active Outage| S1[incident-commander-triage<br/>Inline Skill - L2]
    M -->|RCA / Postmortem| S2[rca-postmortem-architect<br/>File-Based SKILL.md - L2]
    M -->|New Service Runbook| S3[runbook-skill-synthesizer<br/>Meta-Skill - L2]

    S2 -->|L3: load_skill_resource| R1[references/blameless-template.md]
    S3 -->|L3: load_skill_resource| R2[Embedded agentskills.io Spec & Example]

    S1 --> OUT[Structured Triage + Blameless RCA + New SKILL.md]
    R1 --> OUT
    R2 --> OUT

    S2 -.->|scripts/publish_skill.sh<br/>Zip + Base64 + REST POST| REG[(Vertex AI Skills Registry)]
```

| Level | Loaded When | Content |
| :--- | :--- | :--- |
| **L1: Metadata** | Always in context | Skill `name` and `description` (YAML frontmatter) |
| **L2: Instructions** | On demand (`load_skill`) | Step-by-step workflow inside `SKILL.md` or inline `models.Skill` |
| **L3: References** | On demand (`load_skill_resource`) | Heavy templates and specs under `references/` |

### Implemented Skills

1. **`incident-commander-triage` (Inline Skill)** — Deterministic P1–P4 severity classification, blast-radius scoping, 15-minute mitigation checklist, escalation path, and external status-page drafting.
2. **`rca-postmortem-architect` (File-Based Skill)** — Drafts blameless Root Cause Analysis (RCA) reports with 5-Whys analysis and `P0`–`P2` remediation tracking by loading `references/blameless-template.md` on demand.
3. **`runbook-skill-synthesizer` (Meta-Skill)** — Self-extending capability that reads embedded `agentskills.io` specifications (`skill-spec.md`, `example-runbook-skill.md`) and generates new, ADK-compliant `SKILL.md` runbooks for newly onboarded cloud services.

## Execution Proof

### 1. Multi-Skill Chaining & On-Demand L3 Template Loading
![Progressive Disclosure Trace](docs/images/01-progressive-disclosure-trace.png)

### 2. Structured P1 Incident Triage & Mitigation Output
![Incident Triage Output](docs/images/02-triage-and-rca-output.png)

### 3. Self-Extending Meta-Skill Synthesizing a Cloud Run Runbook
![Meta-Skill Runbook Synthesizer](docs/images/03-meta-skill-runbook-synthesizer.png)

### 4. Publishing to Vertex AI Skills Registry
![Skills Registry Publish](docs/images/04-skills-registry-publish.png)

## Repository Structure

```text
aegis-ops-adk-agent/
├── README.md
├── LICENSE
├── .gitignore
├── .env.example
├── requirements.txt
├── docs/
│   └── images/
│       ├── 01-progressive-disclosure-trace.png
│       ├── 02-triage-and-rca-output.png
│       ├── 03-meta-skill-runbook-synthesizer.png
│       └── 04-skills-registry-publish.png
├── scripts/
│   └── publish_skill.sh
└── aegis_ops_agent/
    ├── __init__.py
    ├── agent.py
    └── skills/
        └── rca-postmortem-architect/
            ├── SKILL.md
            └── references/
                └── blameless-template.md
```

## Prerequisites

* **Python:** 3.11+ (tested on Python 3.12 with `google-adk==2.13.0`)
* **Google Cloud Project:** Vertex AI / Agent Platform APIs enabled
* **CLI Tools:** `gcloud` CLI, `zip`, `curl`

## Step-by-Step Setup & Execution

### 1. Clone & Install Dependencies

```bash
git clone https://github.com/aishwariyakk/aegis-ops-adk-agent.git
cd aegis-ops-adk-agent

python3 -m venv .venv
source .venv/bin/activate  # On Windows PowerShell: .venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

### 2. Configure Environment Variables

Copy the template and set your Google Cloud Project ID:

```bash
cp .env.example aegis_ops_agent/.env
```

Ensure `aegis_ops_agent/.env` contains:

```env
GOOGLE_GENAI_USE_VERTEXAI=TRUE
GOOGLE_CLOUD_PROJECT=<your-gcp-project-id>
GOOGLE_CLOUD_LOCATION=global
```

### 3. Authenticate with Google Cloud

```bash
gcloud auth application-default login
gcloud config set project <your-gcp-project-id>
```

### 4. Verify Skill Directory Structure

Before launching, confirm the exact case-sensitive filenames exist:

```bash
ls -R aegis_ops_agent/skills
```

Expected output:
* `aegis_ops_agent/skills/rca-postmortem-architect/SKILL.md`
* `aegis_ops_agent/skills/rca-postmortem-architect/references/blameless-template.md`

### 5. Launch the ADK Dev UI

Run from the **parent directory** containing `aegis_ops_agent/`:

* **Local machine:**
  ```bash
  adk web --reload_agents
  ```
* **Google Cloud Shell:**
  ```bash
  adk web \
    --allow_origins "regex:https://.*\.cloudshell\.dev" \
    --reload_agents
  ```

Open `http://127.0.0.1:8000` in your browser and select **`aegis_ops_agent`** from the agent dropdown.

## Sample Prompts to Test

### Test 1: Multi-Skill Chaining + L3 Reference Loading
> `Our checkout API returned 503 errors for 18 minutes after a bad config push, affecting 35% of EU traffic. Triage the severity and draft a blameless postmortem.`

**Expected Behavior:** The Events panel should show `list_skills()` → `load_skill("incident-commander-triage")` → `load_skill("rca-postmortem-architect")` → `load_skill_resource` (`references/blameless-template.md`), followed by a P1 Triage Report and a full Blameless RCA with 5-Whys and `P0`–`P2` action items.

### Test 2: Self-Extending Meta-Skill (Start a New Session)
> `Create a new ADK SKILL.md runbook for diagnosing Cloud Run cold-start latency spikes.`

**Expected Behavior:** The agent loads `runbook-skill-synthesizer`, reads both embedded reference files (`skill-spec.md` and `example-runbook-skill.md`), and outputs a complete, spec-compliant `SKILL.md` file.

## Publishing Skills to Vertex AI Skills Registry

Package and publish any file-based skill directory to your project's private Skills Registry for cross-team reuse.

### Option A: Using the Helper Script

```bash
export PROJECT_ID="<your-gcp-project-id>"
export LOCATION="us-central1"

chmod +x scripts/publish_skill.sh
./scripts/publish_skill.sh \
  aegis_ops_agent/skills/rca-postmortem-architect \
  rca-postmortem-architect \
  "RCA Postmortem Architect" \
  "Drafts structured, blameless incident postmortems (RCAs) using standard SRE templates and 5-Whys analysis."
```

### Option B: Manual Commands

```bash
zip -r rca-skill.zip aegis_ops_agent/skills/rca-postmortem-architect/
ZIP_BASE64=$(base64 -i rca-skill.zip | tr -d '\n')

curl -X POST \
  -H "Authorization: Bearer $(gcloud auth application-default print-access-token)" \
  -H "Content-Type: application/json" \
  -d "{
    \"displayName\": \"RCA Postmortem Architect\",
    \"description\": \"Drafts structured, blameless incident postmortems (RCAs) using standard SRE templates and 5-Whys analysis.\",
    \"zippedFilesystem\": \"$ZIP_BASE64\"
  }" \
  "https://us-central1-aiplatform.googleapis.com/v1beta1/projects/<your-gcp-project-id>/locations/us-central1/skills?skillId=rca-postmortem-architect"
```

### Verify Published Skills

```bash
curl -X GET \
  -H "Authorization: Bearer $(gcloud auth application-default print-access-token)" \
  "https://us-central1-aiplatform.googleapis.com/v1beta1/projects/<your-gcp-project-id>/locations/us-central1/skills"
```

## Troubleshooting & Common Gotchas

| Issue | Cause | Fix |
| :--- | :--- | :--- |
| `FileNotFoundError: SKILL.md not found` | Filename is lowercase (`skill.md`) or saved outside `skills/<skill-name>/`. | Ensure the file is named `SKILL.md` (uppercase) inside `aegis_ops_agent/skills/rca-postmortem-architect/`. |
| Agent shows `#1` in Dev UI with no response | Runtime exception during agent import or missing `.env` config. | Check the terminal running `adk web` for the traceback; verify `aegis_ops_agent/.env` has `GOOGLE_GENAI_USE_VERTEXAI=TRUE` and `GOOGLE_CLOUD_LOCATION=global`. |
| `NameError: name 'skill_toolset' is not defined` | `root_agent` was defined before `skill_toolset` or individual skills in `agent.py`. | Always define skills first → then `skill_toolset` → then `root_agent`. |
| Duplicate files inside uploaded skill zip | Extra copy of `blameless-template.md` left in the skill root folder. | Keep only `SKILL.md` in the skill root and all reference docs strictly inside `references/`. |
| ADK API mismatch on fresh install | Newer `google-adk` release changed skill imports. | Pin `google-adk==2.13.0` via `requirements.txt`. |

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.