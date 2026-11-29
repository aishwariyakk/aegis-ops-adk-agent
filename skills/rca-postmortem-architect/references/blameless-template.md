# Blameless Incident Postmortem (RCA) Template

## 1. Executive Summary
- **Incident Title:**
- **Severity:** (P1 / P2 / P3 / P4)
- **Duration:** (Start UTC – End UTC, Total Minutes)
- **Customer & SLO Impact:** (% of traffic/users affected, error budget burn)

## 2. Root Cause & 5-Whys Analysis
- **Trigger:** What immediate event initiated the incident?
- **Root Cause:** What underlying systemic gap allowed the trigger to cause user impact?
- **5-Whys Chain:**
  1. Why?
  2. Why?
  3. Why?
  4. Why?
  5. Why?

## 3. Detection & Resolution Timeline
| Time (UTC) | Event |
| :--- | :--- |
| `T+0m` | Trigger occurred |
| `T+?m` | Alert fired / Incident detected |
| `T+?m` | Mitigation applied & service recovered |

## 4. What Went Well vs. What Can Improve
- **Went Well:** (e.g., fast rollback, clear comms)
- **Needs Improvement:** (e.g., missing canary gate, alert fatigue)

## 5. Remediation Action Items
| Priority | Type | Action | Owner Role |
| :--- | :--- | :--- | :--- |
| P0 | Prevent | | |
| P1 | Detect | | |
| P2 | Mitigate | | |
