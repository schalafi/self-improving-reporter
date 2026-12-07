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
from markdown_pdf import MarkdownPdf, Section

import memory
from agent import create_reporter

WEEK_1, WEEK_2 = "week1", "week2"
OUTPUT = Path(__file__).parent / "output"
FEEDBACK_SAMPLES = Path(__file__).parent / "data" / "feedback_samples.json"
PDF_CSS = "table, th, td { border: 1px solid #999; border-collapse: collapse; padding: 4px; }"
REVISE = (
    "PM feedback on this report: {feedback}\n\n"
    "Apply it now. Reply with the complete revised report only, from the title to the end: "
    "no comments, no questions."
)
REQUIRED = ("FOUNDRY_PROJECT_ENDPOINT", "FOUNDRY_MODEL", "FOUNDRY_EMBEDDING_MODEL")


def banner(title: str) -> None:
    print(f"\n{'=' * 70}\n{title}\n{'=' * 70}")


def show(memories: list) -> None:
    if not memories:
        print("(nothing recalled)")
    for i, m in enumerate(memories, 1):
        print(f"  {i}. [{m.kind}] {m.content}")


def ask(prompt: str) -> str:
    """input(), after dropping anything typed while we were waiting, so no prompt answers itself."""
    try:
        import termios
        termios.tcflush(sys.stdin, termios.TCIFLUSH)
    except Exception:
        pass  # not a terminal (or not Linux/macOS): nothing to drop
    return input(prompt).strip()


def ask_for_feedback() -> tuple[str, str] | None:
    """Pick a sample from data/feedback_samples.json, type your own, or press Enter for no (more) feedback."""
    samples = json.loads(FEEDBACK_SAMPLES.read_text(encoding="utf-8"))["samples"]
    for i, sample in enumerate(samples, 1):
        print(f"  {i}. {sample['title']}")
    answer = ask("Type a sample number or your own feedback (Enter = no feedback, nothing is saved):\n> ")
    if not answer:
        return None
    if not (answer.isdigit() and 1 <= int(answer) <= len(samples)):
        return "PM's own feedback", answer
    sample = samples[int(answer) - 1]
    print(f"\n{sample['feedback']}\n\nLook for in the next report: {sample['look_for']}")
    return sample["title"], sample["feedback"]


def save_report(text: str, name: str, version: str) -> None:
    """Show the report and save it as Markdown and PDF in output/, one file per version."""
    print(text)
    OUTPUT.mkdir(exist_ok=True)
    (OUTPUT / f"{name}.md").write_text(text, encoding="utf-8")
    pdf = MarkdownPdf(toc_level=0)
    pdf.add_section(Section(f"*{version}*\n\n{text}"), user_css=PDF_CSS)
    pdf.save(OUTPUT / f"{name}.pdf")
    print(f"\n>> Saved output/{name}.pdf")


async def write_report(project_client, week: str, label: str):
    """A fresh agent and session. Foundry Memory adds what it learned before the run."""
    agent = create_reporter(project_client)
    session = agent.create_session()
    print(f"\nWriting the {week} report...")
    response = await agent.run(f"Write the weekly report for week {week}.", session=session)
    banner(f"{label}: draft report")
    save_report(response.text, f"{week}_v0_draft", f"{label} draft, before any feedback this week")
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
        print("Connecting to Foundry Memory...")
        await memory.ensure_store(project_client)
        if args.reset:
            await memory.reset(project_client)

        recalled = await memory.recall(project_client, WEEK_1)
        print(f"Foundry Memory recalls {len(recalled)} memories for the week 1 report "
              f"(store '{memory.store_name()}', scope '{memory.scope()}').")

        # Week 1: the agent uses the default template plus anything already learned.
        agent, session = await write_report(project_client, WEEK_1, "WEEK 1")

        # The PM reviews and asks for changes, one piece of feedback at a time.
        # Each one gives a new version of the report. After every run,
        # FoundryMemoryProvider sends the conversation to Foundry, which extracts procedures.
        banner("PM FEEDBACK")
        version = 0
        while feedback := ask_for_feedback():
            title, text = feedback
            version += 1
            print(f"\nRevising the report (v{version})...")
            revised = await agent.run(REVISE.format(feedback=text), session=session)
            if "|" not in revised.text:  # no overview table: the agent replied instead of revising
                revised = await agent.run("Now return the complete revised report.", session=session)
            banner(f"WEEK 1: v{version} after feedback '{title}'")
            save_report(revised.text, f"{WEEK_1}_v{version}", f"WEEK 1 v{version}, after PM feedback: {title}")
            banner("PM FEEDBACK: another piece? Each one gives a new version of the report")

        banner("FOUNDRY MEMORY: what the week 2 agent will recall")
        print("Waiting for Foundry to learn from the feedback (please don't type)", end="", flush=True)
        learned = await memory.wait_for_new_memories(project_client, WEEK_2, known=recalled)
        show(learned)

        # The PM decides on every memory: keep it or forget it. No default.
        for i, m in enumerate(learned, 1):
            answer = ""
            while answer not in ("k", "f"):
                answer = ask(f"\n{i}. [{m.kind}] {m.content}\n   Keep or forget? [k/f] ").lower()[:1]
            if answer == "f":
                await memory.forget(project_client, m.memory_id)
                print("   Forgotten.")

        # Week 2: a brand-new agent and session, no chat history.
        # Only Foundry Memory connects week 1 and week 2.
        ask("\nPress Enter to run week 2...")
        await write_report(project_client, WEEK_2, "WEEK 2")
        print(f"\nAll versions are in {OUTPUT}/ as PDF and Markdown, ready to compare.")


if __name__ == "__main__":
    asyncio.run(main())
