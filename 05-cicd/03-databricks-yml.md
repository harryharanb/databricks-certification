# 5.3 — `databricks.yml` Structure ⭐

> **Objectives:** environment-specific configuration · packaging and promoting workspace assets.

> ⭐ **A bundle requires exactly one `databricks.yml` configuration file at the project root.** "Bundle configuration is expressed in **YAML**."

---

## Top-level mappings ⭐

| Mapping | Purpose |
|---|---|
| ⭐ **`bundle`** *(required)* | Core bundle identity and settings |
| ⭐ **`variables`** | Reusable values (→ `04-variables-overrides.md`) |
| ⭐ **`workspace`** | Workspace connectivity and storage paths |
| ⭐ **`resources`** | ⭐ **The Databricks objects you're deploying** |
| ⭐ **`targets`** | ⭐ **Environment-specific deployments** (→ `05-targets-modes.md`) |
| **`include`** | Pull in additional config files via **glob patterns** |
| **`sync`** | Which files sync to the workspace |
| **`artifacts`** | Build artifacts (e.g. Python wheels) |
| **`permissions`** | Access control applied to resources |
| **`run_as`** | ⭐ **The identity that runs the resources** |
| **`scripts`** | Executable scripts for automation |

---

## `bundle` (required) ⭐

```yaml
bundle:
  name: my_etl_project
  databricks_cli_version: ">=0.230.0"
```

| Field | Purpose |
|---|---|
| ⭐ **`name`** | **Required** identifier for the bundle |
| `databricks_cli_version` | Pins the CLI version |
| `cluster_id` | Optional cluster reference |
| `deployment` | Additional deployment configuration (e.g. `lock.enabled`) |
| ⭐ **`git`** | **Origin URL and branch tracking** — used by production-mode branch validation |

---

## `resources` ⭐

Declares the objects the bundle manages, each under a **unique key**:

```yaml
resources:
  jobs:
    daily_etl:
      name: daily_etl
      tasks:
        - task_key: ingest
          notebook_task:
            notebook_path: ./src/ingest.py
      schedule:
        quartz_cron_expression: "0 0 6 * * ?"
        timezone_id: UTC

  pipelines:
    bronze_to_silver:
      name: bronze_to_silver
      libraries:
        - notebook:
            path: ./src/transform.py
      target: ${var.catalog}.silver
```

Resource types include **jobs, pipelines, clusters, dashboards**, model serving endpoints, MLflow experiments and models.

> ⭐ **The resource key** (`daily_etl`, `bronze_to_silver`) is what you reference in `databricks bundle run <key>` and `databricks bundle deployment bind <key>`.

---

## `targets` ⭐⭐

Environment-specific deployments. **Each target overrides top-level settings.**

```yaml
targets:
  dev:
    mode: development
    default: true
    workspace:
      host: https://dev.cloud.databricks.com

  test:
    mode: development
    workspace:
      host: https://test.cloud.databricks.com

  prod:
    mode: production
    workspace:
      host: https://prod.cloud.databricks.com
    run_as:
      service_principal_name: etl-sp
```

> ⭐⭐ **"One and only one of these targets can be set to `default: true`."**

Full detail in `05-targets-modes.md`.

---

## `workspace`

```yaml
workspace:
  host: https://my-workspace.cloud.databricks.com
  root_path: /Workspace/Users/${workspace.current_user.userName}/.bundle/${bundle.name}
```

| Field | Purpose |
|---|---|
| **`host`** | Workspace URL |
| **`profile`** | ⭐ **Authentication profile** (from the CLI config) |
| **`artifact_path`, `resource_path`, `root_path`, `state_path`** | Storage locations |

> ⭐ In **production mode without a service principal**, the CLI validates that `artifact_path`, `file_path`, `root_path`, and `state_path` are **not user-specific**.

---

## `run_as`

Specifies the **execution identity**:

```yaml
run_as:
  service_principal_name: etl-service-principal
# or
run_as:
  user_name: someone@example.com
```

> ⭐ **Databricks recommends service principals for production deployments** (`07-cicd-workflow.md`).

---

## `include`

Splits configuration across files using **glob patterns** — keeps `databricks.yml` readable:

```yaml
include:
  - resources/*.yml
```

---

## `permissions`

Applied to the bundle's resources:

```yaml
permissions:
  - level: CAN_MANAGE
    group_name: data-engineering
  - level: CAN_VIEW
    group_name: analysts
```

Principals: **`group_name`, `user_name`, `service_principal_name`**.

> ⭐ In **production mode without a service principal**, `run_as` and `permissions` must be **explicitly defined**.

---

## `sync` and `artifacts`

```yaml
sync:
  include:
    - ./src/**
  exclude:
    - ./tests/**

artifacts:
  my_wheel:
    type: whl
    build: python setup.py bdist_wheel
```

---

## A minimal complete bundle ⭐

```yaml
bundle:
  name: retail_etl

variables:
  catalog:
    description: Target catalog
    default: dev_catalog

resources:
  jobs:
    daily_etl:
      name: daily_etl
      tasks:
        - task_key: transform
          notebook_task:
            notebook_path: ./src/transform.py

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
    run_as:
      service_principal_name: etl-sp
```

> ⭐⭐ **This is the shape to recognize:** one `resources` block defining the job **once**, and `targets` supplying the **per-environment differences**. That's "promoting the same codebase across dev, test, and prod."

---

## 🔑 Remember

- ⭐ **Exactly one `databricks.yml` at the project root**; configuration is **YAML**
- ⭐ **`bundle` is required**, and **`bundle.name` is required** within it
- ⭐ Key mappings: **`bundle` · `variables` · `workspace` · `resources` · `targets`**
- ⭐ **`resources`** declares jobs, pipelines, dashboards, models — each under a **unique key** used by `bundle run`
- ⭐⭐ **`targets`** define environments and **override top-level settings**
- ⭐⭐ **Only ONE target can have `default: true`**
- **`include`** merges extra config files via **glob patterns**
- **`run_as`** takes **`user_name`** or **`service_principal_name`**
- **`permissions`** takes `group_name` / `user_name` / `service_principal_name` with a `level`
- ⭐ `bundle.git` tracks **origin URL and branch** — used by production-mode branch validation
- ⭐ In production mode without a service principal: **paths must not be user-specific**, and **`run_as` + `permissions` must be explicit**
