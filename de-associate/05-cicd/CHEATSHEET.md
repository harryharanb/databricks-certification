# 🔁 Domain 5 — Pre-Exam Cheat Sheet

**10% · ~5 questions.** New section in May 2026. Read this in the last 5 minutes.

---

## Renames ⭐

| Old | New |
|---|---|
| **Databricks Repos** | **Git Folders** |
| **Databricks Asset Bundles (DABs)** | **Declarative Automation Bundles** |
| Delta Live Tables | Lakeflow Spark Declarative Pipelines |
| Workflows | Lakeflow Jobs |

---

## Git Folders ⭐

- ⭐ "A **visual Git client and API**" in the workspace
- Providers: ⭐ **GitHub · GitLab · Azure DevOps · Bitbucket · AWS CodeCommit**
- Credentials: **Settings → Linked accounts → Add Git credential**; **PAT** or **OAuth**
- ⭐ **Write permissions needed** for private repos
- ⚠️ **Azure DevOps: must use an Azure DevOps PAT — Entra ID tokens NOT supported**
- ⭐ **Max 10 Git credentials per user**
- ⭐ **"Commit & Push" is one combined action**
- ⭐ **Notebook outputs are NOT committed by default** (source format)
- PRs are created **through the Git provider**
- ⚠️ **Rebase rewrites history + needs force-push** · **`git reset --hard` loses everything**
- ⭐⭐ **Only ONE user per Git folder** — each developer gets their own folder and branch

---

## Bundles ⭐

- ⭐ **Infrastructure-as-code with YAML alongside source code**
- Brings **source control, code review, testing, CI/CD** to data/AI projects
- Packages: **infra config · notebooks/Python · resource definitions · unit & integration tests**
- ⭐ Deploys: **Lakeflow Jobs · Lakeflow Pipelines · dashboards · model serving endpoints · MLflow experiments & models**
- ⭐ **Exactly ONE `databricks.yml` at the project root**
- ⭐ **Notebook revision history is NOT source control** (recurring wrong answer)
- ⭐ **Git Folders = version code · Bundles = deploy resources**

### `databricks.yml` mappings

| Mapping | Purpose |
|---|---|
| ⭐ **`bundle`** *(required)* | `name` (required), `databricks_cli_version`, `git` |
| ⭐ **`variables`** | Reusable values |
| ⭐ **`resources`** | Jobs, pipelines, dashboards — each under a **unique key** |
| ⭐ **`targets`** | Environments; **override top-level settings** |
| `workspace` | `host`, `profile`, `*_path` |
| `include` | Extra config files via **glob** |
| `run_as` | `user_name` or **`service_principal_name`** |
| `permissions` | `level` + group/user/SP |
| `sync`, `artifacts`, `scripts` | Files, builds, automation |

⭐⭐ **Only ONE target can be `default: true`.**

---

## Variables & precedence ⭐⭐

- ⭐ **Substitutions (built-in):** `${bundle.name}` · ⭐ **`${bundle.target}`** · `${workspace.current_user.userName}` · `${resources.jobs.<name>.id}`
- ⭐ **Custom variables:** declared under `variables:`, referenced as ⭐ **`${var.<name>}`**
- Fields: `description`, `default`, `lookup`, `type`

### ⭐⭐ Precedence (highest → lowest)

```
1. --var CLI flag
2. BUNDLE_VAR_<name> env var
3. .databricks/bundle/<target>/variable-overrides.json
4. per-target  targets.<t>.variables
5. default
```

- ⭐ **`type: complex`** for non-string values (e.g. a cluster spec)
- ⭐ **`lookup:`** resolves an **object ID by name** — IDs differ per workspace
  Types: **cluster, job, pipeline, warehouse, service_principal**, metastore, dashboard, query, alert, instance_pool, cluster_policy, notification_destination
- ⭐ **`databricks bundle validate --output json`** verifies resolution

---

## Deployment modes ⭐⭐

| | **`development`** | **`production`** |
|---|---|---|
| Name prefix | ⭐ **`[dev <user>]`** | None |
| Tags | `dev` tag | None |
| Pipelines | `development: true` | ⭐ validated **`development: false`** |
| ⭐ **Schedules/triggers** | ⭐⭐ **PAUSED** | Active |
| Concurrent runs | Allowed | Per config |
| ⭐ **`--cluster-id` override** | ⭐ **Allowed** | ⭐⭐ **NOT allowed** |
| Deployment lock | Disabled | Enabled |
| Git branch check | No | ⭐ **Yes** (`--force` overrides) |
| Identity | Current user | ⭐ **Service principal recommended** |

- ⭐⭐ **Only TWO modes** — "test" is a *target*, not a mode
- ⭐ Prod without a service principal: **paths must not be user-specific**, **`run_as` + `permissions` explicit**
- ⭐ **`presets`**: `name_prefix`, `pipelines_development`, `trigger_pause_status`, `jobs_max_concurrent_runs`
- ⭐ **Precedence: resource-level > presets > mode defaults**
- Unpause one job in dev: **`schedule.pause_status: UNPAUSED`**

---

## CLI ⭐

- Wrapper around the **REST API**; ⭐ **1.0.0+ GA · 0.205–0.299 preview · ≤0.18 legacy/unsupported**

### ⭐⭐ The sequence

```bash
databricks bundle validate --target prod
databricks bundle plan     --target prod        # preview, no changes
databricks bundle deploy   --target prod --auto-approve
databricks bundle run      daily_etl --target prod
```

| Command | Purpose |
|---|---|
| ⭐ **`validate`** | Syntax + **variable resolution** |
| ⭐ **`deploy`** | Push to workspace |
| ⭐ **`run <key>`** | Execute a job/pipeline |
| **`plan`** | ⭐ **Preview without changing** |
| ⚠️ **`destroy`** | **Permanently removes** resources |
| **`init`** | New bundle from template |
| **`summary`** | Identity + deep links |
| **`schema`** | JSON Schema |
| **`sync`** | Local → remote (`--watch`) |
| ⭐ **`generate`** | Config **from existing resources** |
| ⭐ **`deployment bind`** | Link to existing resource, **preserving data** |

**Flags:** ⭐ **`-t/--target`** · ⭐ **`--auto-approve`** (CI) · ⭐ **`--force`** (Git branch check) · `-c/--cluster-id` (dev only) · `--fail-on-active-runs` · ⚠️ `--select` (not for production) · `-p/--profile` · `--var` · `-o/--output`

---

## CI/CD workflow ⭐

- ⭐ **Version → Code → Build → Deploy → Test → Run → Monitor**
- ⭐⭐ **Same codebase, same `databricks.yml`; only `--target` changes**
- ⭐⭐ **Service principals, not user credentials**
- ⭐ **Workload identity federation eliminates the need for Databricks secrets** — most secure
- Platforms: ⭐ **GitHub Actions (purpose-built action) · Azure DevOps · Jenkins**
- Best practices: **bundles as primary CI/CD tool · version all infra definitions · automate tests (pytest) · monitor production**

> ⭐ Official sample answer: *"Use **DABs** to define resources and code assets, **version them in Git**, and **promote deployments across environments** through automated CI/CD actions."*
