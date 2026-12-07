# Procedural memory demo (Microsoft Foundry Memory)

The PM's feedback is learned by **Microsoft Foundry Memory** as a procedure, and next week's report follows it without being asked.
We don't build the memory ourselves: Foundry stores, extracts and recalls it. See [Memory in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-memory) and the [Build 2026 announcement](https://devblogs.microsoft.com/foundry/memory-build2026/).

Setup: [configuration guide](../docs/configuration_guide.md).

## Files

| File | What it shows |
|------|---------------|
| `demo.py` | The demo: week 1 report, PM feedback, what Foundry learned, week 2 report |
| `agent.py` | The Reporter agent (Agent Framework + Foundry) with `FoundryMemoryProvider` attached |
| `memory.py` | Creates the Foundry memory store (procedural memory on) and lists / deletes memories for the demo |
| `tools.py` | Custom tools: `list_projects`, `get_work_items` |
| `data/work_items.json` | Sample ADO data: 3 projects, 2 weeks |
| `data/feedback_samples.json` | PM feedback samples to pick at the PM FEEDBACK step, each with what to look for in the next report |

## How the memory works

```mermaid
flowchart LR
    subgraph SAVE["Save: after the week1 run"]
        direction TB
        C["Conversation<br/>week1 report + PM feedback"] -->|1| X["gpt-4.1-mini<br/>extracts procedures"]
        X -->|2| E1["text-embedding-3-small<br/>turns each procedure into a vector"]
        E1 -->|3| S[("Foundry memory store<br/>rule text + vector<br/>kind = procedural")]
    end
    subgraph RECALL["Recall: before the week2 run"]
        direction TB
        R["New request<br/>Write the week2 report"] -->|4| E2["text-embedding-3-small<br/>turns the request into a vector"]
        E2 -->|5| Q{{"Search the memory store<br/>for the closest procedures"}}
        Q -->|6| A["Fresh agent<br/>procedures added to its context"]
        A -->|7| W["week2 report<br/>follows the PM's rules"]
    end
    S -.-> Q
```

1. After the week1 run, `FoundryMemoryProvider` sends the conversation (the report and the PM's feedback) to the Foundry memory store, where the chat model (`gpt-4.1-mini`) extracts reusable procedures from it.
2. The embedding model (`text-embedding-3-small`) turns each procedure into a vector.
3. The memory store saves each procedure's text and vector as a `procedural` memory item, in the demo's scope.
4. Before the week2 run, `FoundryMemoryProvider` takes the new request ("Write the weekly report for week week2") and the embedding model turns it into a vector.
5. The memory store returns the procedures whose vectors are closest to the request.
6. The provider adds those procedures to the context of a brand-new agent and session (no chat history from week1).
7. The agent writes the week2 report following the PM's rules, without being told again.

Steps 1 to 3 happen in Foundry in the background, which is why the demo waits for the memories to appear before week2.

- **Store** (`memory.ensure_store`): a Foundry memory store created with `procedural_memory_enabled=True`. It needs a chat model (to extract memories) and an embedding model (to find them).
- **Learn** (automatic): after every agent run, `FoundryMemoryProvider` sends the messages to the store. Foundry decides what is worth remembering and how to phrase it.
- **Recall** (automatic): before every agent run, `FoundryMemoryProvider` searches the store and injects the relevant memories. Week 2 uses a brand-new agent and session, so memory is the only link to week 1.
- **Review** (`memory.recall`, `memory.forget`): the demo runs the same search the agent runs for the week 2 report, prints what comes back, and lets the PM delete anything that shouldn't be kept. (We don't use `list_memories`: in the preview it returns placeholder items.)

## What you see when you run it

`python demo.py --reset` goes through these steps:

| # | Screen | What happens |
|---|--------|--------------|
| 0 | (nothing shown) | Creates the memory store if needed. `--reset` deletes the demo's scope, so nothing is remembered. |
| 1 | *Foundry Memory recalls N memories* | One line: what the agent will recall for week 1. 0 on a clean run. |
| 2 | **WEEK 1: draft report** | A new agent reads week1 with its tools and uses the default template. Saved to `output/week1_v0_draft.pdf` (and `.md`). |
| 3 | **PM FEEDBACK** | Pick a sample from `data/feedback_samples.json` by number or type your own corrections. Enter = no feedback: nothing is sent or saved. Same session, so the agent revises the same report. |
| 4 | **WEEK 1: v1, v2, ...** | Each piece of feedback gives a new version, saved as `output/week1_v1.pdf`, `week1_v2.pdf`, ... After each run Foundry extracts memories. Give more feedback, or press Enter when done. |
| 5 | **FOUNDRY MEMORY: what the week 2 agent will recall** | Waits (dots, up to 2 minutes) until Foundry has learned something new, then lists what week 2 will get, by kind. Look for `[procedural]`. Don't type while it waits. |
| 6 | *Keep or forget? [k/f]* | Asked for every memory, no default: `f` deletes it from Foundry, `k` keeps it. |
| 7 | *Press Enter to run week 2* | Pause to talk through what was learned. |
| 8 | **WEEK 2: draft report** | A brand-new agent and session writes the week2 report. Foundry Memory recalls the procedures and the report follows them. Saved to `output/week2_v0_draft.pdf`. |

Every PDF starts with a line naming its version and the feedback it reflects, so you can compare them side by side (the Codespace has a PDF viewer extension; in an older Codespace, install `tomoki1207.pdf` or download the files). Running again **without** `--reset` starts week 1 with what was learned. You can also see the memories in the Foundry portal.

**Try each feedback sample.** Each sample changes the report in a different, visible way (plain business language, decisions first, risks first, a sprint forecast). Give several samples in one run to get one PDF per feedback, or run once per sample: `--reset` shows one sample on its own, and running without it shows how a new sample is added to what was already learned.

## Run

```bash
cd demo
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # fill in the endpoint and model deployments
az login
python demo.py --reset
```
