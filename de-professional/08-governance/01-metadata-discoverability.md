# 8.1 — Metadata and discoverability

> **Objective:** "Create and add **descriptions/metadata** about enterprise data to make it **more discoverable**."

🔗 The UC permission inheritance model is unchanged → [`../../de-associate/07-governance/03-security-hierarchy.md`](../../de-associate/07-governance/03-security-hierarchy.md).

⭐ **This is the only new objective in §8.**

---

## Why discoverability is a governance problem ⭐

An organisation with thousands of tables has a search problem, not a storage problem. Data nobody can find gets **rebuilt** — and then you have two versions that disagree.

⭐ **`BROWSE` is the privilege that makes discovery possible without exposure.** It lets users find objects and read metadata **without `USE CATALOG`/`USE SCHEMA` and without data access** — which is why Databricks recommends granting it to "All account users" at catalog level.

> [`../../de-associate/07-governance/04-privileges.md`](../../de-associate/07-governance/04-privileges.md)

---

## Comments ⭐

```sql
COMMENT ON CATALOG main IS 'Production lakehouse';
COMMENT ON SCHEMA main.silver IS 'Cleaned, validated, deduplicated data';
COMMENT ON TABLE main.silver.orders IS
  'One row per order line. Grain: order_id + line_number. Refreshed hourly.';

ALTER TABLE main.silver.orders
  ALTER COLUMN amount COMMENT 'Net of discounts, excludes tax. DECIMAL(12,2).';

CREATE TABLE main.silver.orders (
  order_id BIGINT COMMENT 'Source system order identifier',
  amount   DECIMAL(12,2) COMMENT 'Net of discounts, excludes tax'
) COMMENT 'One row per order line';
```

⭐⭐ **The highest-value comment states the GRAIN.** "One row per order line" prevents the single most common analytical error — double-counting from a join at the wrong level. A description saying "orders table" adds nothing anyone couldn't guess.

⭐ **Second most valuable: units and edge cases on numeric columns.** "Net of discounts, excludes tax" is the difference between two teams reporting different revenue.

---

## Tags ⭐

Key-value metadata attached to securables:

```sql
ALTER TABLE main.silver.orders SET TAGS ('domain' = 'sales', 'tier' = 'silver');
ALTER TABLE main.silver.customers
  ALTER COLUMN email SET TAGS ('pii' = 'true', 'classification' = 'confidential');
```

⭐ **Tags do double duty — discovery *and* enforcement:**

| Use | How |
|---|---|
| **Discovery** | Filter Catalog Explorer by `domain = sales` |
| ⭐⭐ **Enforcement** | **Governed tags drive ABAC policies** — tag a column `pii = true` and one policy masks it everywhere |
| **Cost attribution** | Tag by team or project |

⭐ Requires the **`APPLY TAG`** privilege. Governed tags are visible in **`system.tags.governed_tags`**.

⚠️ **Tags do NOT survive `CLONE`** — a cloned table loses them, and with them any ABAC protection keyed on them.

> [`../../de-associate/07-governance/07-abac-policies.md`](../../de-associate/07-governance/07-abac-policies.md) · [`../10-data-modeling/05-clone.md`](../10-data-modeling/05-clone.md)

---

## Automatic classification

Unity Catalog **automatically scans and tags sensitive data**, with results in **`system.data_classification.results`**. That's discoverability and PII detection from the same mechanism.

> [`../07-security-compliance/02-pii-pipelines.md`](../07-security-compliance/02-pii-pipelines.md)

---

## Lineage ⭐

UC captures **table and column lineage automatically** — no annotation required.

| System table | Answers |
|---|---|
| **`system.access.table_lineage`** | What feeds this table? What consumes it? |
| ⭐ **`system.access.column_lineage`** | ⭐ **Where did this column come from, and where does it go?** |

⭐⭐ **Column lineage is the practical tool for two hard problems:** *"if I change this column, what breaks?"* and *"which tables hold this person's email?"* — the second being exactly what a GDPR purge needs.

> [`../07-security-compliance/03-purging-retention.md`](../07-security-compliance/03-purging-retention.md)

---

## What makes a table discoverable ⭐

| Element | Value |
|---|---|
| ⭐ **Grain stated in the table comment** | Prevents double-counting |
| ⭐ **Units and edge cases on columns** | Prevents disagreeing reports |
| ⭐ **Domain/tier tags** | Filterable in Catalog Explorer |
| **PII tags** | Discovery **and** ABAC enforcement |
| **`BROWSE` granted broadly** | Findable without exposure |
| **Refresh cadence in the comment** | Sets freshness expectations |
| **Lineage** | Automatic — nothing to do |

⚠️ **Comments and tags are metadata, not access control.** `BROWSE` exposes them to everyone, so a comment shouldn't reveal anything sensitive — *"contains unhashed national IDs for the fraud team"* is an invitation.

---

## 🔑 Remember

- ⭐ **`BROWSE` enables discovery without `USE CATALOG`/`USE SCHEMA` or data access** — grant it broadly
- ⭐⭐ **The most valuable comment states the GRAIN** — one row per *what*
- ⭐ Document **units and edge cases** on numeric columns
- **`COMMENT ON`** for catalogs, schemas, tables; **`ALTER COLUMN … COMMENT`** for columns
- ⭐⭐ **Tags serve discovery AND enforcement** — governed tags drive **ABAC policies**
- Tagging needs **`APPLY TAG`**; governed tags appear in **`system.tags.governed_tags`**
- ⚠️ **Tags do not survive `CLONE`** — ABAC protection is lost with them
- ⭐ **Lineage is automatic**; **`system.access.column_lineage`** answers "where did this column go?"
- ⚠️ **Metadata is visible to anyone with `BROWSE`** — don't describe secrets in comments
