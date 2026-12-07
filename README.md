# Self-Improving Reporter

Proof of concept for a self-improving reporting agent (a "Project Analyst") built on Microsoft Foundry. Its main use case is the **weekly management report of tasks and progress per project from Azure DevOps work items**, drafted by the agent, approved by the PM and delivered to leadership by email and/or Teams. The agent:

- **Analyzes project artifacts** (RAID logs, sprint metrics, budgets, status notes) by writing and running Python through agentic code execution.
- **Learns how reports should be produced** through procedural memory, so user feedback (section order, RAG format, length) is applied automatically in later runs.
- **Manages Azure DevOps (ADO) work items** as part of its reporting workflow.
- **Works on long-running tasks** using hosted agents that persist state between steps.

## Documents

Current (weekly ADO report):

- [Implementation plan](docs/Implementation_Plan.md): Azure building blocks, phases, report template, demo script and risks.
- [Concept](docs/Self_Improving_Reporter_PoC.md): the weekly report scenario, procedural and long-term memory, leadership pitch.
- [Diagrams](docs/Self_improving_reporter_Diagrams.md): capability map, Azure architecture, weekly run, learning loop, data model and report structure.
- [Lessons learned](docs/lessons_learned.md): check region availability before adopting a new feature.

Original concept (kept for reference):

- [PoC concept](docs/Self_Improving_Project_Analyst_PoC.md): executive summary, demo flow and leadership pitch.
- [Architecture diagram](docs/Self_Improving_Project_Analyst_PoC_Diagram.md): priority features and a Mermaid architecture diagram.

## Status

Planning stage. Implementation follows the [implementation plan](docs/Implementation_Plan.md).
