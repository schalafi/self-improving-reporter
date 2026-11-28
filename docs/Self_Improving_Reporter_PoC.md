# Self-Improving Reporter

> Reworked version of [Self_Improving_Project_Analyst_PoC.md](Self_Improving_Project_Analyst_PoC.md), focused on the weekly management report from Azure DevOps. The original is kept unchanged for reference.
> See also: [Implementation Plan](Implementation_Plan.md) · [Diagrams](Self_improving_reporter_Diagrams.md)

## Executive Summary

Every week the PM compiles a management report on the tasks and progress of each project from Azure DevOps (ADO). It is manual, repetitive, and the format drifts depending on who writes it.

This PoC replaces that manual effort with an Azure agent that:

1. **Executes code** to analyze ADO work items and compute progress, risk and trends.
2. **Learns the process** through procedural memory, so the PM's corrections are applied automatically the following week.
3. **Remembers across weeks** (long-term memory) and **runs as a long-running job** that drafts the report, waits for the PM's approval, then delivers it to leadership by email and/or Teams.

It is meant as a quick PoC to show these three capabilities working together on Azure.

---

## Concept

Every Friday morning the agent:

- Pulls this week's work items for each project from ADO (states, owners, sprints, story points, blockers, target dates, history).
- Compares them with last week's stored snapshot.
- Writes and runs Python to compute the metrics and charts.
- Drafts a one-page report for **leadership above project management**.
- Sends the draft to the **PM for approval** in Teams or email.
- After approval, delivers it to leadership.

The PM only reviews and corrects. Each correction makes next week's draft better.

---

## Week 1: First Execution

### Step 1: Pull and analyze ADO data (code execution)

The agent writes and executes Python to calculate, per project:

- Items completed this week (throughput)
- Sprint completion: completed vs committed story points
- Week-over-week change
- Blockers and overdue items, with owner and age
- A RAG status with a one-line reason
- Charts: burndown / throughput, aging items

Example output:

- Customer Portal: **Green**, 82% of sprint done, 14 items closed (+4 WoW)
- Data Platform Migration: **Amber**, 55% at mid-sprint, 2 blockers older than 3 days
- Mobile App v2: **Red**, release Epic at risk, P1 blocker waiting on vendor

### Step 2: Draft the report

- Portfolio overview table (RAG per project)
- Executive summary (5 bullets max)
- Per-project progress, blockers and next week's focus
- Asks for leadership
- Charts appendix

### Step 3: PM review

The draft goes to the PM in Teams/email with **Approve** or **Request changes**.

---

## PM Feedback

The PM requests changes such as:

- Put risks before progress
- Order projects by risk, worst first
- Treat items tagged `Waiting on Client` as blocked
- Mark Amber when sprint completion is below 60% at mid-sprint
- Name an owner for every blocker

---

## Procedural Memory

The agent does not memorize the numbers, which it re-reads from ADO each week. It remembers **how the report should be built**.

Procedures stored after confirmation by the PM:

1. Show the portfolio RAG table first, ordered by risk.
2. Present risks and blockers before progress.
3. Treat `Waiting on Client` as a blocker.
4. Amber threshold: under 60% completion at mid-sprint.
5. Every blocker names an owner. Keep the summary to 5 bullets.

Each procedure is versioned, scoped (all projects or one project) and linked to the feedback that created it, so it can be reviewed or rolled back.

---

## Long-Term Memory

Separate from procedures, the agent keeps:

- **Weekly ADO snapshots:** enable "+4 vs last week" and trend arrows.
- **Report history:** what was reported and approved each week, so recurring blockers can be called out ("blocked for 3 weeks").
- **Run state:** the weekly job can pause for hours waiting on the PM, then resume.

---

## Week 2 and Beyond

- The weekly run starts on schedule.
- The agent loads the learned procedures and last week's snapshot.
- It produces a report that already follows the PM's preferences.
- The PM approves with few or no edits, and the report goes to leadership.

**Success measure:** the number of PM edits per report drops week over week.

---

## What This Demonstrates

| Capability | Azure technology |
|------------|------------------|
| Reasoning and orchestration | Microsoft Foundry Agent Service |
| Data analysis | Code Interpreter (agentic code execution) |
| Continuous improvement | Procedural memory (Foundry memory or a Cosmos DB procedure store) |
| Week-over-week context | Long-term memory (Cosmos DB + Blob snapshots) |
| Background, resumable work | Long-running hosted agent + Functions timer |
| Work item data | Azure DevOps MCP server / REST API |
| Approval and delivery | Logic Apps → Teams Adaptive Card and Outlook email |

---

## Why This PoC Is Interesting

Most AI demos are: Document → Search → Answer.

This PoC is: **ADO data → Agent → Code Execution → Report → PM Feedback → Learned Procedure → Better Report Next Week**.

It solves a real recurring task (the weekly management report) while showcasing Microsoft's direction on agents that do work, learn from experience and run unattended.

---

## Elevator Pitch

"Every Friday the agent reads our ADO boards, does the analysis in code, and drafts the leadership report the way our PM likes it. The PM approves it in Teams, and every correction makes next week's report better."

---

# Brief Description for Leadership

I would like to present a short Azure PoC that automates the weekly project management report.

The agent reads Azure DevOps work items for each project, analyzes progress and risk by executing code, and drafts a one-page report for leadership. The PM approves it before it is sent by email or Teams. Through procedural memory the agent learns the PM's reporting preferences, and through long-term memory it tracks trends week over week, so the report improves with each cycle and the PM's manual effort shrinks.
