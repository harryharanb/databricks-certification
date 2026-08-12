# §8 — Data Governance

> 🔗 **The second-lightest section.** One new objective; the other is unchanged from the Associate.

## Official objectives

1. ⭐ "Create and add **descriptions/metadata** about enterprise data to make it more **discoverable**."
2. 🔗 "Demonstrate understanding of **Unity Catalog permission inheritance model**."

## Topics

| # | Topic | File |
|---|---|---|
| 1 | Metadata and discoverability ⭐ | [`01-metadata-discoverability.md`](01-metadata-discoverability.md) |

## 🔗 Objective 2 is entirely covered

The permission inheritance model has not changed between the exams:

| Topic | Where |
|---|---|
| **Securable hierarchy and inheritance** | [`../../de-associate/07-governance/03-security-hierarchy.md`](../../de-associate/07-governance/03-security-hierarchy.md) |
| Privilege types, the `ALL PRIVILEGES` gotcha | [`../../de-associate/07-governance/04-privileges.md`](../../de-associate/07-governance/04-privileges.md) |
| `GRANT` / `REVOKE` / `DENY` syntax | [`../../de-associate/07-governance/05-grant-revoke-deny.md`](../../de-associate/07-governance/05-grant-revoke-deny.md) |
| Admin roles, entitlements, personas | [`../../deep-dives/02-auth-and-access.md`](../../deep-dives/02-auth-and-access.md) |

⭐ **The points most likely to be tested are the same ones as at Associate level:**

- **Privileges inherit downward** — a schema grant covers current *and future* tables
- ⭐ **`USE CATALOG` + `USE SCHEMA` are prerequisites for everything** — `SELECT` alone always fails
- ⭐ **`ALL PRIVILEGES` excludes `MANAGE`** (and the two `EXTERNAL USE` privileges)

### ⚠️ Sample question 4 tests exactly this

> A view is created with `CASE WHEN is_member('marketing') THEN email ELSE 'REDACTED' END AS email, ltv`. A non-marketing analyst runs `SELECT * FROM email_ltv`.
>
> ⭐ **Answer: A — only `email` and `ltv` are returned; `email` contains "REDACTED" in every row.**

Two things at once: the view returns **only its selected columns** (not the base table's), and `is_member` returning false yields the `ELSE` branch.

⚠️ Note the question uses **`is_member`** — the **legacy, workspace-local** function. **`is_account_group_member()`** is the account-level one you should write in new code. → [`../../de-associate/07-governance/06-row-column-security.md`](../../de-associate/07-governance/06-row-column-security.md)

## What actually changed

Only that **discoverability is now an objective**. The Associate teaches how to *restrict* access; the Professional adds making data *findable* — comments, tags, and the `BROWSE` privilege — plus the fact that governed tags do double duty as ABAC policy targets.
