"""Custom function tools the agent can call (AI-103: Integrate custom tools into your agent)."""

import json
from pathlib import Path
from typing import Annotated

from agent_framework import tool
from pydantic import Field

DATA = json.loads((Path(__file__).parent / "data" / "work_items.json").read_text(encoding="utf-8"))

# Rules the agent proposes during a run. They are NOT saved until the PM confirms them.
proposed_procedures: list[dict] = []


@tool
def list_projects(
    week: Annotated[str, Field(description="Reporting week, for example 2026-W48")],
) -> str:
    """List the projects that have Azure DevOps data for a reporting week."""
    return json.dumps(list(DATA["weeks"].get(week, {}).keys()))


@tool
def get_work_items(
    project: Annotated[str, Field(description="Project name, for example 'Mobile App v2'")],
    week: Annotated[str, Field(description="Reporting week, for example 2026-W48")],
) -> str:
    """Get the sprint status and work items of one project for a reporting week."""
    project_data = DATA["weeks"].get(week, {}).get(project)
    if project_data is None:
        return f"No data for project '{project}' in week {week}."
    return json.dumps(project_data)


@tool
def propose_procedure(
    rule: Annotated[str, Field(description="ONE short, reusable instruction for building future reports. Propose each rule in its own call.")],
    scope: Annotated[str, Field(description="'all projects' or the name of one project")],
    source_feedback: Annotated[str, Field(description="The PM feedback this rule comes from")],
) -> str:
    """Propose a reusable reporting rule learned from the PM's feedback.

    Only call this for feedback that should apply to future reports,
    not for one-off corrections. The PM must confirm it before it is saved.
    """
    proposed_procedures.append({"rule": rule, "scope": scope, "source_feedback": source_feedback})
    return "Proposed. Waiting for the PM to confirm."
