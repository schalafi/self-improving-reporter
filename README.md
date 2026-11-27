# Self-Improving Reporter

Proof of concept for a self-improving reporting agent (a "Project Analyst") built on Microsoft Foundry. The agent:

- **Analyzes project artifacts** (RAID logs, sprint metrics, budgets, status notes) by writing and running Python through agentic code execution.
- **Learns how reports should be produced** through procedural memory, so user feedback (section order, RAG format, length) is applied automatically in later runs.
- **Manages Azure DevOps (ADO) work items** as part of its reporting workflow.
- **Works on long-running tasks** using hosted agents that persist state between steps.

## Documents

- [PoC concept](docs/Self_Improving_Project_Analyst_PoC.md): executive summary, demo flow and leadership pitch.
- [Architecture diagram](docs/Self_Improving_Project_Analyst_PoC_Diagram.md): priority features and a Mermaid architecture diagram.

## Status

Early concept stage. Implementation has not started yet.
