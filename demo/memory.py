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


async def list_memories(client: AIProjectClient) -> list:
    """Everything Foundry has learned in our scope (first page of up to 100 is plenty for the demo).

    Only one page is read: the SDK pages with `last_id`, which can loop if the service keeps returning one.
    """
    pages = client.beta.memory_stores.list_memories(store_name(), scope=scope(), limit=100).by_page()
    return [m async for m in await anext(pages)]


async def wait_for_memories(client: AIProjectClient, timeout_s: int = 120) -> list:
    """Memory extraction runs in the background in Foundry. Wait until it shows up."""
    for _ in range(timeout_s // 5):
        memories = await list_memories(client)
        if any(m.kind == "procedural" for m in memories):
            return memories
        await asyncio.sleep(5)
    return await list_memories(client)


async def forget(client: AIProjectClient, memory_id: str) -> None:
    await client.beta.memory_stores.delete_memory(store_name(), memory_id=memory_id)


async def reset(client: AIProjectClient) -> None:
    """Forget everything in our scope (used to restart the demo)."""
    try:
        await client.beta.memory_stores.delete_scope(store_name(), scope=scope())
    except ResourceNotFoundError:
        pass
