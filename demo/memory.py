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


# --- Checks you can run outside the demo: python demo.py --show-memory / --self-test ---------------


async def show_memory(client: AIProjectClient) -> None:
    """Print what is really stored, straight from Foundry."""
    print(f"Endpoint : {os.environ['FOUNDRY_PROJECT_ENDPOINT']}")
    print(f"Store    : {store_name()}   Scope: {scope()}")
    try:
        store = await client.beta.memory_stores.get(store_name())
    except ResourceNotFoundError:
        print("\nThe memory store does not exist yet: run the demo once to create it.")
        return
    d = store.definition
    print(f"Models   : chat={d.chat_model}  embedding={d.embedding_model}")
    print(f"Options  : procedural={d.options.procedural_memory_enabled}  "
          f"user_profile={d.options.user_profile_enabled}  chat_summary={d.options.chat_summary_enabled}")

    print("\nMEMORIES the agent can recall (search_memories, the call the agent uses):")
    seen = {}
    for week in ("week1", "week2"):
        for m in await recall(client, week):
            seen[m.memory_id] = m
    for m in seen.values():
        print(f"  - [{m.kind}] {m.content}")
    if not seen:
        print("  (none)")

    print("\nRAW list_memories answer (for comparison; placeholders here mean the region doesn't really store):")
    pages = client.beta.memory_stores.list_memories(store_name(), scope=scope(), limit=100).by_page()
    items = [m async for m in await anext(pages)]
    for m in items:
        print(f"  - [{m.kind}] {m.content}")
    if not items:
        print("  (none)")


def likely_cause(error: str) -> str:
    """Turn the error text into the most likely fix."""
    if "401" in error or "403" in error or "Authentication" in error:
        return ("Foundry Memory calls the models with the PROJECT's managed identity, and it has no access. "
                "Turn on the project's system-assigned identity and give it the Foundry User role "
                "on the Foundry resource (configuration guide, step 3).")
    if "DeploymentNotFound" in error or "404" in error:
        return "FOUNDRY_MODEL / FOUNDRY_EMBEDDING_MODEL in .env don't match the deployment names in the project."
    return "the project's region doesn't support Foundry Memory (use East US 2)."


async def self_test(client: AIProjectClient) -> bool:
    """Write one fact into a throwaway scope, read it back with search, then delete the scope."""
    test_scope = f"{scope()}-selftest"
    fact = "From now on, always end the weekly report with the line 'Self-test OK'."
    step = "create the memory store"
    try:
        await ensure_store(client)
        step = "write a memory (update_memories)"
        print(f"1. Writing a test procedure into scope '{test_scope}' and waiting for Foundry to extract it...")
        poller = await client.beta.memory_stores.begin_update_memories(
            store_name(), scope=test_scope, update_delay=0,
            items=[{"role": "user", "type": "message", "content": fact}],
        )
        result = await poller.result()
        ops = result.memory_operations if result else []
        print(f"   Foundry extracted {len(ops)} memory item(s):")
        for op in ops:
            print(f"   - {op.kind}: [{op.memory_item.kind}] {op.memory_item.content}")
        if not ops:
            raise RuntimeError("Foundry accepted the update but extracted nothing")

        step = "read it back (search_memories)"
        print("2. Reading it back with search_memories...")
        found = await client.beta.memory_stores.search_memories(
            store_name(), scope=test_scope,
            items=[{"role": "user", "type": "message", "content": "How should the weekly report end?"}],
        )
        contents = [m.memory_item.content for m in found.memories]
        for c in contents:
            print(f"   - {c}")
        if not contents:
            raise RuntimeError("search returned nothing for the memory just written")
        if any("sample memory content" in c.lower() for c in contents):  # what East US returned
            raise RuntimeError("search returned placeholder items, not the memory just written")
        print("\nSELF-TEST PASS: this project stores and recalls memories.")
        return True
    except Exception as e:
        print(f"\nSELF-TEST FAIL at step '{step}': {type(e).__name__}: {e}")
        print(f"Likely cause: {likely_cause(str(e))}")
        return False
    finally:
        try:
            await client.beta.memory_stores.delete_scope(store_name(), scope=test_scope)
            print(f"(test scope '{test_scope}' deleted; the demo's memories were not touched)")
        except Exception:
            pass
