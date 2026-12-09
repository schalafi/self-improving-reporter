# Configuration Guide: Procedural Memory Demo

> **Foundry Memory is in public preview and only available in some regions.** East US is **not** one of them, so the resource must be in a supported region such as **East US 2**. Check region availability before adopting any new feature, see [Lessons Learned](lessons_learned.md). Supported regions (per [Memory in Foundry Agent Service](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-memory)): Australia East, Brazil South, Canada East, East US 2, France Central, Italy North, Japan East, Korea Central, North Central US, Norway East, South Africa North, South India, Sweden Central, Switzerland North, UAE North, UK South, West US, West US 2, West US 3.

How to set up Azure and your machine to run the [first demo](first_demo_plan.md) (`demo/demo.py`).

## Values used for this demo

| Setting | Value |
|---------|-------|
| Subscription | Azure subscription 1 |
| Resource group | `rg-self-improving-reporter` (new, dedicated to this demo) |
| Foundry resource name | `sir-foundry-eus2` (the old `sir-foundry-demo` is in East US and is retired) |
| Region | East US 2 (Foundry Memory is not available in East US) |
| Application Insights | new, created with the resource |
| Default project name | `sir-reporter-proj` |
| Chat model deployment | `gpt-4.1-mini` (Global Standard) |
| Embedding model deployment | `text-embedding-3-small` (needed by Foundry Memory) |
| Memory store | `reporter-memory`, scope `pm-weekly-report` (created by `demo.py`) |
| Project endpoint | `https://sir-foundry-eus2.services.ai.azure.com/api/projects/sir-reporter-proj` (confirm on the project's Overview page) |

The resource group, Foundry resource and project are separate from any existing Foundry project, so the demo can be deleted cleanly by deleting the resource group.

---

## 1. Create the Foundry resource and project

1. In the Azure portal, open **Microsoft Foundry** and click **Create a Foundry resource**.
2. **Basics** tab:
   - **Subscription:** Azure subscription 1
   - **Resource group:** *Create new* → `rg-self-improving-reporter`
   - **Name:** `sir-foundry-eus2` (must be globally unique)
   - **Region:** East US 2 (or another region that supports Foundry Memory, see the note at the top)
   - **Application Insights:** keep the new one it proposes. It enables agent tracing, which is useful to show tool calls during the demo.
   - **Default project name:** `sir-reporter-proj`
3. Leave the other tabs at their defaults. Click **Review + create**, then **Create**. It takes about 2 minutes.

## 2. Deploy the model

1. Open the resource and click **Go to Foundry portal**.
2. In the project, open **Models + endpoints** → **Deploy model** → `gpt-4.1-mini`.
3. Deployment type **Global Standard**, deployment name `gpt-4.1-mini`, then **Deploy**.
4. Repeat for the embedding model: **Deploy model** → `text-embedding-3-small`, deployment name `text-embedding-3-small`. Foundry Memory uses it to find relevant memories.

The memory store itself is created by `demo.py` on the first run (procedural memory turned on), so the only other portal setup for memory is the project identity role at the end of step 3.

## 3. Check access

Access control (IAM) is not a separate service, so searching "access control" in the portal only finds unrelated items such as *Billing access control*. It is a page inside each resource:

1. In the portal's top search bar, search for `sir-foundry-eus2` and open the Foundry resource (type *Foundry*).
2. In its left menu, click **Access control (IAM)** → **Check access** → **View my access**, and confirm your account has the **Foundry User** role. The Azure **Owner** role alone is not enough: it manages the resource but has no data actions, so it cannot call models or run agents.
3. If it is missing: **+ Add** → **Add role assignment** → search *Foundry User* → **Next** → **+ Select members** → your account → **Review + assign**. It can take a few minutes to apply.

About the role (source: [Role-based access control for Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry), updated 2026-11-18):

- **Foundry User** is the least-privilege role for developers building and testing agents programmatically. It was previously named **Azure AI User**; the role ID and permissions did not change, and some screens may still show the old name while the rename rolls out.
- When you create the resource from the portal and are allowed to assign roles (for example, Owner on the subscription), the portal assigns **Foundry User** to you automatically. It is not automatic when the resource is created from the CLI or SDK.
- Do not use **Azure AI Developer**: despite its name, it applies to Azure Machine Learning workspaces and Foundry hubs, not Foundry projects.

**The project needs a role too.** Foundry Memory calls the models as the project's managed identity. In the project, turn on **Resource Management → Identity → System assigned**, then give that identity **Foundry User** on the Foundry resource (same IAM page, *Assign access to: Managed identity*). Without it, saving memories fails with `401`.

## 4. Copy the project endpoint

On the project's **Overview** page in the Foundry portal, copy the **project endpoint**. It has the form:

```
https://<resource-name>.services.ai.azure.com/api/projects/<project-name>
```

## 5a. Option A: GitHub Codespaces (no local setup)

The repository has a dev container (`.devcontainer/devcontainer.json`):

| Item | Value |
|------|-------|
| Base image | `mcr.microsoft.com/devcontainers/python:1-3.12-bookworm` (Debian, Python 3.12) |
| Features | Azure CLI |
| Run on create | `pip install -r demo/requirements.txt` (Agent Framework for Foundry, azure-identity, python-dotenv), then copy `demo/.env.example` to `demo/.env` |
| VS Code extensions | Python. Optional: install **Foundry Toolkit for VS Code** (published by Microsoft; it replaces the former AI Toolkit and Microsoft Foundry extensions) from the Extensions view to browse the project. The demo doesn't need it. |
| Machine type | 2-core is enough (the model runs in Foundry, not in the codespace) |

Steps:

1. **Create the codespace:** on the repository page → **Code** → **Codespaces** → **Create codespace** on the demo branch (or `main` once merged). The first build takes a few minutes.
2. **Fill in `demo/.env`.** The codespace creates it from `.env.example`; open it and set the two values from [step 5c](#5c-the-env-file).
3. **Sign in to Azure** in the codespace terminal. A browser login can't redirect into a codespace, so use the device code:
   ```bash
   az login --use-device-code
   ```
4. **Run the demo:**
   ```bash
   cd demo
   python demo.py --self-test   # expect PASS first
   python demo.py --reset
   ```

Codespaces usage counts against your GitHub account's free monthly hours. Stop the codespace when you're done.

## 5b. Option B: Your own machine


Prerequisites: Python 3.10+, [Azure CLI](https://learn.microsoft.com/cli/azure/install-azure-cli), and optionally VS Code with the **Foundry Toolkit for VS Code** extension.

```bash
cd demo
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Then fill in `demo/.env` as described in [5c](#5c-the-env-file).

## 5c. The .env file

All configuration lives in one file, `demo/.env`, so the project moves to any computer (or a codespace) the same way: clone the repo, copy `.env.example` to `.env`, fill in the values.

```
FOUNDRY_PROJECT_ENDPOINT=https://<resource-name>.services.ai.azure.com/api/projects/<project-name>
FOUNDRY_MODEL=gpt-4.1-mini
FOUNDRY_EMBEDDING_MODEL=text-embedding-3-small
# Optional
MEMORY_STORE_NAME=reporter-memory
MEMORY_SCOPE=pm-weekly-report
```

- `demo.py` always reads `demo/.env`, whatever folder you run it from.
- Neither value is a secret: authentication uses your Azure CLI sign-in, so no API keys are stored.
- `.env` is git-ignored, so it is never committed. On a new computer, create it again from `.env.example` (or copy your existing one).

## 6. Sign in and run (own machine)

```bash
az login                    # choose Azure subscription 1
python demo.py --self-test  # first: proves memories are stored and recalled (expect PASS)
python demo.py --reset      # the demo, starting with an empty memory scope
```

---

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| `KeyError: 'FOUNDRY_PROJECT_ENDPOINT'` | `.env` is missing or not in `demo/`. Copy `.env.example` and fill it in. |
| `401` / `PermissionDenied` | Assign the **Foundry User** role (step 3). Role changes can take a few minutes. |
| `401 Authentication` on a model deployment during the memory update | The project's managed identity has no access: give it **Foundry User** on the resource (end of step 3). |
| `DeploymentNotFound` | `FOUNDRY_MODEL` and `FOUNDRY_EMBEDDING_MODEL` must match the deployment names in step 2 exactly. |
| Memory store errors (404 on `memory_stores`, feature not available) | The resource is in a region without Foundry Memory. Create it in East US 2 or another supported region. |
| "FOUNDRY MEMORY: what was learned" stays empty | Extraction runs in the background and can take a minute. Re-run without `--reset` to check, or look at the store in the Foundry portal. |
| `AzureCliCredential` error | Run `az login` again, and `az account set --subscription "Azure subscription 1"`. |

## Cleanup

Delete the resource group `rg-self-improving-reporter` to remove everything created for the demo.
