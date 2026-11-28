# Self-Improving Reporter: Diagrams

> Reworked version of [Self_Improving_Project_Analyst_PoC_Diagram.md](Self_Improving_Project_Analyst_PoC_Diagram.md), focused on the weekly management report from Azure DevOps. The original is kept unchanged.
> See also: [Concept](Self_Improving_Reporter_PoC.md) · [Implementation Plan](Implementation_Plan.md)

## Priority Features

1. **Procedural memory** (highest priority): learns how the PM wants the report built and applies it every week.
2. **Agentic code execution:** Python in Code Interpreter computes metrics, deltas and charts from ADO data.
3. **Long-term memory and long-running work:** weekly snapshots and report history, plus a resumable weekly run that waits for PM approval.
4. **Azure DevOps integration:** reads work items, history and sprints per project (write-back is a stretch goal).

---

## 1. Capability Map

```mermaid
flowchart TD
    A[Self-Improving Reporter] --> B[Microsoft Foundry Agent]

    B --> C[Procedural Memory]
    B --> D[Code Interpreter]
    B --> E[Long-Running Agent Runtime]
    B --> L[Azure DevOps]
    B --> LT[Long-Term Memory]

    C --> C1[Report structure and order]
    C --> C2[RAG thresholds and rules]
    C --> C3[What leadership cares about]

    D --> D1[Generate Python]
    D --> D2[Compute sprint metrics and deltas]
    D --> D3[Create charts]

    E --> E1[Weekly scheduled run]
    E --> E2[Checkpointed state]
    E --> E3[Wait for PM approval]

    L --> L1[Work items and history]
    L --> L2[Sprints and capacity]

    LT --> LT1[Weekly ADO snapshots]
    LT --> LT2[Report history]

    C1 --> F[Weekly Management Report]
    C2 --> F
    C3 --> F
    D2 --> F
    D3 --> F
    L1 --> F
    L2 --> F
    LT1 --> F

    F --> G[Portfolio RAG overview]
    F --> H[Executive summary]
    F --> I[Progress per project]
    F --> J[Blockers and overdue items]
    F --> K[Asks for leadership]
```

---

## 2. Azure Architecture

```mermaid
flowchart LR
    subgraph ADO[Azure DevOps]
        P1[Customer Portal]
        P2[Data Platform Migration]
        P3[Mobile App v2]
    end

    subgraph Azure[Azure subscription]
        T[Functions timer<br/>weekly trigger]
        subgraph Foundry[Microsoft Foundry]
            AG[Reporter agent<br/>hosted, long-running]
            CI[Code Interpreter]
            MEM[Agent memory<br/>procedures]
        end
        MCP[ADO MCP server<br/>or REST client]
        COS[(Cosmos DB<br/>procedures, report history,<br/>run state)]
        BLOB[(Blob Storage<br/>snapshots, charts, reports)]
        KV[Key Vault]
        LA[Logic Apps<br/>approval and delivery]
        AI[App Insights<br/>tracing]
    end

    subgraph People
        PM[PM]
        LEAD[Leadership]
    end

    T --> AG
    AG --> MCP --> ADO
    AG --> CI
    AG <--> MEM
    AG <--> COS
    AG <--> BLOB
    MCP -. PAT .-> KV
    AG --> LA
    LA -- Teams card / email --> PM
    PM -- Approve or changes --> LA
    LA -- feedback --> AG
    LA -- approved report --> LEAD
    AG -.-> AI
```

If the Foundry memory preview is not available, procedures are stored in Cosmos DB and loaded into the agent's instructions at the start of each run.

---

## 3. Weekly Run

```mermaid
sequenceDiagram
    autonumber
    participant T as Weekly trigger
    participant A as Reporter agent
    participant M as Procedural memory
    participant S as Long-term memory
    participant ADO as Azure DevOps
    participant C as Code Interpreter
    participant LA as Logic Apps
    participant PM as PM
    participant L as Leadership

    T->>A: Start run (Friday morning)
    A->>M: Load confirmed procedures
    A->>S: Load last week's snapshot and report
    A->>ADO: Query work items, updates, sprints per project
    A->>S: Save this week's snapshot
    A->>C: Python: metrics, deltas, RAG, charts
    C-->>A: Results and charts
    A->>A: Draft report following procedures
    A->>LA: Draft for approval
    LA->>PM: Teams card / email (Approve, Request changes)
    alt Request changes
        PM->>LA: Feedback
        LA->>A: Feedback
        A->>A: Revise draft, propose new procedures
        A->>PM: Confirm procedures?
        PM-->>A: Confirmed
        A->>M: Save versioned procedures
        A->>LA: Revised draft
        LA->>PM: Approve?
    end
    PM->>LA: Approve
    LA->>L: Deliver report (email and/or Teams)
    A->>S: Store approved report and run record
```

---

## 4. Learning Loop (Procedural Memory)

```mermaid
flowchart LR
    D[Draft report<br/>week N] --> R[PM review]
    R -- Approve --> SEND[Send to leadership]
    R -- Request changes --> FB[Feedback]
    FB --> EX[Agent extracts<br/>reusable rules]
    EX --> CONF{PM confirms?}
    CONF -- Yes --> PROC[(Versioned procedures<br/>global or per project)]
    CONF -- No, one-off --> REV[Apply to this report only]
    PROC --> NEXT[Draft report<br/>week N+1]
    REV --> R
    PROC --> R
```

---

## 5. Data Model

```mermaid
erDiagram
    PROJECT ||--o{ WORK_ITEM : contains
    PROJECT ||--o{ SNAPSHOT : "captured weekly"
    WORK_ITEM ||--o{ STATE_CHANGE : has
    SNAPSHOT ||--|| REPORT : feeds
    REPORT ||--o{ FEEDBACK : receives
    FEEDBACK ||--o{ PROCEDURE : creates
    PROCEDURE }o--o{ REPORT : "applied to"

    WORK_ITEM {
        int id
        string type
        string title
        string state
        string assigned_to
        string iteration
        float story_points
        string tags
        date target_date
        int parent_id
    }
    STATE_CHANGE {
        int work_item_id
        string from_state
        string to_state
        datetime changed_at
    }
    SNAPSHOT {
        string project
        string week
        string blob_path
    }
    REPORT {
        string week
        string status
        string approved_by
        int pm_edit_count
    }
    FEEDBACK {
        string text
        datetime given_at
    }
    PROCEDURE {
        string rule
        string scope
        int version
        bool active
    }
```

---

## 6. Report Structure

```mermaid
flowchart TD
    R[Weekly Management Report] --> O[1. Portfolio overview<br/>RAG, reason, completion %, trend]
    R --> E[2. Executive summary<br/>max 5 bullets]
    R --> P[3. Per project]
    R --> A[4. Asks for leadership]
    R --> X[5. Appendix<br/>charts, ADO query links]
    P --> P1[Completed this week]
    P --> P2[Planned vs completed]
    P --> P3[Blockers and overdue, owner and age]
    P --> P4[Next week focus]
```

---

## Elevator Pitch

This is not a chatbot. It is a reporter that reads Azure DevOps, does the analysis in code, writes the weekly leadership report the way the PM wants it, and gets better every week.
