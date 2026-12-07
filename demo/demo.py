"""Procedural memory demo with Microsoft Foundry Memory.

The PM's feedback is learned by Foundry as a procedure, and next week's
report follows it without being asked.

Run:  python demo.py          (add --reset to forget learned memories first)
"""

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

import memory
from agent import create_reporter

WEEK_1, WEEK_2 = "week1", "week2"
OUTPUT = Path(__file__).parent / "output"
FEEDBACK_SAMPLES = Path(__file__).parent / "data" / "feedback_samples.json"
REQUIRED = ("FOUNDRY_PROJECT_ENDPOINT", "FOUNDRY_MODEL", "FOUNDRY_EMBEDDING_MODEL")


def banner(title: str) -> None:
    print(f"\n{'=' * 70}\n{title}\n{'=' * 70}")


def show(memories: list) -> None:
    if not memories:
        print("(empty)")
    for m in memories:
        print(f"- [{m.kind}] {m.content}")


def ask_for_feedback() -> str:
    """Pick a sample from data/feedback_samples.json, or type your own feedback."""
    samples = json.loads(FEEDBACK_SAMPLES.read_text(encoding="utf-8"))["samples"]
    for i, sample in enumerate(samples, 1):
        print(f"  {i}. {sample['title']}")
    answer = input("Type a sample number or your own feedback (Enter = 1):\n> ").strip() or "1"
    if not (answer.isdigit() and 1 <= int(answer) <= len(samples)):
        return answer  # the PM's own words
    sample = samples[int(answer) - 1]
    print(f"\n{sample['feedback']}\n\nLook for in the next report: {sample['look_for']}")
    return sample["feedback"]


async def write_report(project_client, week: str, label: str):
    """A fresh agent and session. Foundry Memory adds what it learned before the run."""
    agent = create_reporter(project_client)
    session = agent.create_session()
    response = await agent.run(f"Write the weekly report for week {week}.", session=session)
    banner(f"{label}: draft report for {week}")
    print(response.text)
    OUTPUT.mkdir(exist_ok=True)
    (OUTPUT / f"{week}.md").write_text(response.text, encoding="utf-8")
    return agent, session


async def main() -> None:
    parser = argparse.ArgumentParser(description="Procedural memory demo with Microsoft Foundry Memory.")
    parser.add_argument("--reset", action="store_true", help="forget everything learned in the demo's memory scope first")
    args = parser.parse_args()  # a typo such as "reset" without dashes stops here instead of being ignored

    load_dotenv(Path(__file__).parent / ".env")  # demo/.env, wherever you run from
    missing = [k for k in REQUIRED if not os.getenv(k)]
    if missing:
        sys.exit(f"Missing {', '.join(missing)}. Copy demo/.env.example to demo/.env and fill it in.")

    async with memory.project_client() as project_client:
        await memory.ensure_store(project_client)
        if args.reset:
            await memory.reset(project_client)

        banner(f"FOUNDRY MEMORY before week 1 (store '{memory.store_name()}', scope '{memory.scope()}')")
        show(await memory.list_memories(project_client))

        # Week 1: nothing learned yet, the agent uses the default template.
        agent, session = await write_report(project_client, WEEK_1, "WEEK 1")

        # The PM reviews and asks for changes. After this run, FoundryMemoryProvider
        # sends the conversation to Foundry, which extracts reusable procedures.
        banner("PM FEEDBACK")
        feedback = ask_for_feedback()
        revised = await agent.run(f"PM feedback on this report: {feedback}", session=session)
        banner("WEEK 1: revised report")
        print(revised.text)

        banner("FOUNDRY MEMORY: what was learned (waiting for extraction...)")
        learned = await memory.wait_for_memories(project_client)
        show(learned)

        # The PM can remove anything that should not be remembered.
        for m in learned:
            if input(f"\nKeep this memory? [{m.kind}] {m.content}\n  [Y/n] ").strip().lower() in ("n", "no"):
                await memory.forget(project_client, m.memory_id)

        # Week 2: a brand-new agent and session, no chat history.
        # Only Foundry Memory connects week 1 and week 2.
        input("\nPress Enter to run week 2...")
        await write_report(project_client, WEEK_2, "WEEK 2")
        print(f"\nBoth drafts are saved in {OUTPUT}/ for side-by-side comparison.")


if __name__ == "__main__":
    asyncio.run(main())
