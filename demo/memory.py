"""Procedural memory with Microsoft Foundry Memory (preview).

We do not store or inject rules ourselves. Foundry does it:
- STORE:  after each run, the conversation is sent to a Foundry memory store,
          which extracts reusable procedures (plus user profile and chat summaries).
- RECALL: before each run, FoundryMemoryProvider searches the store and adds
          the relevant memories to the agent's context.

This file only creates the memory store and lets us look inside it for the demo.
"""

import asyncio
import os

from azure.ai.projects.aio import AIProjectClient
from azure.ai.projects.models import MemoryStoreDefaultDefinition, MemoryStoreDefaultOptions
from azure.core.exceptions import ResourceNotFoundError
from azure.identity.aio import AzureCliCredential


def store_name() -> str:
    return os.getenv("MEMORY_STORE_NAME", "reporter-memory")


def scope() -> str:
    """All memories of this demo live in one scope: the PM's weekly report."""
    return os.getenv("MEMORY_SCOPE", "pm-weekly-report")


def project_client() -> AIProjectClient:
    return AIProjectClient(endpoint=os.environ["FOUNDRY_PROJECT_ENDPOINT"], credential=AzureCliCredential())


async def ensure_store(client: AIProjectClient) -> None:
    """Create the memory store once, with procedural memory turned on."""
    try:
        await client.beta.memory_stores.get(store_name())
        return
    except ResourceNotFoundError:
        pass
    definition = MemoryStoreDefaultDefinition(
        chat_model=os.environ["FOUNDRY_MODEL"],                 # extracts memories
        embedding_model=os.environ["FOUNDRY_EMBEDDING_MODEL"],  # finds relevant ones
        options=MemoryStoreDefaultOptions(
            procedural_memory_enabled=True,  # <- the feature this demo is about
            user_profile_enabled=True,
            chat_summary_enabled=False,      # keep the demo focused
        ),
    )
    await client.beta.memory_stores.create(
        name=store_name(),
        definition=definition,
        description="Self-Improving Reporter: how the PM wants the weekly report built",
    )


async def recall(client: AIProjectClient, week: str) -> list:
    """What the agent will get for this week's report: the same search FoundryMemoryProvider runs.

    (We don't use list_memories: in the preview it returns placeholder items, not what was learned.)
    """
    request = {"type": "message", "role": "user", "content": f"Write the weekly report for week {week}."}
    result = await client.beta.memory_stores.search_memories(store_name(), scope=scope(), items=[request])
    return [m.memory_item for m in result.memories]


async def check(client: AIProjectClient) -> None:
    """Fail fast: make sure the memory store can be searched before the demo starts.

    Without this, a region without Foundry Memory looks like it works: FoundryMemoryProvider
    only logs a warning when it can't store or recall, and the agent goes on without memory.
    """
    try:
        await recall(client, "week1")
    except Exception as e:
        raise SystemExit(
            f"\nMEMORY ERROR: Foundry Memory is not working for this project ({type(e).__name__}: {e}).\n"
            "Check that the Foundry project in FOUNDRY_PROJECT_ENDPOINT is in a region that supports "
            "Memory (for example East US 2, not East US)."
        )


async def wait_for_new_memories(client: AIProjectClient, week: str, known: list, timeout_s: int = 120) -> list:
    """Memory extraction runs in the background in Foundry. Poll until something new is recalled.

    Returns only the new memories.
    """
    known_ids = {m.memory_id for m in known}
    for _ in range(timeout_s // 5):
        new = [m for m in await recall(client, week) if m.memory_id not in known_ids]
        if new:
            print()
            return new
        print(".", end="", flush=True)
        await asyncio.sleep(5)
    print(
        "\n\nMEMORY: Foundry learned nothing from the feedback in 2 minutes.\n"
        "If this happens every time, the project's region probably doesn't support Memory (use East US 2)."
    )
    return []


async def forget(client: AIProjectClient, memory_id: str) -> None:
    await client.beta.memory_stores.delete_memory(store_name(), memory_id=memory_id)


async def reset(client: AIProjectClient) -> None:
    """Forget everything in our scope (used to restart the demo)."""
    try:
        await client.beta.memory_stores.delete_scope(store_name(), scope=scope())
    except ResourceNotFoundError:
        pass
