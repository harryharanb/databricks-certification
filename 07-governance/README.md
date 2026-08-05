# Domain 7 — Governance and Security

**Weight: 15% · ~7 of 45 questions**

> ⚠️ **This domain shrank dramatically in May 2026.** Governance was previously ~1/3 of the exam; it's now **15%**. **Delta Sharing and Lakehouse Federation were removed entirely.** Older study material massively over-weights this domain and covers topics that are no longer tested.

## Official objectives

1. **Differentiate between managed and external tables** in Unity Catalog and perform **basic operations (create, modify, delete, and convert** between managed and external tables) on them.
2. **Configure access controls** using the UI and SQL by applying **`GRANT`, `REVOKE`, and `DENY`** privileges to **principals (users, groups, and service principals)** at appropriate levels of the **security hierarchy**.
3. Understand **column-level masking and row-level security** to restrict data visibility **based on user groups**.
4. Understand **Unity Catalog ABAC policies** to centrally control **row-level filtering and column masking** for sensitive data.

## Topics in this domain

| # | Topic | File | Objectives |
|---|---|---|---|
| 1 | Managed vs. external tables ⭐ | [`01-managed-vs-external.md`](01-managed-vs-external.md) | 1 |
| 2 | Table operations & conversion | [`02-table-operations.md`](02-table-operations.md) | 1 |
| 3 | Security hierarchy & principals | [`03-security-hierarchy.md`](03-security-hierarchy.md) | 2 |
| 4 | Privilege types | [`04-privileges.md`](04-privileges.md) | 2 |
| 5 | GRANT / REVOKE / DENY ⭐ | [`05-grant-revoke-deny.md`](05-grant-revoke-deny.md) | 2 |
| 6 | Row filters & column masks ⭐⭐ | [`06-row-column-security.md`](06-row-column-security.md) | 3 |
| 7 | ABAC policies ⭐ | [`07-abac-policies.md`](07-abac-policies.md) | 4 |
| — | **Pre-exam recap** 🔁 | [`CHEATSHEET.md`](CHEATSHEET.md) | all |
| — | Self-check questions | [`SELF-CHECK.md`](SELF-CHECK.md) | all |

## ⚠️ Read this before you start

Two things in this domain will confuse you if you meet them cold:

1. **`DENY` is not supported by Unity Catalog.** The exam objective names it, but the docs state DENY "applies exclusively to the `hive_metastore` catalog and its objects. **It is not supported by Unity Catalog.**" Know DENY's syntax and semantics *and* know this scope limit — see `05-grant-revoke-deny.md`.
2. **There are now three overlapping ways to do row/column security** — dynamic views, table-level row filters/column masks, and ABAC policies. Objectives 3 and 4 cover the latter two. Knowing *which one Databricks recommends and why* is the likely question — see `06` and `07`.

## Suggested study order

1. **Tables:** 01 → 02
2. **Access control:** 03 → 04 → 05
3. **Fine-grained security:** 06 → 07
4. `CHEATSHEET.md`, then `SELF-CHECK.md`

> Unity Catalog fundamentals (object model, three-level namespace) are in Domain 1 → [`../01-platform/04-unity-catalog.md`](../01-platform/04-unity-catalog.md). Don't relearn them here.

## Sources

Compiled from the official Databricks AWS docs (crawled August 2026):

- [Managed tables](https://docs.databricks.com/aws/en/tables/managed) · [External tables](https://docs.databricks.com/aws/en/tables/external) · [Convert to managed](https://docs.databricks.com/aws/en/tables/convert-to-managed)
- [Privileges reference](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/privileges) · [Manage privileges](https://docs.databricks.com/aws/en/data-governance/unity-catalog/manage-privileges/) · [DENY statement](https://docs.databricks.com/aws/en/sql/language-manual/security-deny)
- [Row filters & column masks](https://docs.databricks.com/aws/en/tables/row-and-column-filters) · [Dynamic views](https://docs.databricks.com/aws/en/views/dynamic) · [ABAC](https://docs.databricks.com/aws/en/data-governance/unity-catalog/abac/)
- [Identities](https://docs.databricks.com/aws/en/admin/users-groups/) · [External locations](https://docs.databricks.com/aws/en/connect/unity-catalog/cloud-storage/external-locations) · [UC best practices](https://docs.databricks.com/aws/en/data-governance/unity-catalog/best-practices)
