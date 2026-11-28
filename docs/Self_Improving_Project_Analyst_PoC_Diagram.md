# Self-Improving Project Analyst PoC

## Overview

A Proof of Concept based on recent Microsoft Foundry capabilities that combines:

1. Procedural Memory
2. Agentic Code Execution (Code Interpreter)
3. Long-Running Hosted Agents

### Goal

Build an AI Project Analyst that can:

- Analyze project artifacts (RAID logs, sprint metrics, budgets, status reports)
- Execute Python code to generate insights and visualizations
- Learn reporting standards and PMO preferences over time
- Continuously improve future report generation

---

## Priority Features

### 1. Procedural Memory (Highest Priority)
- Learns reporting standards and workflows.
- Stores successful execution patterns.
- Enables self-improving behavior.

### 2. Agentic Code Execution
- Executes Python code through Code Interpreter.
- Calculates KPIs and trends.
- Creates charts and executive insights.

### 3. Long-Running Hosted Agents
- Supports resilient execution.
- Persists state between steps.
- Enables longer and more complex workflows.

---

## Architecture Diagram

```mermaid
flowchart TD
    A[Self-Improving Project Analyst] --> B[Microsoft Foundry Agent]

    B --> C[Procedural Memory]
    B --> D[Code Interpreter]
    B --> E[Long-Running Agent Runtime]

    C --> C1[Learn PMO Standards]
    C --> C2[Learn Report Structure]
    C --> C3[Reuse Best Practices]

    D --> D1[Generate Python]
    D --> D2[Analyze Project Data]
    D --> D3[Create Charts & KPIs]

    E --> E1[Background Execution]
    E --> E2[State Persistence]
    E --> E3[Resilience & Recovery]

    C1 --> F[Executive Status Report]
    C2 --> F
    C3 --> F
    D1 --> F
    D2 --> F
    D3 --> F
    E1 --> F
    E2 --> F
    E3 --> F

    F --> G[RAG Status]
    F --> H[Risk Analysis]
    F --> I[Budget Health]
    F --> J[Schedule Metrics]
    F --> K[Recommendations]
```

---

## Demo Flow

### First Execution

- Upload RAID log, sprint metrics, budget report and status notes.
- Agent executes Python code.
- Agent creates metrics, charts and recommendations.
- User provides feedback on preferred report structure.

### Learning Phase

The agent stores procedural knowledge such as:

- Show RAG status first.
- Highlight blockers.
- Include recommendations.
- Keep executive summary concise.

### Future Executions

- New files are uploaded.
- Agent automatically follows the learned process.
- Produces improved output with minimal prompting.

---

## Elevator Pitch

This is not a chatbot.

It is a self-improving AI Project Analyst that executes code to analyze project data, learns how our PMO prefers reports to be generated, and continuously improves its outputs over time.




## Sources for the PoC

Procedural Memory
 Agents learn successful processes and improve future executions.
 Link: https://devblogs.microsoft.com/foundry/memory-build2026/

 Other source: https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-memory?tabs=conversational-agent
 

Agent Memory in Foundry Agent Service
 How agents learn from experience and reuse knowledge.
 Link: https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/agents-can-learn-with-memory-in-microsoft-foundry-agent-service/4535431

Long-Running Agent Resilience
 Persistent execution, recovery, and long-running workflows.
 Link: https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/long-running-agent-resilience

Hosted Agents at Ignite 2026
 Long-running execution, memory snapshots, and production-ready agents.
 Link: https://devblogs.microsoft.com/foundry/hosted-agents-foundry-agent-service-ignite-2026/

Code Interpreter for Foundry Agents
 Agents generate and execute Python for analysis, charts, and automation.
 Link: https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/code-interpreter

New Hosted Agents in Foundry Agent Service
 Agentic code execution, file handling, memory, and scalable compute.
 Link: https://devblogs.microsoft.com/foundry/introducing-the-new-hosted-agents-in-foundry-agent-service-secure-scalable-compute-built-for-agents/

Why these matter for the PoC
Procedural Memory → Self-improving behavior.
Long-Running Agents → Continuous execution and resilience.
Code Interpreter → Real analysis through code execution.
Sources
which of these are the most important for my PoC create a diagram that shows the relationship between them pls

For your PoC, I would focus on only 3 capabilities.

## Priority Ranking

🥇 Procedural Memory

Core differentiator of the "Self-Improving Project Analyst".
Shows the agent learning reporting standards and processes.
Without this, it's just another analyst agent.

🥈 Code Interpreter / Agentic Code Execution

Creates the "wow factor".
Agent performs actual calculations, creates charts, analyzes RAID logs and project metrics.
Demonstrates the agent doing work instead of answering questions.

🥉 Long-Running Hosted Agents

Makes the solution enterprise-grade.
Enables complex analyses, background execution, recovery and persistence.
Good capability to mention, even if the PoC only lightly demonstrates it.