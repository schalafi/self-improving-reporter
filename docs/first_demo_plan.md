# First Demo Plan: Procedural Memory

> Scope approved by Alan on 2026-11-30. First build step of the Self-Improving Reporter PoC.
>
> **Update 2026-12-01:** the demo now uses **Microsoft Foundry Memory** (procedural memory, preview) instead of our own `procedures.json` store, so the demo shows Microsoft's implementation. Items 3 to 6 below are replaced by: a Foundry memory store with procedural memory on, `FoundryMemoryProvider` from Agent Framework (automatic learn and recall), and a review step that lists and optionally deletes what Foundry learned. See `demo/README.md`.
> See also: [Implementation Plan](Implementation_Plan.md) · [Concept](Self_Improving_Reporter_PoC.md)

## Goal

A small, readable demo to show the code to an audience in a brief meeting. It highlights one loop:

**The PM's feedback becomes a stored rule, and next week's report follows that rule without being asked.**

Not a lot of structure, no complicated system.

## Course alignment (Microsoft Learn AI-103T00)

From the learning path "Develop AI agents on Azure":

| Course module | Used for |
|---------------|----------|
| Develop AI agents with Microsoft Foundry and Visual Studio Code | Create the Foundry project, deploy a model, define the Reporter agent |
| Integrate custom tools into your agent | The data and memory tools |
| Develop an AI agent with Microsoft Agent Framework | Python SDK to connect to Foundry and register the tools |

The path has no module on Code Interpreter or memory, so the memory design follows our PoC docs.

## Items to implement

1. **Sample data:** a small JSON file of ADO work items for the 3 demo projects (Customer Portal, Data Platform Migration, Mobile App v2) over 2 weeks. It stands in for ADO, so the demo has no live dependencies.
2. **Reporter agent:** one Foundry agent whose base instructions hold the report template from the implementation plan.
3. **Procedure store:** a local `procedures.json` file, opened on screen during the demo. Each rule has:
   - `rule` text
   - `scope` (all projects or one project)
   - `version`
   - `active` flag
   - `source_feedback` (the feedback that created it)
4. **Two custom tools:**
   - `get_work_items(project, week)` reads the sample data.
   - `propose_procedure(rule, scope, feedback)` turns the PM's feedback into a candidate rule.
5. **Recall at startup:** before each run, the code loads the active procedures and adds them to the agent's instructions. This is the core of how procedural memory works (about 10 lines to highlight).
6. **Human confirmation:** a yes/no prompt before any proposed rule is saved, so one-off comments don't become permanent rules.
7. **`demo.py`:** a single script that:
   1. Runs week 1 and prints the draft report.
   2. Takes PM feedback (for example "risks before progress, order projects by risk, max 5 bullets").
   3. Shows the proposed rules, asks for confirmation and saves them.
   4. Runs week 2 and prints the new draft next to the first one.

## Decisions

- **New Foundry project** dedicated to this demo (separate from the existing one).
- **Local JSON store** for procedures for now, instead of the Foundry memory preview. It keeps the demo transparent and unblocked, and can be swapped for Cosmos DB later without changing the loop.
- **Next after this demo:** create one or more simulated projects to show realistic usage.

## Out of scope for this step

Code Interpreter, live ADO / MCP, Cosmos DB, Teams / Logic Apps, the weekly timer and long-running runs. They come in later steps.

## Prerequisites

- Azure subscription with a new Foundry resource and project, and a deployed chat model (for example `gpt-4.1-mini`).
- Python 3.10+, Azure CLI (`az login`), VS Code with the Foundry extension.
- Values for the demo: the Foundry **project endpoint** and the **model deployment name**.

## Proposed files

```
demo/
  demo.py              The demo script (week 1 -> feedback -> week 2)
  agent.py             Agent creation and base instructions
  memory.py            Procedure store: load, save (versioned), recall
  tools.py             list_projects, get_work_items, propose_procedure
  data/work_items.json Sample ADO data, 3 projects x 2 weeks
  procedures.json      Procedure store (starts empty)
  .env.example         Project endpoint and deployment name
  README.md            How to run, and how the memory works
  requirements.txt
```
