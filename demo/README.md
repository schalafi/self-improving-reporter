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
