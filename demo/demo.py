"""Procedural memory demo: the PM's feedback becomes a stored rule,
and next week's report follows that rule without being asked.

Run:  python demo.py          (add --reset to forget learned procedures first)
"""

import asyncio
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

import memory
import tools
from agent import create_reporter

WEEK_1, WEEK_2 = "2026-W48", "2026-W49"
OUTPUT = Path(__file__).parent / "output"
DEFAULT_FEEDBACK = (
    "Put risks and blockers before progress. "
    "Order the projects by risk, worst first. "
    "Keep the executive summary to 5 bullets. "
    "Treat items tagged 'Waiting on Client' as blocked. "
    "Name the owner of every blocker."
)


def banner(title: str) -> None:
    print(f"\n{'=' * 70}\n{title}\n{'=' * 70}")


async def write_report(week: str, label: str) -> tuple:
    """Create a fresh agent (it recalls procedures) and draft the report."""
    agent = create_reporter()
    banner(f"{label}: instructions recalled from procedural memory")
    print(memory.recall(memory.load_procedures()))

    session = agent.create_session()
    response = await agent.run(f"Write the weekly report for week {week}.", session=session)
    banner(f"{label}: draft report for {week}")
    print(response.text)
    OUTPUT.mkdir(exist_ok=True)
    (OUTPUT / f"{week}.md").write_text(response.text, encoding="utf-8")
    return agent, session


async def main() -> None:
    load_dotenv(Path(__file__).parent / ".env")  # demo/.env, wherever you run from
    missing = [k for k in ("FOUNDRY_PROJECT_ENDPOINT", "FOUNDRY_MODEL") if not os.getenv(k)]
    if missing:
        sys.exit(f"Missing {', '.join(missing)}. Copy demo/.env.example to demo/.env and fill it in.")
    if "--reset" in sys.argv:
        memory.reset()

    # Week 1: the agent uses only the default template.
    agent, session = await write_report(WEEK_1, "WEEK 1")

    # The PM reviews and asks for changes.
    banner("PM FEEDBACK")
    feedback = input(f"Feedback (Enter for the sample):\n> ").strip() or DEFAULT_FEEDBACK
    print(feedback)
    await agent.run(f"PM feedback on this report: {feedback}", session=session)

    # The agent proposed reusable rules; the PM confirms each one.
    banner("PROPOSED PROCEDURES: confirm before saving")
    for proposal in tools.proposed_procedures:
        answer = input(f"[{proposal['scope']}] {proposal['rule']}\n  Save? [Y/n] ").strip().lower()
        if answer in ("", "y", "yes"):
            memory.save_procedure(**proposal)
    tools.proposed_procedures.clear()

    banner("procedures.json (the procedural memory)")
    print(json.dumps(memory.load_procedures(), indent=2))

    # Week 2: a brand-new agent and session. No chat history is carried over,
    # only the learned procedures.
    input("\nPress Enter to run week 2...")
    await write_report(WEEK_2, "WEEK 2")
    print(f"\nBoth drafts are saved in {OUTPUT}/ for side-by-side comparison.")


if __name__ == "__main__":
    asyncio.run(main())
