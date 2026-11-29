---
name: rca-postmortem-architect
description: Drafts structured, blameless incident postmortems (RCAs) using standard SRE templates and 5-Whys analysis. Load when asked to write a postmortem, RCA, or incident report.
---

# RCA Postmortem Architect Instructions

When asked to draft an incident postmortem or Root Cause Analysis (RCA):

## Step 1: Load the Template
Use `load_skill_resource` to read `references/blameless-template.md`.

## Step 2: Enforce Blameless Tone
- Focus on systems, processes, and tooling—never blame individuals or teams.
- Replace phrases like "Engineer X forgot to..." with "The deployment pipeline lacked an automated check for..."

## Step 3: Populate Every Section
Fill in the template using the incident details provided by the user, including a concise 5-Whys breakdown. If specific timestamps or metrics are missing, insert clear `[TBD: ...]` placeholders rather than inventing numbers.

## Step 4: Action Items
Every action item must specify a **Priority** (`P0`–`P2`), **Type** (`Prevent`, `Detect`, or `Mitigate`), **Action**, and **Owner Role** (e.g., Platform SRE, Checkout Team).
