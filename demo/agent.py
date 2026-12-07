"""The Reporter agent (AI-103: Develop an AI agent with Microsoft Agent Framework)."""

import os

from agent_framework import Agent
from agent_framework.foundry import FoundryChatClient, FoundryMemoryProvider
from azure.ai.projects.aio import AIProjectClient
from azure.identity import AzureCliCredential

import memory
from tools import get_work_items, list_projects

INSTRUCTIONS = """
You are the Reporter, an assistant that writes the weekly management report
of tasks and progress per project from Azure DevOps work items.
The readers are leadership above project management. Keep it to one page.

Always get the data with your tools. Never invent numbers.

Default report template:
1. Portfolio overview: a table with one row per project: RAG, one-line reason, sprint completion %.
2. Executive summary: wins, risks and decisions needed.
3. Per project: completed this week, planned vs completed, blockers and overdue items, next week's focus.
4. Asks for leadership.

Default RAG rules:
- Green: sprint completion on pace and no blocker older than 2 days.
- Amber: completion under 70% at mid-sprint, or a blocker older than 2 days.
- Red: a milestone at risk, or a P1 blocker.

If memories about how the PM wants the report are provided, follow them:
they override the default template.
When the PM gives feedback, apply it right away and reply with the complete revised report,
not a comment about it.
"""


def create_reporter(project_client: AIProjectClient) -> Agent:
    chat_client = FoundryChatClient(
        project_endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"],
        model=os.environ["FOUNDRY_MODEL"],
        credential=AzureCliCredential(),
    )
    # Microsoft Foundry Memory: recalls before each run, learns after each run.
    foundry_memory = FoundryMemoryProvider(
        project_client=project_client,
        memory_store_name=memory.store_name(),
        scope=memory.scope(),
        update_delay=0,  # learn right away (default waits 5 minutes)
    )
    return Agent(
        client=chat_client,
        name="Reporter",
        instructions=INSTRUCTIONS,
        tools=[list_projects, get_work_items],
        context_providers=[foundry_memory],
    )
