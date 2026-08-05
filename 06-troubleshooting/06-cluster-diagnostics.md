# 6.6 — Cluster Diagnostics ⭐

> **Objective:** Diagnose **cluster startup failures, library conflicts, and out-of-memory issues**.

Three distinct failure classes named in the objective. One section each.

---

## Part 1 — Cluster startup failures ⭐

Classic compute termination error codes fall into six categories.

### ⭐ Category 1: Cloud provider quota & capacity

| Error code | Cause | Fix |
|---|---|---|
| ⭐ **`AWS_INSUFFICIENT_FREE_ADDRESSES_IN_SUBNET_FAILURE`** | "The AWS subnet has **insufficient free IP addresses**" | ⭐ **Different AZ**, **expand subnet CIDR range**, or clean up unused network resources |
| ⭐ **`AWS_INSUFFICIENT_INSTANCE_CAPACITY_FAILURE`** | AWS lacks capacity for that **instance type in that zone** | ⭐ **Different AZ**, **different instance type**, ⭐ **on-demand instead of spot**, or **flexible node types** |
| ⭐ **`AWS_RESOURCE_QUOTA_EXCEEDED`** | Launch would **surpass AWS account quotas** (instances, volumes) | ⭐ **Request a quota increase** via AWS Service Quotas, or redistribute across regions |

> ⭐ **Quota/capacity errors are the most common real-world startup failure.** The fix is almost always **change AZ, change instance type, or raise the quota** — not anything inside Databricks.

### ⭐ Category 2: IAM & workspace configuration

| Error code | Cause | Fix |
|---|---|---|
| **`WORKSPACE_CONFIGURATION_ERROR`** | Misconfiguration including ⭐ **IAM roles or service principal permissions** | ⭐ Verify **IAM role trust relationships** and **instance profile permissions** |
| **`INVALID_ARGUMENT`** | ⭐ **Missing secrets** or **incorrect permissions** | Verify **secret scope/key** existence and user permissions |

### ⭐ Category 3: Init script failures

| Error code | Cause | Fix |
|---|---|---|
| ⭐ **`GLOBAL_INIT_SCRIPT_FAILURE`** | An **admin-configured global init script** failed — couldn't be fetched or **exited non-zero** | ⭐ **Review init script logs**, correct **file path/permissions**, fix the failing command |
| ⭐ **`INIT_SCRIPT_FAILURE`** | A **cluster-scoped init script** failed during startup | Verify **script path/storage permissions**; review **output logs** |

> ⭐ **Two scopes: global (admin, all clusters) and cluster-scoped.** If *every* cluster in the workspace fails to start, suspect a **global** init script.
>
> ⚠️ Recall from Domain 1: **init scripts aren't supported on serverless at all.**

### ⭐ Category 4: Network issues

| Error code | Cause | Fix |
|---|---|---|
| **`CONTROL_PLANE_REQUEST_FAILURE`** | Instance ⭐ **"could not reach the Databricks control plane"** during bootstrap | Verify **DNS**; allow **outbound traffic** to the control plane |
| **`NETWORK_CHECK_CONTROL_PLANE_FAILURE`** | Pre-bootstrap health check couldn't reach the control plane | ⭐ **Security groups must allow outbound HTTPS**; fix DNS/firewall |
| **`NETWORK_CHECK_DNS_SERVER_FAILURE`** | VM can't reach the DNS server | ⭐ Allow **DNS traffic on port 53** |
| **`NETWORK_CHECK_STORAGE_FAILURE`** | VM can't reach **Databricks artifact storage** | ⭐ Configure **VPC endpoints**; allow storage access |
| **`NETWORK_CONFIGURATION_FAILURE`** | Route/firewall error, or ⭐ **SSL error "typically from TLS inspection"** | Fix route tables/firewall, or ⭐ **bypass TLS inspection for Databricks endpoints** |

> ⭐ **The compute plane must reach the control plane** (Domain 1's architecture, showing up as a failure mode). Classic compute runs in **your VPC** — so **your** networking must permit it.

### ⭐ Category 5: Instance unreachable

| Error code | Cause | Fix |
|---|---|---|
| **`INSTANCE_UNREACHABLE`** / **`_DUE_TO_MISCONFIG`** | ⭐ "**Bootstrap completes in the VM but control plane failed to reach the node**" — firewall misconfiguration | ⭐ Security groups must allow required **inbound** traffic from the control plane; verify **bidirectional** routes |
| **`COMMUNICATION_LOST`** | Control plane lost contact — unexpected instance state, termination, or network issues | Review firewall/proxy; ⭐ **check CPU/memory exhaustion**; verify the cloud provider didn't terminate the instance |

### ⭐ Category 6: Timeouts & Spark startup

| Error code | Cause | Fix |
|---|---|---|
| ⭐ **`SPARK_STARTUP_FAILURE`** | Spark driver failed to start within timeout — typically ⭐ **"Timed out after 200 seconds"** | ⭐ **Remove custom Spark configs and init scripts to isolate**; try a different instance type |
| **`BOOTSTRAP_TIMEOUT_DUE_TO_MISCONFIG`** | VM bootstrap timed out (⭐ **700-second threshold**) — network or artifact download issues | Ensure connectivity to Databricks storage and control plane; configure **service endpoints** |
| **`CLUSTER_OPERATION_TIMEOUT`** | Internal operation "exceeded its deadline before the cluster reached the running state" | **Retry**; contact support if persistent |

> ⭐ **`SPARK_STARTUP_FAILURE` fix is a great general debugging principle: strip custom Spark configs and init scripts to isolate the cause.**

---

## Part 2 — Library conflicts ⭐

### Symptoms

- Cluster starts but **notebooks fail on import**
- ⭐ **Unexpected behavior and crashes** from incompatible library versions
- **Library installation errors** on the cluster's Libraries tab

### Causes ⭐

| Cause | Detail |
|---|---|
| ⭐ **Version conflicts** | An installed library conflicts with one **already bundled in the Databricks Runtime** |
| **Transitive dependencies** | A library pulls a version that clashes with another |
| **Scope collisions** | Cluster-scoped vs. notebook-scoped libraries disagree |
| **Install failures** | Package not found, no network access to the repository |

### Fixes ⭐

| Fix | Detail |
|---|---|
| ⭐ **Pin explicit versions** | Don't rely on "latest" |
| ⭐ **Use notebook-scoped libraries** (`%pip install`) | Isolates dependencies to one notebook instead of the whole cluster |
| ⭐ **Check the DBR release notes** | Each runtime ships a fixed set of pre-installed library versions |
| **Use a different runtime version** | An LTS runtime for stability |
| ⭐ **Restart the cluster** after library changes | Cluster-scoped libraries install at startup |

> ⭐ Note the Domain 1 links: **serverless doesn't support compute-scoped libraries, Maven coordinates, or JARs in notebooks**, and **notebook-scoped libraries aren't cached across sessions** on serverless.

---

## Part 3 — Out-of-memory issues ⭐⭐

### ⭐⭐ Driver OOM vs. executor OOM — the key distinction

| | ⭐ **Driver OOM** | ⭐ **Executor OOM** |
|---|---|---|
| **Symptom** | Notebook session crashes; ⭐ **"Driver is temporarily unavailable"**; driver restarts or hangs on **full GC** | Task failures; **stage retries**; heavy **spill** |
| **Typical cause** | ⭐ **`collect()`, `toPandas()`, huge `display()`** — pulling results to the driver. Also many concurrent notebooks. | ⭐ **Partitions too large** to fit in executor memory; **skew** |
| ⭐ **Fix** | ⭐⭐ **Increase driver memory — upgrade the driver node type.** *Not* more workers. | ⭐⭐ **More shuffle partitions** (smaller partitions), bigger nodes, **fix skew** |

> ⭐⭐ **Adding workers does NOT fix a driver OOM.** The driver is a single node; more executors don't relieve it. This is the most testable point in this section.

### Diagnosing ⭐

| Step | What to look for |
|---|---|
| ⭐ **Driver logs** | ⭐ **OOM errors and long GC pauses** — "review Spark driver and executor logs for errors that may have caused the instance to become unresponsive (for example, **OOM or long GC pauses**)" |
| ⭐ **Spark UI → Stages** | ⭐ **Spill (Memory)/(Disk)** and **skew** — "look for data spills, and skews" |
| **Executors tab** | Per-executor memory, **GC time**, failed tasks |

### Remedies ⭐

| Remedy | Applies to |
|---|---|
| ⭐ **Bigger driver node** | Driver OOM |
| ⭐ **More shuffle partitions** (`spark.sql.shuffle.partitions`, or `auto`) | Executor OOM / spill — ⭐ **"try to use smaller partitions or/and more shuffle partitions"** |
| ⭐ **Fix skew** (AQE skew join handling) | Executor OOM caused by one huge partition |
| **Bigger worker nodes** | Genuinely large partitions |
| ⭐ **Avoid `collect()` on large data** | Driver OOM — write to a table instead |
| **Reduce unnecessary caching** | Both |

> ⭐ Recall from Domain 1: **`spark.executor.memory` and `spark.driver.memory` cannot be set on serverless.** On Databricks you generally change memory by **choosing a different node type**.

---

## Other troubleshooting tools

| Issue | Tool |
|---|---|
| **Library installation errors** | The **Genie Code** diagnostic tool |
| **Unresponsive new clusters** | Network/firewall configuration checks |
| **Metastore connectivity** | ⭐ **`METASTORE_DOWN`** events |
| **Spark container launch failures** | ⭐ **STS/S3 access** problems |
| ⭐ **Large queries in interactive workflows** | ⭐ **Query Watchdog** — manages resource constraints from large-scale queries |

---

## Diagnostic decision table ⭐⭐

| Symptom | Diagnosis | Fix |
|---|---|---|
| ⭐ Cluster won't start, "insufficient capacity" | **Cloud capacity/quota** | ⭐ **Different AZ / instance type / on-demand / raise quota** |
| ⭐ Cluster won't start, "insufficient free addresses" | **Subnet IP exhaustion** | ⭐ **Different AZ or expand CIDR** |
| ⭐ **Every** cluster in the workspace fails to start | ⭐ **Global init script failure** | Review init script logs, fix path/permissions |
| Cluster can't reach the control plane | **Network/DNS/firewall** | Allow outbound HTTPS, DNS port 53, VPC endpoints |
| SSL errors on startup | ⭐ **TLS inspection** | ⭐ **Bypass TLS inspection for Databricks endpoints** |
| "Timed out after 200 seconds" | **`SPARK_STARTUP_FAILURE`** | ⭐ **Remove custom Spark configs and init scripts to isolate** |
| Notebook fails on import after install | **Library conflict** | ⭐ **Pin versions; use `%pip` notebook-scoped; check DBR release notes** |
| ⭐ **Notebook session crashed after `collect()`** | ⭐ **Driver OOM** | ⭐⭐ **Bigger driver node — NOT more workers** |
| Tasks fail, heavy spill | ⭐ **Executor OOM** | ⭐ **More shuffle partitions; fix skew** |
| Long GC pauses in driver logs | **Memory pressure** | Bigger driver; reduce collected data |

---

## 🔑 Remember

**Startup failures:**
- ⭐ Categories: **quota/capacity · IAM/config · init scripts · network · instance unreachable · timeouts**
- ⭐ Capacity fixes: **different AZ, different instance type, on-demand instead of spot, raise the quota**
- ⭐ Subnet IP exhaustion: **different AZ or expand the CIDR range**
- ⭐ **Global init script failure affects every cluster**; cluster-scoped affects one
- ⭐ Network: needs **outbound HTTPS to the control plane**, **DNS port 53**, **VPC endpoints for artifact storage**
- ⭐ **SSL errors are typically TLS inspection** — bypass it for Databricks endpoints
- ⭐ **`SPARK_STARTUP_FAILURE` = "timed out after 200 seconds"** → **strip custom Spark configs and init scripts**
- **Bootstrap timeout threshold: 700 seconds**

**Library conflicts:**
- ⭐ Usually a clash with **libraries pre-installed in the Databricks Runtime**
- ⭐ Fixes: **pin versions · notebook-scoped `%pip` · check DBR release notes · restart after changes**

**OOM:**
- ⭐⭐ **Driver OOM (from `collect()`/`toPandas()`) → BIGGER DRIVER, not more workers**
- ⭐⭐ **Executor OOM → more shuffle partitions, smaller partitions, fix skew**
- ⭐ Diagnose via **driver logs (OOM, long GC pauses)** and **Spark UI spill/skew metrics**
- ⭐ **Query Watchdog** handles large interactive queries
