# Implementation Plan: Self-Improving Reporter PoC

## Goal

Build a quick Azure proof of concept in which an agent produces the **weekly management report of tasks and progress per project from Azure DevOps (ADO) work items**. Today the PM writes this report by hand.

The PoC must visibly demonstrate three capabilities:

| Capability | How the PoC shows it |
|------------|----------------------|
| **Code execution** | The agent writes and runs Python (Code Interpreter) to compute sprint metrics, week-over-week deltas and charts from raw ADO data. |
| **Procedural memory** | The PM's corrections ("risks first", "max 5 bullets", "Amber below 60%") are stored as procedures and applied automatically the next week. |
| **Long-term memory / long-running work** | Weekly ADO snapshots and report history persist across runs. The weekly job runs in the background and waits for PM approval before it sends anything. |

**Audience:** leadership above project management.
**Approval:** the PM approves every report before it is sent.
**Delivery:** email and/or Microsoft Teams.

Out of scope for the PoC: production hardening, multi-tenant setup, ADO write-back (listed as a stretch goal), and real client data.

---

## Azure Building Blocks

| Need | Azure service | Notes |
|------|---------------|-------|
| Agent and reasoning | Microsoft Foundry Agent Service | One "Reporter" agent with tools. |
| Code execution | Foundry Code Interpreter tool | Runs pandas/matplotlib on the ADO extract. |
| Procedural memory | Foundry agent memory (if available in the tenant) **or** a versioned `procedures` collection in Azure Cosmos DB | The fallback keeps the PoC unblocked if the memory preview is not enabled. |
| Long-term memory | Azure Cosmos DB (report history, procedure versions) + Blob Storage (weekly ADO snapshots, charts, report files) | Lets the agent compare week N with week N-1. |
| Long-running / scheduled run | Foundry hosted agent, triggered weekly by an Azure Functions timer (or a Logic App recurrence) | Persists run state so it can pause for approval and resume. |
| ADO access | Azure DevOps MCP server (local, `@azure-devops/mcp`) or ADO REST API (WIQL + work item batch + updates) | Read-only for the PoC. |
| Approval + delivery | Logic Apps (Outlook connector for email, Teams connector for an Adaptive Card with Approve / Request changes) | No custom UI needed. |
| Secrets | Azure Key Vault | ADO PAT, connection strings. |
| Observability | Application Insights / Foundry tracing | Shows each tool call during the demo. |

> The hosted Foundry ADO MCP endpoint requires an Entra-backed ADO organization. With a personal (MSA) organization, use the local MCP server or the REST API.

---

## Phases

Estimated at about four weeks for one developer. Each phase ends with something demonstrable.

### Phase 0: Environment and sample data (week 1)

- Create a free Azure DevOps organization (the first 5 Basic users are free, and leaders can be free Stakeholders). Prefer an Entra-backed org.
- Create **3 demo projects** on the **Agile** process with **2-week sprints**, for example:
  - *Customer Portal* (on track, Green)
  - *Data Platform Migration* (slipping, Amber)
  - *Mobile App v2* (critical blocker, Red)
- Write `scripts/seed_ado.py`, which uses the REST API to create Epics → Features → User Stories → Tasks/Bugs, assign owners, set story points and target dates, and **replay 4-6 weeks of state changes**, including blockers (tag `Blocked`), reopened bugs and scope added mid-sprint.
  - The Azure DevOps Demo Generator is discontinued and its templates are static, so a seed script gives us realistic, repeatable history.
- Provision a Foundry project, Cosmos DB, a Storage account, Key Vault and App Insights (Bicep or `az` CLI script in `infra/`).

**Exit:** ADO has 3 projects with history; Azure resources are deployed.

### Phase 1: ADO extract and long-term snapshots (week 1-2)

- `ado_client` module: WIQL query per project for the reporting window, batch fetch of fields, the updates/revisions API for state transitions, and current iteration dates.
- Normalize into a flat table (`work_items.parquet`): id, type, title, state, previous state, assignee, iteration, story points, tags, target date, parent, changed date.
- Save a **weekly snapshot** to Blob (`snapshots/{project}/{yyyy-ww}.parquet`) and a run record to Cosmos.

**Exit:** a re-runnable extract that produces this week's snapshot and loads last week's.

### Phase 2: Analysis via code execution (week 2)

- The agent receives the snapshot files and **writes its own Python** in Code Interpreter to compute:
  - Throughput (items moved to Done/Closed this week)
  - Sprint completion (completed ÷ committed points)
  - Week-over-week deltas (from the previous snapshot)
  - Aging and overdue items; blockers with owner and age
  - A default RAG per project (rules in the [report template](#report-template))
  - Charts: burndown / throughput per project, aging items
- Keep the generated code in the run record so the demo can show it.

**Exit:** metrics and charts produced by the agent, not by hard-coded scripts.

### Phase 3: Report generation (week 2-3)

- The agent drafts the report in the [report template](#report-template) as Markdown → HTML (email body) + an Adaptive Card summary (Teams). Word/PDF export is optional.
- Instructions: write for leadership, keep it to one page, and every RAG must have a one-line reason.

**Exit:** a complete draft report for the three projects.

### Phase 4: Approval loop and procedural memory (week 3)

- A Logic App posts the draft to the PM in Teams (Adaptive Card: **Approve**, **Request changes** with a comment box) and/or emails it.
- **Request changes:** the agent applies the feedback, then **extracts reusable procedures** from it (for example "Show projects ordered by risk") and asks the PM to confirm whether to save each one as a procedure.
- Confirmed procedures are stored with a version, scope (global or per project) and source feedback. They are loaded into the agent's context at the start of every run.
- **Approve:** the Logic App sends the report to the leadership distribution list (email) and/or the leadership Teams channel.
- Metric for the demo: **PM edits per report** should drop from week 1 to week 2.

**Exit:** feedback in week N changes the report in week N+1 without new prompting.

### Phase 5: Weekly automation as a long-running run (week 4)

- An Azure Functions timer (for example Friday 08:00) starts the hosted agent run.
- The run steps (extract → analyze → draft → wait for approval → deliver → learn) are checkpointed, so the run survives restarts and can wait hours for the PM.
- Retries with backoff on ADO and Graph calls, plus a reminder to the PM if there is no answer after N hours.

**Exit:** a hands-off weekly draft that waits for approval.

### Stretch: ADO management

- After approval, the agent comments on stale blockers, tags overdue items, or creates follow-up tasks (with PM confirmation).

---

## Report Template

Based on common executive status report templates (Smartsheet, MIT, Asana, TeamGantt). This is the starting point, and procedural memory refines it.

1. **Portfolio overview:** a table with one row per project: RAG, a one-line reason, sprint completion %, and the trend arrow versus last week.
2. **Executive summary:** at most 5 bullets covering wins, risks and decisions needed.
3. **Per project**
   - Completed this week (count + notable items)
   - Planned vs completed for the sprint, and the trend
   - Blockers and overdue items (owner, age)
   - Next week's focus / upcoming milestones
4. **Asks for leadership:** decisions, escalations, resources.
5. **Appendix:** charts and links to the ADO queries.

Default RAG rules (the PM can change them through feedback):

| Status | Rule |
|--------|------|
| Green | Sprint completion on pace and no blocker older than 2 days |
| Amber | Completion < 70% at mid-sprint, **or** a blocker older than 2 days, **or** an overdue Feature |
| Red | A milestone/Epic target date at risk, **or** a priority-1 blocker |

---

## Demo Script (about 10 minutes)

1. **Week 1 run:** show ADO projects → the agent extracts the data → show the Python it wrote and the charts → the draft report arrives in Teams.
2. **PM feedback:** "Put risks before progress, order projects by risk, max 5 bullets, treat `Waiting on Client` as blocked." The agent proposes 4 procedures and the PM confirms them.
3. **Advance the data:** run the seed script for one more week of history.
4. **Week 2 run:** the report follows the new structure with no prompting, includes week-over-week deltas from the stored snapshot, and needs fewer edits. Approve → it is delivered by email/Teams.
5. Show the stored procedures and their versions, plus the run trace in App Insights.

---

## Repository Layout (proposed)

```
infra/                 Bicep / az CLI for Azure resources
scripts/seed_ado.py    Creates demo ADO projects and replays history
src/ado_client/        WIQL + work item + updates extraction
src/agent/             Foundry agent definition, instructions, tools
src/memory/            Procedure store (Foundry memory or Cosmos fallback)
src/workflow/          Weekly orchestration (Functions timer + checkpoints)
logicapps/             Approval card and email/Teams delivery
docs/                  Concept, diagrams and this plan
```

---

## Risks and Mitigations

| Risk | Mitigation |
|------|------------|
| The Foundry memory or hosted agents preview is not enabled in the tenant | Cosmos DB procedure store and a Functions-based orchestrator as fallbacks |
| The ADO org is not Entra-backed | Local MCP server or the REST API with a PAT |
| Synthetic data looks unrealistic | The seed script models real patterns (slips, blockers, scope creep), reviewed by the PM |
| Bad procedures are learned from one-off feedback | The PM confirms each procedure; procedures are versioned and can be rolled back |
| Teams/email permissions in the tenant | Start with email to the PM only; add the Teams card when permissions are granted |

---

## Open Items

- Choose email, Teams, or both for leadership delivery (the PoC can support both).
- Confirm whether the PoC runs in a company Azure/Entra tenant or a personal subscription.
- Pick the reporting day/time and the reporting window (default: the 7 days up to the run, drafted Friday morning).
