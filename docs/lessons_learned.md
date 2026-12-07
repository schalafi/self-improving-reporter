# Lessons Learned

## Rule: check region availability before adopting a new feature

Before building on any new or preview feature (memory, models, tools, agent features), confirm it is available in the resource's region:

1. Read the region list on the feature's Microsoft Learn page.
2. For models, check [Foundry Models region availability](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure-region-availability) or run `az cognitiveservices model list --location <region>`.
3. Open the feature in the portal on the actual resource. A "Current region X does not support…" message means stop.
4. Check the feature's dependencies too (Memory needs chat and embedding models in the same region).

## 2026-12-07: Foundry Memory not available in East US

`sir-foundry-demo` was created in East US. Foundry Memory (preview) is not offered there: the portal showed "Current region East US does not support Memory stores" and the demo returned placeholder memories. Fix: a new resource in East US 2 (see the [supported regions](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-memory)).
