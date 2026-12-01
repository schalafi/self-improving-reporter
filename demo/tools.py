"""Custom function tools the agent can call (AI-103: Integrate custom tools into your agent)."""

import json
from pathlib import Path
from typing import Annotated

from agent_framework import tool
from pydantic import Field

DATA = json.loads((Path(__file__).parent / "data" / "work_items.json").read_text(encoding="utf-8"))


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
