# Promotion runbook — from UI clicks to versioned code

How something built by hand in the Databricks UI becomes a versioned, reviewable asset that deploys to dev, test and prod automatically.

This is the practical answer to Domain 5's objectives, and it's where the interesting edges live.

---

## The shape of it

```
   Developer                    CI/CD                      Environments
   ─────────                    ─────                      ────────────

  Git Folder                 on PR:
  (own folder,        ┌──► bundle validate ──► bundle plan
   feature branch)    │
       │              │
       ▼              │      on merge to main:
  Commit & Push       │   ┌──► bundle deploy -t dev  ──────► DEV
       │              │   │
       ▼              │   ├──► bundle deploy -t test ──────► TEST
  Pull Request  ──────┘   │        │
       │                  │        └──► smoke tests
       ▼                  │
  Merge to main ──────────┘
                          └──► bundle deploy -t prod ──────► PROD
                               (service principal, mode: production)
```

**The same `databricks.yml` and the same source code deploy to all three.** Only `--target` changes — and with it the variables, deployment mode, workspace host and run-as identity.

---

## Part 1 — Adopting something that already exists in the UI

The common real-world case: someone built a job or pipeline by clicking, it works, and now it needs to be in Git without being recreated from scratch.

### Step 1 — Capture it as YAML

```bash
cd lakehouse

# Find the ID in the URL:  /jobs/123456789
databricks bundle generate job --existing-job-id 123456789

# Or a pipeline
databricks bundle generate pipeline --existing-pipeline-id abcd-1234-efgh
```

This writes a resource YAML file plus any referenced notebooks into your bundle. Review it — generated YAML carries a lot of defaults you probably want to trim, and hardcoded IDs you'll want to replace with variables.

### Step 2 — Bind it, don't recreate it ⭐

```bash
databricks bundle deployment bind ingestion_lab 123456789 --target dev
```

**This is the step people miss.** Without `bind`, the next `bundle deploy` creates a *second*, parallel job — leaving the original orphaned, still running on its schedule, and now competing with the new one.

`bind` links the bundle-defined resource to the existing workspace resource, "preserving existing data while bringing resources under bundle management". Run history and permissions survive.

To reverse it:

```bash
databricks bundle deployment unbind ingestion_lab --target dev
```

### Step 3 — Parameterize for multiple environments

Generated YAML hardcodes whatever dev used. Replace those values with variables so the same definition works everywhere:

```yaml
# before
catalog: lakehouse_dev
warehouse_id: abc123def456

# after
catalog: ${var.catalog}
warehouse_id: ${var.warehouse_id}
```

Then supply each target's values in `databricks.yml` under `targets.<name>.variables`.

### Step 4 — Deploy onward

```bash
databricks bundle validate --target test
databricks bundle deploy   --target test
```

---

## Part 2 — ⚠️ The connection gap

**UC connections cannot be deployed by a bundle.**

Verified against `bundle/schema/jsonschema.json` in `databricks/cli`: **33 resource types** exist — `catalogs`, `schemas`, `volumes`, `jobs`, `pipelines`, `sql_warehouses`, `external_locations`, `secret_scopes`, `clusters`, `instance_pools`, `dashboards`, `registered_models`, … — and **none of them is `connections`**.

This matters because **both** Lakeflow Connect managed connectors and UC JDBC connections depend on one. The *pipeline* that uses a connection is fully bundleable. The *connection itself* is not.

### ⚠️ Ordering is a hard dependency

A pipeline whose `connection_name` doesn't resolve **fails to deploy**. So:

```
connections/bootstrap-connections.sh <target>    ←  FIRST
databricks bundle deploy --target <target>       ←  THEN
```

This is wired into [`../ci/github-actions-deploy.yml`](../ci/github-actions-deploy.yml) as a step before `bundle deploy`.

### Six ways to create a connection — the UI is not the only one

| # | Method | Command / resource | Idempotent? | Fit |
|---|---|---|---|---|
| 1 | **Databricks CLI** | `databricks connections create --json @f.json` | With get-first | ✅ **dev/test CI** |
| 2 | **Terraform** | `databricks_connection` | Yes, real state | ✅ **prod** |
| 3 | **REST API** | `POST /api/2.1/unity-catalog/connections` | With get-first | Custom tooling |
| 4 | **SQL** | `CREATE CONNECTION IF NOT EXISTS …` | Yes | Notebook / job task |
| 5 | **SDK** | `w.connections.create(...)` | With get-first | Apps |
| 6 | **UI** | Catalog Explorer → External Data | n/a | Exploration only |

**Recommendation: Terraform for prod, the CLI script for dev/test.** Production connections hold real credentials and change rarely — they deserve state management and an audit trail. Dev/test connections are disposable, so the lighter path is fine.

### Naming across environments

Name connections **per environment** and point a bundle *variable* at the right one per target. The bundle then references only the name — never the credentials:

```yaml
targets:
  dev:  { variables: { salesforce_connection: salesforce_dev } }
  test: { variables: { salesforce_connection: salesforce_test } }
  prod: { variables: { salesforce_connection: sfdc_production_readonly } }
```

Note prod deliberately breaks the convention — real production connections are usually named by a platform team before your project exists. If your naming *is* consistent, derive it instead: `default: salesforce_${bundle.target}`.

Full detail, templates and the working script: [`../connections/README.md`](../connections/README.md).

---

## Part 3 — What changes between dev and prod

Only two deployment modes exist. "test" is a *target*, not a third mode.

| | `mode: development` | `mode: production` |
|---|---|---|
| Name prefix | **`[dev <user>]`** | none |
| Tags | `dev` tag added | none |
| Pipelines | `development: true` | validated **`development: false`** |
| **Schedules & triggers** | ⚠️ **ALL PAUSED** | active |
| Concurrent runs | allowed | per configuration |
| `--cluster-id` override | **allowed** | ⚠️ **NOT allowed** |
| Deployment lock | disabled | enabled |
| Git branch check | no | **yes** (`--force` overrides) |
| Identity | current user | **service principal recommended** |

Two consequences worth internalizing:

**Schedules are paused in dev.** Deploying to dev cannot accidentally start running things. If a dev job "isn't running on schedule", this is why — not a bug.

**Production mode without a service principal** additionally validates that `artifact_path`, `file_path`, `root_path` and `state_path` are *not* user-specific, and that `run_as` and `permissions` are explicitly defined. That's why the prod target in `databricks.yml` sets a shared `root_path`.

---

## Part 4 — Variable precedence

When the same variable is set in several places, highest wins:

```
1. --var CLI flag                                  ← highest
2. BUNDLE_VAR_<name> environment variable
3. .databricks/bundle/<target>/variable-overrides.json
4. targets.<target>.variables
5. the variable's `default`                        ← lowest
```

CI typically uses **4** for anything stable and **1** for per-run overrides.

---

## Part 5 — Commands

```bash
# Always first. Catches syntax errors AND unresolved variables, offline.
databricks bundle validate --target dev

# Preview what would change, without changing it. Great on PRs.
databricks bundle plan --target prod

# Deploy. --auto-approve is REQUIRED in CI (nothing can answer a prompt).
databricks bundle deploy --target prod --auto-approve

# Run a resource by its key
databricks bundle run ingestion_lab --target dev

# Adopt existing workspace resources
databricks bundle generate job --existing-job-id 123456789
databricks bundle deployment bind ingestion_lab 123456789 --target dev

# Tear down everything this bundle deployed
databricks bundle destroy --target dev
```

Flags that matter:

| Flag | Purpose |
|---|---|
| `-t, --target` | Which environment |
| `--auto-approve` | Skip prompts — **required in CI** |
| `--force` | Override the production-mode Git branch check |
| `-c, --cluster-id` | Override compute — **development mode only** |
| `--var` | Override a variable (highest precedence) |
| ⚠️ `--select` | Deploy specific resources — *"not recommended for production"* |

---

## Part 6 — Authentication

**Use a service principal, not user credentials.** Better still, **workload identity federation** — GitHub mints a short-lived OIDC token, the CLI exchanges it for a Databricks OAuth token, and **no long-lived secret is ever stored**. Databricks says it "eliminates the need to manage and rotate Databricks secrets such as personal access tokens and Databricks OAuth client secrets."

That's what [`../ci/github-actions-deploy.yml`](../ci/github-actions-deploy.yml) now uses:

```yaml
permissions:
  id-token: write            # lets GitHub mint the OIDC token
env:
  DATABRICKS_AUTH_TYPE: github-oidc
  DATABRICKS_HOST:      ...
  DATABRICKS_CLIENT_ID: ...  # no DATABRICKS_CLIENT_SECRET
```

### ⭐ Use separate principals for deploying and for writing data

This connects to Domain 7's guidance that `MODIFY` on production tables belongs **exclusively to service principals**, not users — but go one step further and split the automation identities too:

| Principal | Does | Gets |
|---|---|---|
| **CI/CD** (one per environment) | Deploys jobs, pipelines, schemas | `CAN MANAGE` on resources · ⚠️ **no `MODIFY` on any table** |
| **ETL** (one per medallion layer) | Runs the pipelines, writes the data | `MODIFY` on its own layer, `SELECT` upstream · set via `run_as` |

A compromised CI/CD principal can then redeploy your pipelines — bad — but cannot silently rewrite the gold layer. Keeping deploy rights and data rights in different principals means one breach doesn't hand over both.

> Full persona breakdown, auth-method comparison and provisioning sequence: [`../../deep-dives/02-auth-and-access.md`](../../deep-dives/02-auth-and-access.md)

---

## Common failures

| Symptom | Cause |
|---|---|
| Deploy created a **duplicate** job | Forgot `bundle deployment bind` after `generate` |
| Dev jobs never run on schedule | **Expected** — development mode pauses all schedules |
| `bundle validate --target prod` fails on paths | Production mode requires non-user-specific paths, or a service principal |
| Deploy fails on the Git branch check | Wrong branch, or use `--force` |
| `--cluster-id` ignored/rejected | Not permitted in production mode |
| Pipeline deploys but can't reach its source | The **connection** wasn't created — it isn't part of the bundle |
| Variable resolves to a literal `${var.x}` | Typo'd name; `bundle validate --output json` shows resolution |

---

## Study notes

- [`../../de-associate/05-cicd/01-git-folders.md`](../../de-associate/05-cicd/01-git-folders.md) — branches, Commit & Push, PRs
- [`../../de-associate/05-cicd/04-variables-overrides.md`](../../de-associate/05-cicd/04-variables-overrides.md) — precedence, lookups
- [`../../de-associate/05-cicd/05-targets-modes.md`](../../de-associate/05-cicd/05-targets-modes.md) — dev vs. production mode
- [`../../de-associate/05-cicd/06-cli-commands.md`](../../de-associate/05-cicd/06-cli-commands.md) — the full command set
