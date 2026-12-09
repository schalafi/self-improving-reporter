# Lessons Learned

## Memory checklist: check, then test

1. **Check** the region supports Foundry Memory (rule below).
2. **Configure** permissions: your account and the **project's managed identity** both need **Foundry User** on the Foundry resource.
3. **Test** that memories are really stored before trusting a demo run (see the 2026-12-09 entry).

## Rule: check region availability before adopting a new feature

Before building on any new or preview feature (memory, models, tools, agent features), confirm it is available in the resource's region:

1. Read the region list on the feature's Microsoft Learn page.
2. For models, check [Foundry Models region availability](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure-region-availability) or run `az cognitiveservices model list --location <region>`.
3. Open the feature in the portal on the actual resource. A "Current region X does not support…" message means stop.
4. Check the feature's dependencies too (Memory needs chat and embedding models in the same region).

## 2026-12-07: Foundry Memory not available in East US

`sir-foundry-demo` was created in East US. Foundry Memory (preview) is not offered there: the portal showed "Current region East US does not support Memory stores" and the demo returned placeholder memories. Fix: a new resource in East US 2 (see the [supported regions](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-memory)). The failure was silent: reports were still produced, just without memory.

## 2026-12-09: Memory 401 on East US 2, and how we proved memory works

**Blocker:** saving memories failed with `401 Authentication` on the `gpt-4.1-mini` deployment. Foundry Memory calls the chat and embedding models as the **project's managed identity**, not as you.
**Fix:** turn on the project's system-assigned identity and give it **Foundry User** on the Foundry resource.

**How we tested it** (`python demo/demo.py --self-test`), instead of guessing from the reports:

1. Write one test fact into a separate scope, so real memories aren't touched.
2. Wait for Foundry to extract it, and check that it extracted something.
3. Read it back with `search_memories` (the call the agent uses) and check it isn't a placeholder.
4. Delete the test scope. Result: PASS or FAIL, with the step that failed and the likely cause.

East US failed at step 2 (nothing extracted). East US 2 passed once the identity had its role.
