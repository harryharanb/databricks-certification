# 5.5 — Targets & Deployment Modes ⭐⭐

> **Objectives:** environment-specific configuration across **dev, test, and prod targets** · **promoting** assets across environments.

**The dev/prod mode behaviors are the most enumerable — and therefore most testable — content in this domain.**

---

## Targets

Each target is an **environment-specific deployment** that **overrides top-level settings**.

```yaml
targets:
  dev:
    mode: development
    default: true
  test:
    mode: development
  prod:
    mode: production
```

- ⭐ **"One and only one of these targets can be set to `default: true`."**
- Select a target at deploy time with **`-t` / `--target`**

```bash
databricks bundle deploy --target prod
```

---

## Setting the mode

```yaml
targets:
  dev:
    mode: development
  prod:
    mode: production
```

---

## ⭐⭐ Development mode (`mode: development`)

Activated with `mode: development`. Default behaviors:

| Behavior | Detail |
|---|---|
| ⭐ **Name prefix** | Resources are prefixed **`[dev ${workspace.current_user.short_name}]`** |
| ⭐ **Tagging** | Jobs and pipelines get a **`dev` tag** |
| ⭐ **Pipelines** | Lakeflow pipelines marked **`development: true`** |
| ⭐ **Schedules & triggers** | ⭐⭐ **ALL job schedules and triggers are PAUSED automatically** — unpause individually with `schedule.pause_status: UNPAUSED` |
| ⭐ **Concurrency** | Jobs **allow concurrent runs by default** for faster iteration; override with `max_concurrent_runs: 1` |
| ⭐ **Cluster override** | ⭐ Accepts **`--cluster-id <cluster-id>`** to override cluster configs at deploy time |
| ⭐ **Deployment lock** | **Disabled by default** for faster iteration; re-enable with `bundle.deployment.lock.enabled: true` |

> ⭐⭐ **The prefix + paused schedules are the two you must know.** Dev mode is designed so that deploying to a shared dev workspace **can't collide with a colleague's resources** (per-user prefix) and **can't accidentally start running on a schedule** (everything paused).

---

## ⭐⭐ Production mode (`mode: production`)

Activated with `mode: production`. Key **validations and requirements**:

| Requirement | Detail |
|---|---|
| ⭐ **Pipeline validation** | Confirms all Lakeflow pipelines have **`development: false`** |
| ⭐ **Git branch validation** | Verifies the **current Git branch matches the configured branch** (optional) — ⭐ **override with `--force`** |
| ⭐ **Identity** | ⭐ **"Databricks recommends that you use service principals for production deployments"** |
| ⭐ **Without a service principal** | Validates that **`artifact_path`, `file_path`, `root_path`, and `state_path` are NOT user-specific**, and that **`run_as` and `permissions` are explicitly defined** |
| ⭐ **Cluster override** | ⭐⭐ **Cluster definitions CANNOT be overridden at deployment** (unlike dev mode) |

> ⭐⭐ **The `--cluster-id` asymmetry is a clean exam fact: dev mode allows cluster override, production mode forbids it.**

---

## Side-by-side ⭐⭐

| | **`mode: development`** | **`mode: production`** |
|---|---|---|
| **Name prefix** | ⭐ **`[dev <user>]`** | None |
| **Tags** | `dev` tag added | None |
| **Pipelines** | `development: true` | ⭐ Validated **`development: false`** |
| **Schedules/triggers** | ⭐⭐ **PAUSED** | Active |
| **Concurrent runs** | Allowed | Per configuration |
| **`--cluster-id` override** | ⭐ **Allowed** | ⭐ **NOT allowed** |
| **Deployment lock** | Disabled | Enabled |
| **Git branch check** | No | ⭐ **Yes** (`--force` overrides) |
| **Identity** | Current user | ⭐ **Service principal recommended** |

---

## Custom presets ⭐

Override mode defaults with the **`presets`** mapping:

```yaml
targets:
  dev:
    presets:
      name_prefix: 'testing_'
      pipelines_development: true
      trigger_pause_status: PAUSED
      jobs_max_concurrent_runs: 10
```

### ⭐ Precedence

> **Resource-level settings take precedence, followed by presets, then mode defaults.**

```
resource-level setting  >  presets  >  mode defaults
```

> ⭐ Useful for a **test** target that wants *most* of dev mode's safety but a different prefix, or production-like scheduling in a staging environment.

---

## The three-target pattern ⭐

```yaml
targets:
  dev:
    mode: development
    default: true
    workspace:
      host: https://dev.cloud.databricks.com
    variables:
      catalog: dev_catalog

  test:
    mode: development           # still safe — schedules paused
    presets:
      name_prefix: 'test_'
    workspace:
      host: https://test.cloud.databricks.com
    variables:
      catalog: test_catalog

  prod:
    mode: production
    workspace:
      host: https://prod.cloud.databricks.com
    variables:
      catalog: prod_catalog
    run_as:
      service_principal_name: etl-sp
    permissions:
      - level: CAN_MANAGE
        group_name: data-engineering
```

> ⭐ Note that **test uses `mode: development`** with a custom preset — there are only **two modes**, not three. "Test" is a *target*, not a mode.

---

## 🔑 Remember

- ⭐ **Targets = environments**; each **overrides top-level settings**
- ⭐⭐ **Only ONE target can be `default: true`**
- Select with **`-t` / `--target`**
- ⭐⭐ **There are only TWO modes: `development` and `production`** — "test" is a target using one of them
- **Development mode:** ⭐ **`[dev <user>]` prefix** · `dev` tag · pipelines `development: true` · ⭐⭐ **schedules and triggers PAUSED** · concurrent runs allowed · ⭐ **`--cluster-id` override allowed** · **deployment lock disabled**
- **Production mode:** validates pipelines are **`development: false`** · ⭐ **Git branch validation (`--force` to override)** · ⭐ **service principals recommended** · ⭐⭐ **cluster override NOT allowed**
- ⭐ **Without a service principal in prod:** paths must **not be user-specific**, and **`run_as` + `permissions` must be explicit**
- ⭐ **`presets`** customizes mode defaults: `name_prefix`, `pipelines_development`, `trigger_pause_status`, `jobs_max_concurrent_runs`
- ⭐ **Precedence: resource-level > presets > mode defaults**
