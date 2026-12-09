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
| `data/feedback_samples.json` | PM feedback examples to copy and paste at the PM FEEDBACK step, each with what to look for in the next report |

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
| 0 | *Connecting to Foundry Memory...* | Creates the memory store if needed. `--reset` deletes the demo's scope. Then a quick memory check: if Foundry Memory doesn't work for the project (for example in East US), the demo stops with **MEMORY ERROR** instead of running without memory. |
| 1 | **WEEK 1: RECALLED FROM FOUNDRY MEMORY** | What Foundry gives the agent before it writes: the same search `FoundryMemoryProvider` runs. Empty on a clean run. |
| 2 | *>> Saved output/run-.../week1_v0_draft.pdf* | A new agent writes the week 1 report. The report text is not printed: open the PDF. |
| 3 | **PM FEEDBACK** | Type the PM's corrections in your own words (examples to paste: `data/feedback_samples.json`). Each one gives a new version, `week1_v1.pdf`, `week1_v2.pdf`, ... Same session, so the agent revises the same report. Enter when done (Enter with no feedback saves nothing). |
| 4 | **LEARNED BY FOUNDRY** | Waits (dots, up to 2 minutes) for Foundry to extract procedures from the feedback, then lists only the new memories. Look for `[procedural]`. Don't type while it waits. |
| 5 | *Keep or forget? [k/f]* | Asked for every new memory, no default: `f` deletes it from Foundry. |
| 6 | *Press Enter to run week 2* | Pause to talk through what was learned. |
| 7 | **WEEK 2: RECALLED FROM FOUNDRY MEMORY** | A brand-new agent and session, no chat history. The panel shows the procedures Foundry gives it, and `week2_v0_draft.pdf` follows them. |

Each run saves into its own folder, `output/run-<date>-<time>/`, so nothing is overwritten. Every PDF starts with its version and the feedback behind it, and ends with **Recalled from Foundry Memory**: the memories the agent got. `q` at any prompt (or Ctrl+C) stops the demo cleanly. Any memory problem during the run prints a **MEMORY ERROR** line.

**Check that memories are really stored** (no demo run needed):

- `python demo.py --show-memory`: the store's settings and every memory the agent can recall (via `search_memories`, the call the agent uses), plus the raw `list_memories` answer for comparison.
- `python demo.py --self-test`: writes one test memory into a separate scope, reads it back with search, deletes the scope, and prints **PASS** or **FAIL** with the step that failed. Run it first on a new project or region.

To show memory across runs: run once with `--reset` and give feedback, then run again **without** `--reset` and press Enter at the feedback prompt. The new week 1 draft already follows the feedback, and its panel shows why.

**Try several pieces of feedback.** Give several in one run to get one PDF per feedback, or one per run: `--reset` shows one on its own, and running without it shows how new feedback is added to what was already learned. Examples to copy and paste are in `data/feedback_samples.json`.

## Run

```bash
cd demo
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # fill in the endpoint and model deployments
az login
python demo.py --reset
```
