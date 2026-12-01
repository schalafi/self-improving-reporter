# Procedural memory demo

The PM's feedback becomes a stored rule, and next week's report follows that rule without being asked.
Plan: [docs/first_demo_plan.md](../docs/first_demo_plan.md).

## Files

| File | What it shows |
|------|---------------|
| `demo.py` | The demo: week 1 report, PM feedback, confirm rules, week 2 report |
| `agent.py` | The Reporter agent (Agent Framework + Foundry) and its base instructions |
| `memory.py` | **Procedural memory**: load, save (versioned) and recall rules |
| `tools.py` | Custom tools: `list_projects`, `get_work_items`, `propose_procedure` |
| `data/work_items.json` | Sample ADO data: 3 projects, 2 weeks |
| `procedures.json` | The procedure store (starts empty) |

## How the memory works

1. **Learn:** during the feedback turn the agent calls `propose_procedure` for feedback that should apply to future reports.
2. **Confirm:** the PM accepts or rejects each proposed rule. Only accepted rules are saved to `procedures.json`, with a version, a scope and the feedback they came from.
3. **Recall:** `memory.recall()` adds the active rules to the agent's instructions when the agent is created, so week 2 follows them with a fresh agent and no chat history.

## What you see when you run it

`python demo.py --reset` goes through these steps:

| # | Screen | What happens | Where in the code |
|---|--------|--------------|-------------------|
| 0 | (nothing shown) | `--reset` empties `procedures.json`, so the agent starts with no learned rules. Without it, rules from earlier runs are kept. | `memory.reset()` |
| 1 | **WEEK 1: instructions recalled** | Shows what the memory adds to the agent's instructions. On a clean run: "No learned procedures yet." | `memory.recall()` in `agent.build_instructions()` |
| 2 | **WEEK 1: draft report** | A new agent calls `list_projects` and `get_work_items` for 2026-W48 and writes the report using only the default template. Saved to `output/2026-W48.md`. | `write_report()` |
| 3 | **PM FEEDBACK** | You type the PM's corrections (Enter uses the sample). They go to the same agent session, so it knows which report you mean. | `agent.run(..., session=session)` |
| 4 | **PROPOSED PROCEDURES** | The agent turned the feedback into reusable rules by calling `propose_procedure`. Answer Y or n for each. Only Y is saved. | `tools.propose_procedure`, `memory.save_procedure()` |
| 5 | **procedures.json** | The stored memory: rule, scope, version, active, source feedback, date. | `memory.load_procedures()` |
| 6 | *Press Enter to run week 2* | Pause, so you can open `procedures.json` for the audience. | |
| 7 | **WEEK 2: instructions recalled** | The same recall now lists the saved rules. This is the procedural memory being loaded. | `memory.recall()` |
| 8 | **WEEK 2: draft report** | A brand-new agent and session (no chat history) writes the 2026-W49 report and follows the rules without being told again. Saved to `output/2026-W49.md`. | `write_report()` |

Compare `output/2026-W48.md` and `output/2026-W49.md` to show the difference. Running `python demo.py` again **without** `--reset` starts week 1 with the rules already loaded.

## Run

First set up Azure with the [configuration guide](../docs/configuration_guide.md).


```bash
cd demo
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # fill in the project endpoint and model deployment
az login
python demo.py --reset  # --reset clears procedures.json for a clean demo
```

Your account needs the **Foundry User** role (formerly Azure AI User) on the Foundry resource.
