# Copilot Agents Demo

Use the following 3 files to setup your Copilot Agents demo. 
Paste the ISSUE.md file into a new issue in that repository. 

## What this demo shows
- Assign an issue to Copilot to start an agent task
- Monitor progress in AgentHQ
- Re-steer mid-session with a new requirement
- Review the resulting PR like a teammate’s work

## Demo files
- `ISSUE.md` contains the exact issue text to copy/paste into GitHub
- `STEER.md` contains the mid-session requirement change to paste while the agent is working

## Quick demo steps
1. Create a new GitHub Issue by copying the Title and Body from `ISSUE.md`
2. Assign the issue to Copilot to start the agent task
3. Open AgentHQ to monitor progress
4. Paste `STEER.md` into the agent session to re-steer the work
5. Review the PR diff for clarity, completeness, and constraints.
6. Verify the PR edited the README.md file by adding priority levels plus the steered examples. 

---

## Ticket Triage Policy (Current)

We currently triage support tickets using Severity only.

### Severity levels
- Low means minor annoyance with an easy workaround
- Medium means a meaningful user impact but workarounds exist
- High means blocks key workflows or causes data loss

### Priority levels
- P0 means active outage, ongoing data loss, or a critical security issue that needs immediate action
- P1 means a major customer-impacting problem in a core workflow that should be worked next
- P2 means a standard bug or degraded experience that should be handled in normal sprint work
- P3 means a minor issue, edge case, or polish item that can wait behind higher priorities

### Default Severity to Priority
| Severity | Default Priority |
| --- | --- |
| High | P1 |
| Medium | P2 |
| Low | P3 |

Escalate to P0 only when the issue is actively happening now and every hour of delay materially increases impact.

### How to triage in 60 seconds
1. Confirm the severity based on customer impact and whether a workaround exists
2. Assign the default priority from the table above
3. Raise to P0 if there is an active outage, active data loss, or a live security incident
4. Add the owner or next team and leave one sentence explaining the priority choice

### Current rules
- Triage happens daily
- High severity should be addressed first
- Every ticket gets both a Severity and a Priority
