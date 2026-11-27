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
