# Configuration Guide: Procedural Memory Demo

How to set up Azure and your machine to run the [first demo](first_demo_plan.md) (`demo/demo.py`).

## Values used for this demo

| Setting | Value |
|---------|-------|
| Subscription | Azure subscription 1 |
| Resource group | `rg-self-improving-reporter` (new, dedicated to this demo) |
| Foundry resource name | `sir-foundry-demo` |
| Region | East US |
| Application Insights | `appi-sir-foundry-demo-2437` (new, created with the resource) |
| Default project name | `rg-self-improving-reporter-proj` |
| Model deployment | `gpt-4.1-mini` (Global Standard) |
| Project endpoint | `https://sir-foundry-demo.services.ai.azure.com/api/projects/rg-self-improving-reporter-proj` (confirm on the project's Overview page) |

The resource group, Foundry resource and project are separate from any existing Foundry project, so the demo can be deleted cleanly by deleting the resource group.

---

## 1. Create the Foundry resource and project

1. In the Azure portal, open **Microsoft Foundry** and click **Create a Foundry resource**.
2. **Basics** tab:
   - **Subscription:** Azure subscription 1
   - **Resource group:** *Create new* → `rg-self-improving-reporter`
   - **Name:** `sir-foundry-demo` (must be globally unique)
   - **Region:** East US
   - **Application Insights:** keep the new one it proposes. It enables agent tracing, which is useful to show tool calls during the demo.
   - **Default project name:** `rg-self-improving-reporter-proj`
3. Leave the other tabs at their defaults. Click **Review + create**, then **Create**. It takes about 2 minutes.

## 2. Deploy the model

1. Open the resource and click **Go to Foundry portal**.
2. In the project, open **Models + endpoints** → **Deploy model** → `gpt-4.1-mini`.
3. Deployment type **Global Standard**, deployment name `gpt-4.1-mini`, then **Deploy**.

## 3. Check access

Access control (IAM) is not a separate service, so searching "access control" in the portal only finds unrelated items such as *Billing access control*. It is a page inside each resource:

1. In the portal's top search bar, search for `sir-foundry-demo` and open the Foundry resource (type *Foundry*).
2. In its left menu, click **Access control (IAM)** → **Check access** → **View my access**, and confirm your account has the **Foundry User** role. The Azure **Owner** role alone is not enough: it manages the resource but has no data actions, so it cannot call models or run agents.
3. If it is missing: **+ Add** → **Add role assignment** → search *Foundry User* → **Next** → **+ Select members** → your account → **Review + assign**. It can take a few minutes to apply.

About the role (source: [Role-based access control for Microsoft Foundry](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry), updated 2026-11-18):

- **Foundry User** is the least-privilege role for developers building and testing agents programmatically. It was previously named **Azure AI User**; the role ID and permissions did not change, and some screens may still show the old name while the rename rolls out.
- When you create the resource from the portal and are allowed to assign roles (for example, Owner on the subscription), the portal assigns **Foundry User** to you automatically. It is not automatic when the resource is created from the CLI or SDK.
- Do not use **Azure AI Developer**: despite its name, it applies to Azure Machine Learning workspaces and Foundry hubs, not Foundry projects.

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
| Installed on create | `pip install -r demo/requirements.txt` (Agent Framework for Foundry, azure-identity, python-dotenv) |
| VS Code extensions | Python. Optional: install **Foundry Toolkit for VS Code** (published by Microsoft; it replaces the former AI Toolkit and Microsoft Foundry extensions) from the Extensions view to browse the project. The demo doesn't need it. |
| Machine type | 2-core is enough (the model runs in Foundry, not in the codespace) |

Steps:

1. **Add the two values as Codespaces secrets** (one time): GitHub → your profile **Settings** → **Codespaces** → **Secrets** → **New secret**. Create `FOUNDRY_PROJECT_ENDPOINT` and `FOUNDRY_MODEL`, and give each access to `schalafi/self-improving-reporter`. They become environment variables in the codespace, so no `.env` file is needed. (If you skip this, the codespace creation page asks for them, or you can create `demo/.env` inside the codespace.)
2. **Create the codespace:** on the repository page → **Code** → **Codespaces** → **Create codespace** on the demo branch (or `main` once merged). The first build takes a few minutes.
3. **Sign in to Azure** in the codespace terminal. A browser login can't redirect into a codespace, so use the device code:
   ```bash
   az login --use-device-code
   ```
4. **Run the demo:**
   ```bash
   cd demo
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

Edit `demo/.env`:

```
FOUNDRY_PROJECT_ENDPOINT=https://sir-foundry-demo.services.ai.azure.com/api/projects/rg-self-improving-reporter-proj
FOUNDRY_MODEL=gpt-4.1-mini
```

Neither value is a secret. Authentication uses your Azure CLI sign-in, so no API keys are stored. `.env` is git-ignored anyway.

## 6. Sign in and run (own machine)

```bash
az login                 # choose Azure subscription 1
python demo.py --reset   # --reset clears procedures.json for a clean demo
```

---

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| `KeyError: 'FOUNDRY_PROJECT_ENDPOINT'` | `.env` is missing or not in `demo/`. Copy `.env.example` and fill it in. |
| `401` / `PermissionDenied` | Assign the **Foundry User** role (step 3). Role changes can take a few minutes. |
| `DeploymentNotFound` | `FOUNDRY_MODEL` must match the deployment name in step 2 exactly. |
| `AzureCliCredential` error | Run `az login` again, and `az account set --subscription "Azure subscription 1"`. |

## Cleanup

Delete the resource group `rg-self-improving-reporter` to remove everything created for the demo.
