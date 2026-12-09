"""Procedural memory demo with Microsoft Foundry Memory.

The PM's feedback is learned by Foundry as a procedure, and next week's
report follows it without being asked.

Run:  python demo.py          (add --reset to forget learned memories first)
"""

import argparse
import asyncio
import logging
import os
import sys
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from markdown_pdf import MarkdownPdf, Section

import memory
from agent import create_reporter

WEEK_1, WEEK_2 = "week1", "week2"
RUN_DIR = Path(__file__).parent / "output" / f"run-{datetime.now():%Y-%m-%d-%H%M%S}"  # one folder per run
PDF_CSS = "table, th, td { border: 1px solid #999; border-collapse: collapse; padding: 4px; }"
REVISE = (
    "PM feedback on this report: {feedback}\n\n"
    "Apply it now. Reply with the complete revised report only, from the title to the end: "
    "no comments, no questions."
)
REQUIRED = ("FOUNDRY_PROJECT_ENDPOINT", "FOUNDRY_MODEL", "FOUNDRY_EMBEDDING_MODEL")


class ShowMemoryErrors(logging.Handler):
    """FoundryMemoryProvider only logs a warning when it can't store or recall. Make that visible."""

    def emit(self, record: logging.LogRecord) -> None:
        print(f"\nMEMORY ERROR: {record.getMessage()}")


def banner(title: str) -> None:
    print(f"\n{'=' * 70}\n{title}\n{'=' * 70}")


def show(memories: list, empty: str) -> None:
    if not memories:
        print(f"  ({empty})")
    for i, m in enumerate(memories, 1):
        print(f"  {i}. [{m.kind}] {m.content}")


def stop() -> None:
    sys.exit(f"\nDemo stopped. The reports so far are in {RUN_DIR}/.")


def ask(prompt: str) -> str:
    """input(), after dropping anything typed while we were waiting, so no prompt answers itself.
    Type q at any prompt to stop the demo."""
    try:
        import termios
        termios.tcflush(sys.stdin, termios.TCIFLUSH)
    except Exception:
        pass  # not a terminal (or not Linux/macOS): nothing to drop
    answer = input(prompt).strip()
    if answer.lower() == "q":
        stop()
    return answer


def ask_for_feedback() -> str:
    """The PM's feedback in their own words. Enter = no feedback: nothing is sent or saved."""
    return ask("Type the PM's feedback (Enter = no feedback, nothing is saved, q = quit):\n> ")


def save_report(text: str, name: str, version: str, recalled: list) -> None:
    """Save the report as Markdown and PDF in this run's folder. The PDF ends with the procedures recalled."""
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    (RUN_DIR / f"{name}.md").write_text(text, encoding="utf-8")
    applied = "\n".join(f"- [{m.kind}] {m.content}" for m in recalled) or "- (nothing: default template)"
    pdf = MarkdownPdf(toc_level=0)
    pdf.add_section(Section(f"*{version}*\n\n{text}\n\n---\n\n**Recalled from Foundry Memory:**\n\n{applied}"),
                    user_css=PDF_CSS)
    pdf.save(RUN_DIR / f"{name}.pdf")
    print(f">> Saved {RUN_DIR.relative_to(Path(__file__).parent)}/{name}.pdf")


async def write_report(project_client, week: str, label: str):
    """A fresh agent and session. Before the run, FoundryMemoryProvider adds what Foundry recalls."""
    recalled = await memory.recall(project_client, week)  # the same search the provider runs
    banner(f"{label}: RECALLED FROM FOUNDRY MEMORY -> given to the agent")
    show(recalled, "nothing yet: the agent uses the default template")
    agent = create_reporter(project_client)
    session = agent.create_session()
    print(f"\nWriting the {week} report...")
    response = await agent.run(f"Write the weekly report for week {week}.", session=session)
    save_report(response.text, f"{week}_v0_draft", f"{label} draft, before any feedback this week", recalled)
    return agent, session, recalled


async def main() -> None:
    parser = argparse.ArgumentParser(description="Procedural memory demo with Microsoft Foundry Memory.")
    parser.add_argument("--reset", action="store_true", help="forget everything learned in the demo's memory scope first")
    parser.add_argument("--show-memory", action="store_true", help="print what Foundry Memory really stores, then exit")
    parser.add_argument("--self-test", action="store_true", help="write, read back and delete a test memory, then exit")
    args = parser.parse_args()  # a typo such as "reset" without dashes stops here instead of being ignored

    load_dotenv(Path(__file__).parent / ".env")  # demo/.env, wherever you run from
    missing = [k for k in REQUIRED if not os.getenv(k)]
    if missing:
        sys.exit(f"Missing {', '.join(missing)}. Copy demo/.env.example to demo/.env and fill it in.")
    logging.getLogger("agent_framework_foundry").addHandler(ShowMemoryErrors(logging.WARNING))

    async with memory.project_client() as project_client:
        if args.show_memory:
            return await memory.show_memory(project_client)
        if args.self_test:
            sys.exit(0 if await memory.self_test(project_client) else 1)

        print(f"Connecting to Foundry Memory (store '{memory.store_name()}', scope '{memory.scope()}')...")
        await memory.ensure_store(project_client)
        if args.reset:
            await memory.reset(project_client)
        await memory.check(project_client)  # stop now if memory doesn't work, instead of failing silently

        # Week 1: the default template plus anything Foundry already learned.
        agent, session, recalled = await write_report(project_client, WEEK_1, "WEEK 1")

        # The PM reviews and asks for changes, one piece of feedback at a time.
        # Each one gives a new version of the report. After every run,
        # FoundryMemoryProvider sends the conversation to Foundry, which extracts procedures.
        banner("PM FEEDBACK: each piece gives a new version of the report")
        version = 0
        while text := ask_for_feedback():
            version += 1
            print(f"Revising the report (v{version})...")
            revised = await agent.run(REVISE.format(feedback=text), session=session)
            if "|" not in revised.text:  # no overview table: the agent replied instead of revising
                revised = await agent.run("Now return the complete revised report.", session=session)
            save_report(revised.text, f"{WEEK_1}_v{version}", f"WEEK 1 v{version}, after PM feedback: {text}", recalled)
            print()

        if version:
            banner("LEARNED BY FOUNDRY from the feedback")
            print("Waiting for Foundry to extract procedures (please don't type)", end="", flush=True)
            learned = await memory.wait_for_new_memories(project_client, WEEK_2, known=recalled)
            show(learned, "nothing new")

            # The PM decides on every new memory: keep it or forget it. No default.
            for i, m in enumerate(learned, 1):
                answer = ""
                while answer not in ("k", "f"):
                    answer = ask(f"\n{i}. [{m.kind}] {m.content}\n   Keep or forget? [k/f, q = quit] ").lower()[:1]
                if answer == "f":
                    await memory.forget(project_client, m.memory_id)
                    print("   Forgotten.")

        # Week 2: a brand-new agent and session, no chat history.
        # Only Foundry Memory connects week 1 and week 2.
        ask("\nPress Enter to run week 2...")
        await write_report(project_client, WEEK_2, "WEEK 2")
        print(f"\nAll reports of this run are in {RUN_DIR}/, ready to compare.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, EOFError):  # Ctrl+C or Ctrl+D: stop without a traceback
        stop()
