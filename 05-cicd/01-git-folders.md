# 5.1 — Databricks Git Folders ⭐

> **Objective:** Manage your code development workflow **within the Databricks workspace UI**, including **creating and switching between branches** in Databricks Git Folders (formerly Databricks Repos), **committing and pushing changes**, and **creating pull requests** using Databricks Git integration.

> ⚠️ **Renamed: Databricks Repos → Git Folders.** Both names may appear in answer choices.

---

## What Git Folders are

> "A **visual Git client and API** that integrates Git repositories within your workspace."

Enables development in notebooks and files while maintaining **version control, collaboration, and CI/CD practices** — all from the workspace UI.

---

## Supported Git providers ⭐

**GitHub · GitLab · Azure DevOps · Bitbucket · AWS CodeCommit**

---

## Setting up Git credentials ⭐

**Path:** **Settings → Linked accounts → Add Git credential** → select provider → enter email and PAT (or complete OAuth) → Save.

| Method | Detail |
|---|---|
| **Personal Access Token (PAT)** | The standard method |
| **OAuth** | Account linking, available for some providers |

### Key requirements ⭐

- ⭐ "To modify a public remote repository **or to work with private repositories**, configure Git credentials with **Write** permissions"
- ⚠️ **Azure DevOps does NOT support Microsoft Entra ID tokens** — you must use an **Azure DevOps personal access token**

### Credential limits ⭐

| Limit | Value |
|---|---|
| Per user | ⭐ **Maximum 10 Git credentials** |
| Per group per workspace | **Up to 10 Git credentials** |
| Default credential | **One per Git provider per user** |

Users can select a **specific credential for an individual Git folder**.

---

## Core operations ⭐

### Cloning

Via the UI: provide the **Git repository URL**, select the **provider**, name the folder, and optionally enable **sparse checkout**. Alternatively run `git clone` in the **web terminal**.

### Branches ⭐

- **Create** a new branch **with a specified base**
- **Switch** between branches — the interface displays "your **current working branch**" with a selector
- **View branch history**

### Commit & push ⭐

1. Add a **commit message**
2. Click ⭐ **"Commit & Push"** — a **single action** that commits and pushes to the remote

> ⭐ Note there's one combined button, not separate commit and push steps.

⭐ **"Notebook outputs aren't included in commits by default when notebooks are saved in source file formats."**

### Pull requests

Created **through the Git provider** via the Databricks Git integration — the workspace links out to the provider's PR interface.

---

## Advanced Git workflows

| Operation | Behavior |
|---|---|
| **Merge** | `git merge` combines commit histories. The interface **displays conflicting files** and offers **accept-either-version** or **manual edit** to resolve |
| **Rebase** | Applies commits on top of a target branch for **linear history**. ⚠️ **Rewrites history and requires force-pushing** — can disrupt collaborators |
| **Reset** | `git reset --hard` replaces branch contents with another branch's state. ⚠️ **You "lose all uncommitted and committed changes"** |

---

## ⭐ The collaboration rule

> "**Only one user performs Git operations on each Git folder**" — to avoid branch management issues.

**The recommended pattern:**
- ⭐ **Each team member gets their own Git folder**
- Each works in a **separate development branch**
- Share configurations via **copy-link** functionality

> ⭐ **This is a likely exam point.** Git folders are **not** shared workspaces — two people doing Git operations in the same folder will collide, because switching branches changes the files underneath everyone.

---

## The developer workflow ⭐

```
1. Clone repo into your own Git folder
2. Create a feature branch (from main)
3. Develop notebooks / files in the workspace UI
4. Commit & Push
5. Create a pull request (in the Git provider)
6. Review → merge to main
7. CI/CD deploys via bundles  →  see 07-cicd-workflow.md
```

---

## Other capabilities

- **Git CLI commands** via the web terminal
- **Service principal automation** for CI/CD
- **Terraform provisioning**
- **Private Git connectivity** (IP allowlists, private Git servers, serverless compute access)
- **Security:** KMS encryption, **Git URL allowlists**, access control, **audit logging, secrets detection**

---

## 🔑 Remember

- ⭐ **Git Folders = formerly Databricks Repos**; "a **visual Git client and API**" in the workspace
- ⭐ Providers: **GitHub · GitLab · Azure DevOps · Bitbucket · AWS CodeCommit**
- Credentials: **Settings → Linked accounts → Add Git credential**; **PAT** or **OAuth**
- ⭐ **Write permissions required** for private repos or to modify a public one
- ⚠️ **Azure DevOps requires an Azure DevOps PAT — Entra ID tokens are not supported**
- ⭐ **Max 10 Git credentials per user**; one default per provider
- ⭐ Operations: **clone (with optional sparse checkout) · create/switch branches · Commit & Push · merge · rebase · reset**
- ⭐ **"Commit & Push" is a single combined action**
- ⭐ **Notebook outputs are NOT included in commits by default** (source file format)
- **Pull requests are created through the Git provider** via the integration
- ⚠️ **Rebase rewrites history and needs force-push**; **`git reset --hard` loses all changes**
- ⭐⭐ **Only ONE user should perform Git operations per Git folder** — give **each team member their own folder** and their own branch
