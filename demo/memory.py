"""Procedural memory: a small, versioned store of HOW the report should be built.

The agent never stores numbers here (it re-reads the data every week).
It stores rules learned from the PM's feedback, after the PM confirms them.
"""

import json
from datetime import date
from pathlib import Path

STORE = Path(__file__).parent / "procedures.json"


def load_procedures(active_only: bool = True) -> list[dict]:
    """Read the procedure store."""
    if not STORE.exists():
        return []
    procedures = json.loads(STORE.read_text(encoding="utf-8"))
    return [p for p in procedures if p["active"]] if active_only else procedures


def save_procedure(rule: str, scope: str, source_feedback: str) -> dict:
    """Store a confirmed rule. A rule with the same text gets a new version."""
    procedures = load_procedures(active_only=False)
    same_rule = [p for p in procedures if p["rule"].lower() == rule.lower() and p["scope"] == scope]
    for old in same_rule:
        old["active"] = False
    procedure = {
        "id": len(procedures) + 1,
        "rule": rule,
        "scope": scope,
        "version": len(same_rule) + 1,
        "active": True,
        "source_feedback": source_feedback,
        "learned_on": date.today().isoformat(),
    }
    procedures.append(procedure)
    STORE.write_text(json.dumps(procedures, indent=2), encoding="utf-8")
    return procedure


def recall(procedures: list[dict]) -> str:
    """Turn the stored rules into instructions for the next run.

    This is the whole trick: the rules are put back into the agent's
    instructions before every run, so the agent follows them without
    the PM having to repeat them.
    """
    if not procedures:
        return "No learned procedures yet. Use the default report template."
    lines = [f"- [{p['scope']}] {p['rule']} (v{p['version']})" for p in procedures]
    return (
        "LEARNED PROCEDURES (confirmed by the PM in earlier weeks). "
        "They override the default template when they conflict:\n" + "\n".join(lines)
    )


def reset() -> None:
    """Forget everything (used to restart the demo)."""
    STORE.write_text("[]", encoding="utf-8")
