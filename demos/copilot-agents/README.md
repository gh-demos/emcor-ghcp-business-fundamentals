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

Use Severity to size impact and Priority to decide response order.

### Severity levels
- Low: minor annoyance with an easy workaround
- Medium: meaningful user impact, but a workaround exists
- High: blocks a key workflow or risks data loss

### Priority levels
- P0: active outage, ongoing data loss, or live security incident; act now
- P1: major customer impact in a core workflow; work next
- P2: standard bug or degraded experience; handle in normal sprint work
- P3: minor issue, edge case, or polish item; take after higher priorities

### Default Severity to Priority
| Severity | Default Priority |
| --- | --- |
| High | P1 |
| Medium | P2 |
| Low | P3 |

Only escalate to P0 when the issue is active now and delay materially increases impact.

### How to triage in 60 seconds
1. Confirm severity from impact and workaround availability
2. Assign the default priority from the table above
3. Raise to P0 only for an active outage, data loss, or live security incident
4. Add the owner or next team and one sentence on why

### Current rules
- Triage happens daily
- Highest priority should be addressed first (P0/P1 ahead of P2/P3)
- Every ticket gets both a Severity and a Priority
