# §7 — Ensuring Data Security and Compliance

> ⭐ **Mostly new.** The Associate covers *access control on* sensitive data. This section covers **transforming and erasing** it.

## Official objectives

**Applying Data Security mechanisms**
1. 🔗 "Use **ACLs to secure Workspace Objects**, enforcing the principle of least privilege, including enforcing principles like least privilege, policy enforcement."
2. 🔗 "Use **row filters and column masks** to filter and mask sensitive table data."
3. ⭐⭐ "Apply **anonymization and pseudonymization** methods, such as **Hashing, Tokenization, Suppression, and generalization**, to confidential data."

**Ensuring Compliance**
4. ⭐ "Implement a compliant **batch & streaming pipeline that detects and applies masking of PII**."
5. ⭐⭐ "Develop a **data purging solution** ensuring compliance with data retention policies."

Plus, from the sample questions:

6. ⭐ "Understand the Notebook development environment, **variable management** and creating **secure, configurable code**" *(Q6)*

## Topics

| # | Topic | File |
|---|---|---|
| 1 | Anonymization and pseudonymization ⭐⭐ | [`01-anonymization.md`](01-anonymization.md) |
| 2 | Compliant PII pipelines ⭐ | [`02-pii-pipelines.md`](02-pii-pipelines.md) |
| 3 | Purging and retention ⭐⭐ | [`03-purging-retention.md`](03-purging-retention.md) |
| 4 | Secrets and notebooks ⭐ | [`04-secrets-notebooks.md`](04-secrets-notebooks.md) |

## 🔗 Already covered

| Topic | Where |
|---|---|
| UC privileges, `GRANT`/`REVOKE`, the `USE` chain | [`../../de-associate/07-governance/04-privileges.md`](../../de-associate/07-governance/04-privileges.md) |
| Row filters and column masks | [`../../de-associate/07-governance/06-row-column-security.md`](../../de-associate/07-governance/06-row-column-security.md) |
| ABAC policies and governed tags | [`../../de-associate/07-governance/07-abac-policies.md`](../../de-associate/07-governance/07-abac-policies.md) |
| Workspace object ACLs, admin roles, least privilege | [`../../deep-dives/02-auth-and-access.md`](../../deep-dives/02-auth-and-access.md) |

## The step up ⭐

| | Associate | ⭐ Professional |
|---|---|---|
| Question | *Who can see this?* | ⭐ ***What is stored, and can it be erased?*** |
| Mechanism | Row filters, column masks, ABAC | ⭐ Hashing, tokenization, suppression, generalization, **deletion** |
| Data on disk | Unchanged | ⭐ **Transformed or removed** |

⭐⭐ **The single most important fact in this section: `DELETE` does not delete.** A deletion-vector row stays in the Parquet file, Delta retains 30 days of history, and old files stay in cloud storage until `VACUUM`. Real erasure is **`DELETE` → `REORG … APPLY (PURGE)` → `VACUUM`**.

That connects three sections: deletion vectors (§6), append-only bronze (§2), and this one.

## ⚠️ One constraint that shapes designs

**Change Data Feed is incompatible with row filters and column masks.** A table can support incremental downstream consumption *or* column-level masking — not both. Enable CDF at bronze and mask at silver.
