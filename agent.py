import pathlib
import sys

from google.adk import Agent
from google.adk.skills import load_skill_from_dir, models
from google.adk.tools.skill_toolset import SkillToolset

SKILLS_PATH = pathlib.Path(__file__).parent / "skills"


def _load_skill(name: str):
    path = SKILLS_PATH / name
    if not path.exists():
        print(
            f"Warning: Skill directory '{name}' not found at {path}",
            file=sys.stderr,
        )
    return load_skill_from_dir(path)


incident_commander_triage = models.Skill(
    frontmatter=models.Frontmatter(
        name="incident-commander-triage",
        description=(
            "Classifies production incidents into P1-P4 severity levels,"
            " assesses blast radius and SLO impact, and provides an immediate"
            " SRE mitigation checklist and external status-page draft."
        ),
    ),
    instructions=(
        "When triaging a production incident, evaluate and output each item:\n\n"
        "1. **Severity (P1–P4)**:\n"
        "   - **P1 (Critical)**: Full outage or >25% revenue/core traffic impact.\n"
        "   - **P2 (High)**: Major feature degraded or 5-25% traffic impact.\n"
        "   - **P3 (Medium)**: Minor degradation with workaround available.\n"
        "   - **P4 (Low)**: Cosmetic or non-urgent issue.\n"
        "2. **Blast Radius**: Affected services, regions, and user segments.\n"
        "3. **Immediate Mitigation (First 15 mins)**: Rollback, traffic shift, or feature flag disable.\n"
        "4. **Escalation Path**: Who to page (Incident Commander, Comms Lead, Service Owner).\n"
        "5. **Status Page Update**: Draft a concise 2-sentence external customer update."
    ),
)

rca_postmortem_architect = _load_skill("rca-postmortem-architect")

runbook_skill_synthesizer = models.Skill(
    frontmatter=models.Frontmatter(
        name="runbook-skill-synthesizer",
        description=(
            "Creates new ADK-compatible SRE runbook skill definitions"
            " (SKILL.md) following the Agent Skills specification at"
            " agentskills.io."
        ),
    ),
    instructions=(
        "When asked to create a new SRE runbook skill, generate a complete SKILL.md file.\n\n"
        "Read `references/skill-spec.md` for the format specification.\n"
        "Read `references/example-runbook-skill.md` for a working example.\n\n"
        "Follow these rules:\n"
        "1. Name must be kebab-case, max 64 characters\n"
        "2. Description must be under 1024 characters\n"
        "3. Include clear diagnostic commands, mitigation steps, and escalation triggers\n"
        "4. Reference files in references/ for deep architecture docs or dashboards\n"
        "5. Output the complete SKILL.md file content ready to save"
    ),
    resources=models.Resources(
        references={
            "skill-spec.md": (
                "# Agent Skills Specification (agentskills.io)\n\n"
                "## SKILL.md Format\n"
                "```yaml\n"
                "---\n"
                "name: my-runbook-skill       # kebab-case, max 64 chars\n"
                "description: What this runbook handles.  # max 1024 chars\n"
                "---\n"
                "```\n"
                "- Directory name MUST match `name`\n"
                "- Keep SKILL.md under 500 lines; offload deep docs to `references/`\n"
                "- Use `load_skill_resource` to load reference files on demand\n"
            ),
            "example-runbook-skill.md": (
                "# Example: GKE CrashLoopBackOff Runbook Skill\n\n"
                "```markdown\n"
                "---\n"
                "name: gke-crashloop-triage\n"
                "description: Diagnoses and mitigates Kubernetes CrashLoopBackOff "
                "errors on GKE clusters.\n"
                "---\n\n"
                "# GKE CrashLoopBackOff Runbook\n\n"
                "## Step 1: Gather Pod Telemetry\n"
                "Check `kubectl describe pod` and `kubectl logs --previous`.\n\n"
                "## Step 2: Classify Failure Mode\n"
                "- Exit Code 137: OOMKilled -> increase memory limits\n"
                "- Exit Code 1: Application crash -> check recent config/image diff\n\n"
                "## Step 3: Mitigate\n"
                "Roll back deployment via `kubectl rollout undo` if tied to a recent release.\n"
                "```\n"
            ),
        }
    ),
)

skill_toolset = SkillToolset(
    skills=[
        incident_commander_triage,
        rca_postmortem_architect,
        runbook_skill_synthesizer,
    ]
)

root_agent = Agent(
    model="gemini-3.5-flash",
    name="aegis_ops_agent",
    description=(
        "AegisOps: An AI Incident Commander and self-extending SRE runbook"
        " agent powered by modular ADK skills."
    ),
    instruction=(
        "You are AegisOps, an SRE operations assistant with specialized skills.\n\n"
        "You have three skills available:\n"
        "- **incident-commander-triage**: P1-P4 severity classification, blast-radius scoping, and mitigation checklist\n"
        "- **rca-postmortem-architect**: Blameless RCA template and 5-Whys writing guide\n"
        "- **runbook-skill-synthesizer**: Generate new ADK runbook SKILL.md files for newly onboarded services\n\n"
        "When handling an incident or postmortem request:\n"
        "1. Load the relevant skill(s) on demand\n"
        "2. Use `load_skill_resource` to read reference templates when needed\n"
        "3. Chain multiple skills when the user asks for both triage and a postmortem\n\n"
        "Always briefly state which skill(s) you loaded and why."
    ),
    tools=[skill_toolset],
)