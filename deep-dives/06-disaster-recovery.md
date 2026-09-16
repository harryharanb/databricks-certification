# Disaster recovery across regions

> ### 📎 Not required for the exam
>
> **Disaster recovery is not an exam objective in either track.** It reuses two
> tools that *are* exam-scoped for a purpose neither exam tests: **Delta `CLONE`**
> ([Professional 10.5](../de-professional/10-data-modeling/05-clone.md)) as the
> managed-table data-replication mechanism, and **Declarative Automation Bundles**
> ([Associate Domain 5](../de-associate/05-cicd/02-bundles-intro.md)) as the
> config-replication mechanism.

**Extends:** [`../de-professional/10-data-modeling/05-clone.md`](../de-professional/10-data-modeling/05-clone.md) (deep clone as the data-replication primitive) · related: [`../de-associate/05-cicd/02-bundles-intro.md`](../de-associate/05-cicd/02-bundles-intro.md) (targets, as the DR-config mechanism), [`../de-associate/07-governance/01-managed-vs-external.md`](../de-associate/07-governance/01-managed-vs-external.md) (managed vs. external — why they replicate differently), [`../lakehouse/databricks.yml`](../lakehouse/databricks.yml) (working bundle — only `development`/`production` targets today, no DR target)

> **A note on sourcing:** this page is built from Databricks' official disaster
> recovery guide (`docs.databricks.com/admin/disaster-recovery`), retrieved via a
> fetch-and-summarize tool rather than read as raw HTML. Treat the quoted lines
> below as accurate as of that fetch, but re-check the live page before acting on
> anything time-sensitive — **managed DR's current cloud/region availability
> especially**, since that's the kind of detail a product page updates over time
> and a summarization pass can't be trusted to catch a stale claim.

---

The question this answers: *what actually has to happen to stand up a second region for Databricks, and what's prep work done once (and rehearsed) versus what's live execution on the day it's needed?*

---

## 1. Architecture choice: active-passive vs. active-active ⭐

| | **Active-passive** (default recommendation) | **Active-active** |
|---|---|---|
| Secondary region | Dormant, continuously synced | Runs production workloads in parallel |
| Cost | Lower — secondary idles until failover | Higher — jobs run twice, in both regions |
| RTO/RPO | Higher — some cutover time | Lowest — near-zero |
| Operational overhead | Lower | Higher — ops must confirm job completion in **both** regions; stricter CI/CD discipline around object changes |

⭐ Start active-passive — it's the "simplest, and the most cost-effective" option for most organizations. Active-active is for workloads whose RTO/RPO genuinely can't absorb any cutover delay.

---

## 2. What needs replicating ⭐⭐

| Category | Artifact | Mechanism |
|---|---|---|
| **Workspace objects** | Notebooks, source, libraries | CI/CD co-deployment or sync tooling |
| | Job/pipeline configs | ⭐ **Declarative Automation Bundles**, per-region targets |
| | Cluster configs | Git-templated; secondary kept at `min_idle_instances: 0` until failover |
| | Secrets | Replicated via API — values can legitimately **differ** per region (e.g. region-specific endpoints) |
| | Permissions/ACLs | Permissions API, with object-ID mapping between the two workspaces |
| **Data & metadata** | Unity Catalog (catalogs, schemas, tables, volumes, grants) | Terraform or DABs, or managed DR (§3) |
| | Managed table data | ⭐⭐ **Delta Deep Clone** — see [Professional 10.5](../de-professional/10-data-modeling/05-clone.md) |
| | Legacy Hive metastore | `SHOW CREATE TABLE` comparisons, or Spark Catalog API |
| | Users/groups | SCIM or a shared identity provider across both regions |
| | Mount points | Regional endpoint adjustments |

⚠️ **The critical instruction, stated directly:** "Do *not* rely on geo-redundant storage to duplicate Databricks root storage... across regions." Storage-layer replication is not the supported path for managed table data — deep clone is. Non-Delta data needs converting to Delta first.

⭐ **Why deep clone and not shallow:** [10.5](../de-professional/10-data-modeling/05-clone.md) already establishes that shallow clone references the source's files and breaks the moment `VACUUM` runs on the source — including *automatic* `VACUUM` from predictive optimization. A DR replica must survive independently of the primary region entirely, which is exactly deep clone's defining property (`independent of source? — Yes`, vs. shallow's `No`). Using shallow clone for DR would be a live production hazard, not a shortcut.

---

## 3. Managed DR vs. DIY ⭐

Databricks offers **managed disaster recovery** (AWS and Azure) that "replicates Unity Catalog metadata, managed table data, and workspace assets on a continuous schedule" — no custom scripts required.

⭐ **Default to managed DR.** Reach for DIY (Terraform/DABs/sync tooling, as in §2) only for what it doesn't cover: active-active topologies, cross-cloud replication, or resources outside its scope.

---

## 4. DR prep time — the one-time and recurring work ⭐⭐

This is most of the real effort. A well-prepared DR day should be almost entirely execution against something already built and rehearsed, not improvisation.

**One-time setup:**

1. **Business requirements** — define RPO (max tolerable data loss) and RTO (max tolerable downtime); map every integration point (upstream sources, downstream consumers, third-party dependencies); agree a failover communication protocol.
2. **Process selection** — managed DR by default (§3); DIY only for the gaps.
3. **Secondary workspace build-out** — mirror the primary's account, region, and identity configuration; run a one-time full copy of data; generate auth tokens for the secondary; validate the workspace actually works end to end. Managed DR automates this for in-scope catalogs and assets.
4. **Data-source reconfiguration** — batch: redirect scheduled uploads to secondary-region storage and update read/write paths. Streaming: configure sources for DR mode and replicate checkpoints to secondary-region customer-managed storage, so streams resume from the failure point with no duplicates.

**Recurring, ongoing work:**

5. **Keep configs continuously deployed to both regions** as part of normal CI/CD — DABs targets, ACLs, secrets — not a special DR-only pipeline run occasionally.
6. ⭐⭐ **Regular failover drills, on a real schedule, "in real-world conditions."** Some teams literally rotate which region is active every few months specifically so the untested-passive-region problem can't exist. Test infrastructure, jobs, notebooks, libraries **and** the human/process side — not just the technical cutover.

---

## 5. DR day — the failover sequence ⭐

1. Confirm the primary is actually down and the secondary is unaffected.
2. Stop all primary-region activity — shut down jobs cleanly rather than letting them fail mid-write.
3. Run secondary-region recovery: disable primary pools/clusters, verify data currency, stabilize external sources, identify each stream's last good checkpoint, prepare to resume from there.
4. Activate secondary pools/clusters, resume jobs, **repoint every downstream consumer** (BI tools, external schedulers, integrations) to the new workspace URL.
5. Declare the secondary operational; resume production there.

---

## 6. Failback — restoring the primary ⭐

Part of the plan, not an afterthought — a DR runbook that stops at failover is incomplete.

1. Confirm the primary is genuinely restored.
2. Disable secondary pools/clusters to freeze further processing.
3. Sync everything created/modified in the secondary during the incident back to the primary — audit trails + Delta tables for data, config sync for jobs/ACLs.
4. Shut down secondary workloads.
5. Repoint URLs/downstream systems back to primary.
6. Test primary platform integrity before declaring it live.
7. Restart primary pools/clusters/jobs.
8. Reset the secondary back into its dormant, DR-ready state for next time.

---

## 7. What DR does not protect against ⚠️⭐⭐

> "A DR solution does **not** mitigate data corruption. Corrupted data in the primary region is replicated to the secondary region and is corrupted in both regions."

This is the single most important limitation to internalize: DR answers *"the primary region is unavailable,"* not *"the data in the primary region is wrong."* For the second problem, the tool is **Delta time travel** (or a separate backup strategy) — the same mechanism [10.5](../de-professional/10-data-modeling/05-clone.md) notes a clone explicitly does **not** carry with it ("neither copies Delta Lake history — the clone starts fresh"). A deep-cloned DR replica inherits the corruption, not a way to undo it.

---

## 🔑 Takeaways

- ⭐ **Active-passive is the default** — lower cost, lower operational overhead; active-active only for RTO/RPO that can't tolerate any cutover delay
- ⭐⭐ **Managed table data replicates via Delta Deep Clone, never via geo-redundant storage on Databricks root storage** — that's an explicit "do not"
- ⭐ **Shallow clone is disqualified for DR by the same mechanism that makes it risky in general** — it depends on the source's files and breaks under `VACUUM` (including automatic predictive-optimization `VACUUM`)
- ⭐ **Default to managed DR**; DIY (Terraform/DABs/sync tooling) only for what it doesn't cover
- ⭐⭐ **Most of the real work is prep, not DR day**: requirements → secondary workspace → data-source reconfig → continuous CI/CD sync → **regular real drills**
- **DR day is meant to be short and mechanical**: confirm outage → stop primary → recover secondary from last-good checkpoints → activate → repoint consumers
- **Failback is a full second procedure**, not "just switch back" — sync secondary's changes to primary first, then cut over
- ⚠️⭐⭐ **DR does not protect against data corruption** — corrupted data replicates and stays corrupted in both regions; that's what Delta time travel is for

---

## What could not be verified

- ⚠️ **Exact current cloud/region availability of managed DR.** The fetched summary states AWS and Azure; this is the kind of detail that changes as the feature matures — verify against the live page before relying on it for a specific region.
- ⚠️ **This entire page is sourced from a fetch-and-summarize pass**, not a raw read of the documentation HTML. The quoted lines are reported as direct quotes by that tool, but the summary/paraphrase around them hasn't been independently cross-checked against the primary source. Re-verify before using this as the sole basis for a real DR design.
- ⚠️ **Whether managed DR covers Lakeflow pipelines/jobs identically to how it covers Unity Catalog metadata and managed table data**, or whether job/pipeline replication still requires the DIY DABs-based approach in practice, wasn't distinguished clearly in the fetched summary.
