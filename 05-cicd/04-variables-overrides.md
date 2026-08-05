# 5.4 — Variables & Overrides ⭐⭐

> **Objective:** Understand **environment-specific configuration** using **Automation Bundle variables and overrides** while **promoting the same codebase across dev, test, and prod targets**.

This objective is *entirely* about variables and overrides. Study it closely.

---

## Two kinds of dynamic values ⭐

| | **Substitutions** | **Custom variables** |
|---|---|---|
| Syntax | ⭐ **`${bundle.name}`, `${workspace.…}`** | ⭐ **`${var.<name>}`** |
| Source | ⭐ **Built-in** — bundle/workspace/resource context | ⭐ **You declare them** in `variables:` |
| Purpose | Reference deployment context | Environment-specific configuration |

Both enable "**dynamic retrieval of values so that settings can be determined at the time a bundle is deployed and run**."

---

## Substitutions ⭐

Built-in values that change with deployment context:

| Substitution | Returns |
|---|---|
| ⭐ **`${bundle.name}`** | The bundle identifier |
| ⭐ **`${bundle.target}`** | ⭐ **The deployment target** (dev/test/prod) |
| ⭐ **`${workspace.current_user.userName}`** | The authenticated user |
| `${workspace.current_user.short_name}` | Short username (used in dev-mode prefixes) |
| ⭐ **`${resources.jobs.<job-name>.id}`** | A deployed resource's ID |

```yaml
workspace:
  root_path: /Workspace/Users/${workspace.current_user.userName}/.bundle/${bundle.name}
```

> ⭐ **`${bundle.target}`** is the workhorse for environment-aware naming — e.g. `catalog: ${bundle.target}_catalog`.

---

## Custom variables ⭐

### Declaring

```yaml
variables:
  my_cluster_id:
    description: The ID of an existing cluster.
    default: 1234-567890-abcde123
  my_notebook_path:
    description: The path to an existing notebook.
    default: ./hello.py
```

Fields: **`description`**, **`default`**, **`lookup`**, **`type`**.

### Referencing ⭐

```yaml
existing_cluster_id: ${var.my_cluster_id}
notebook_path: ${var.my_notebook_path}
```

> ⭐ **The reference prefix is `var.`** — `${var.my_cluster_id}`, not `${my_cluster_id}`.

---

## ⭐⭐ Precedence order — memorize this

Values can be set five ways. **In precedence order (highest first):**

| # | Method | Syntax |
|---|---|---|
| ⭐ **1** | **CLI flag** | `--var="my_cluster_id=1234-567890-abcde123"` |
| **2** | **Environment variable** | `BUNDLE_VAR_my_cluster_id=value` |
| **3** | **`variable-overrides.json`** | `.databricks/bundle/<target>/variable-overrides.json` |
| ⭐ **4** | **Per-target configuration** | in `targets.<target>.variables` |
| **5** | **Default value** | in the variable definition |

```
CLI flag  >  env var  >  variable-overrides.json  >  per-target  >  default
   (most specific wins)                                    (fallback)
```

> ⭐⭐ **The `--var` CLI flag beats everything**, and the **`default` is the last resort**. Note the environment variable prefix: **`BUNDLE_VAR_`**.

### Per-target override — the core pattern ⭐⭐

```yaml
variables:
  catalog:
    description: Target catalog
    default: dev_catalog

targets:
  dev:
    variables:
      catalog: dev_catalog
  test:
    variables:
      catalog: test_catalog
  prod:
    variables:
      catalog: prod_catalog
```

> ⭐⭐ **This is exactly what objective 2 describes.** One job definition, three catalogs, selected by `--target`.

---

## Complex variables ⭐

For **non-string** types, set **`type: complex`**:

```yaml
variables:
  my_cluster:
    type: complex
    default:
      spark_version: '13.2.x-scala2.11'
      num_workers: 2
```

> ⭐ Without `type: complex`, a variable is treated as a **string**. This is how you parameterize a whole cluster spec per environment — small in dev, large in prod.

---

## Lookup variables ⭐

Retrieve an **object's ID by its name**, resolved at deploy time:

```yaml
variables:
  my_cluster_id:
    lookup:
      cluster: '12.2 shared'
```

### Supported lookup types ⭐

`alert` · `cluster_policy` · **`cluster`** · `dashboard` · `instance_pool` · **`job`** · `metastore` · `notification_destination` · **`pipeline`** · `query` · **`service_principal`** · **`warehouse`**

> ⭐ **Why lookups matter:** the same warehouse or cluster has a **different ID in each workspace**. A lookup lets you reference it **by name**, so the same YAML resolves correctly in dev, test, and prod. That's environment-specific configuration without hardcoding IDs.

---

## Validating substitutions ⭐

```bash
databricks bundle validate --output json
```

Verifies that substitutions and variables resolve as expected.

> ⭐ **`validate` is how you check variable resolution before deploying** — objective 4 names "validate" explicitly.

---

## Putting it together

```yaml
bundle:
  name: retail_etl

variables:
  catalog:
    description: Target catalog for outputs
    default: dev_catalog
  warehouse_id:
    lookup:
      warehouse: shared-sql-warehouse
  job_cluster:
    type: complex
    default:
      spark_version: "15.4.x-scala2.12"
      num_workers: 2

resources:
  jobs:
    daily_etl:
      name: daily_etl_${bundle.target}
      tasks:
        - task_key: transform
          notebook_task:
            notebook_path: ./src/transform.py
          new_cluster: ${var.job_cluster}

targets:
  dev:
    mode: development
    default: true
    variables:
      catalog: dev_catalog

  prod:
    mode: production
    variables:
      catalog: prod_catalog
      job_cluster:
        spark_version: "15.4.x-scala2.12"
        num_workers: 8
```

> ⭐ Note three techniques at once: **substitution** in the job name, a **complex variable** overridden per target, and a **lookup** for a workspace-specific ID.

---

## 🔑 Remember

- ⭐ **Substitutions = built-in** (`${bundle.target}`, `${workspace.current_user.userName}`) · **Custom variables = `${var.<name>}`**
- ⭐ Declare under **`variables:`** with `description`, `default`, `lookup`, `type`
- ⭐⭐ **Precedence: `--var` CLI flag > `BUNDLE_VAR_` env var > `variable-overrides.json` > per-target > default**
- ⭐ `variable-overrides.json` lives at **`.databricks/bundle/<target>/`**
- ⭐⭐ **Per-target `variables:` blocks are the standard dev/test/prod override mechanism**
- ⭐ **`type: complex`** for non-string values (e.g. a whole cluster spec)
- ⭐ **`lookup:`** resolves an **object ID by name** — essential because IDs differ per workspace
- Lookup types include **cluster, job, pipeline, warehouse, service_principal, metastore, dashboard, query, alert, instance_pool, cluster_policy, notification_destination**
- ⭐ **`databricks bundle validate --output json`** verifies variable/substitution resolution
