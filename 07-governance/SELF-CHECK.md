# Domain 7 — Self-Check

**15% of the exam.** Answer without looking. Miss more than three → reread `CHEATSHEET.md`.

---

## Managed vs. external tables

1. ⭐ What does Unity Catalog control for a managed table? For an external table?
2. ⭐⭐ What happens to the data files when you `DROP` a managed table? An external table?
3. How long is the recovery period for a dropped managed table, and what's the configurable range?
4. What's the syntactic difference between creating a managed and an external table?
5. Where are managed table data files stored?
6. What is predictive optimization, which table type gets it, and when did it become default?
7. Which formats do managed tables support? External tables?
8. What two objects must exist before you can create an external table, and what privilege do you need on one of them?
9. ⭐ What's the difference between a storage credential and an external location? Can they be reused?
10. External table metadata was changed by an outside system. What command syncs it?
11. Name two legitimate reasons to choose an external table.

## Table operations

12. ⭐ What's the SQL to convert an external table to managed?
13. ⭐ What's different about converting a *foreign* table versus an *external* table?
14. What runtime and format does conversion require?
15. ⭐ What does conversion preserve?
16. Which conversion phase has downtime, and who is affected?
17. ⭐ How long can you roll back a conversion, and what's the command?
18. How do you transfer table ownership?

## Hierarchy & principals

19. Name the levels of the securable object hierarchy. Where do external locations sit?
20. ⭐⭐ Which direction do privileges inherit? Does a schema-level `SELECT` grant cover tables created later?
21. ⭐⭐ A user was granted `SELECT` on a table but still gets permission denied. Why?
22. Name the three principal types and how each is referenced in a `GRANT`.
23. ⭐ What are account groups vs. workspace-local groups, and which is legacy?
24. Is identity federation optional?
25. ⭐ Should you grant to users or groups? Who should hold `MODIFY` on production tables?

## Privileges

26. Difference between `SELECT` and `MODIFY`?
27. Which privileges govern volume file access?
28. ⭐ What does `BROWSE` allow, and what makes it unusual?
29. ⭐⭐ What does `ALL PRIVILEGES` NOT include, and why?
30. ⭐ Which privilege do you need to create a view?
31. Which privilege lets someone refresh a materialized view? Tag objects?
32. ⭐ Who can grant privileges on an object?
33. ⭐ You have `MANAGE` on a view but can't change its definition. Why?

## GRANT / REVOKE / DENY

34. Write the general syntax for `GRANT` and `REVOKE`.
35. What happens if you `REVOKE` a privilege that was never granted?
36. ⭐⭐ Is `DENY` supported by Unity Catalog?
37. ⭐ How does `DENY` interact with grants, and does it cascade?
38. ⭐⭐ How do you undo a `DENY`?
39. Who can transfer ownership of a view, function, or model to any user?
40. What's the UI path for managing permissions?

## Row/column security

41. ⭐ What statement binds a row filter to a table? A column mask to a column?
42. ⭐ What does a row filter UDF return to exclude a row?
43. How many masks can a column have, and what constrains the mask's return type?
44. ⭐⭐ Which group-membership function should you use, and which is legacy?
45. What does `session_user()` return?
46. When using a dynamic view, what mistake undermines it entirely?
47. ⭐⭐ Why does the documentation strongly recommend enabling ANSI mode with filters and masks?
48. Name four performance recommendations for filter/mask UDFs.
49. ⭐ Can you apply row filters or column masks to views?
50. ⭐ Does time travel work on a table with row-level security?
51. When security and query optimization conflict, which wins?

## ABAC

52. ⭐ What drives ABAC policy targeting?
53. ⭐ At which levels can an ABAC policy be attached?
54. Name the three ABAC policy types. Which is Beta and what is it limited to?
55. Which object types do ABAC policies apply to?
56. ⭐⭐ What happens when a *new* table is created carrying a governed tag that a policy targets?
57. ⭐⭐ Name four advantages of ABAC over table-level row filters and column masks.
58. ⭐ Sensitive columns are spread across many tables in a catalog, and new tables are added regularly. What's the answer?

---

<details>
<summary><strong>Answers</strong></summary>

1. ⭐ Managed: **governance AND the underlying data files**. External: **governance/metadata only**.
2. ⭐⭐ Managed: **data files are deleted** (after the recovery period). External: **metadata is removed but the data files remain** — you must delete them manually.
3. **7 days** by default; configurable **7–30 days** at catalog or schema level, or disabled entirely.
4. ⭐ **No `LOCATION` clause → managed. A `LOCATION` clause (or `.option("path", ...)`) → external.**
5. "In the **schema or catalog containing them**" — a UC-managed storage location.
6. Automatic running of **`OPTIMIZE`, `VACUUM`, and `ANALYZE`**. **Managed tables only.** Default for accounts created **on or after November 11, 2024**.
7. Managed: **Delta Lake and Apache Iceberg**. External: **DELTA, CSV, JSON, AVRO, PARQUET, ORC, TEXT**.
8. An **external location** and a **storage credential**. You need **`CREATE EXTERNAL TABLE` on the external location** (plus `USE CATALOG`, `USE SCHEMA`, `CREATE TABLE`).
9. ⭐ A **storage credential is the authentication mechanism** (e.g. an IAM role). An **external location pairs that credential with a specific cloud path**. **Yes — multiple external locations can share one storage credential.**
10. **`MSCK REPAIR TABLE`** — external metadata changes don't sync automatically.
11. Any two: data in a **format not compatible** with managed tables; **non-Databricks clients need direct file access**; data must live in a **specific externally-controlled location**; **migrating data in place** without copying.
12. ⭐ **`ALTER TABLE catalog.schema.table_name SET MANAGED;`**
13. ⭐ **Foreign tables require `MOVE` or `COPY`** (`SET MANAGED {MOVE | COPY}`); **external tables take no such option**. Foreign also needs Hive metastore/Glue Federation and `OWNER` or `MANAGE` on the table.
14. **Delta Lake format** and **DBR 17.3 LTS or above** (readers/writers on 15.4 LTS+).
15. ⭐ **Name, settings, permissions, and views — plus table history.**
16. The **switch phase** — brief downtime where **writers are temporarily blocked**; **readers on newer runtimes are unaffected**. The initial copy phase has no downtime.
17. ⭐ **14 days**, via **`ALTER TABLE catalog.schema.table_name UNSET MANAGED;`** (foreign tables converted with `MOVE` need `UNSET MANAGED` then `DROP`).
18. **`ALTER <securable-type> <name> OWNER TO <principal>;`**
19. **Metastore → catalog → schema → data objects** (tables, views, volumes, functions, models, features, secrets). **External locations, storage credentials, and connections sit at the metastore level.**
20. ⭐⭐ **Downward.** **Yes** — a schema grant automatically applies to **current and future** child objects.
21. ⭐⭐ **They're missing `USE CATALOG` and/or `USE SCHEMA`** — both are prerequisites for interacting with anything inside a catalog/schema.
22. **Users** by **email**; **groups** by **name**; **service principals** by their **`applicationId`**. Backticks for special characters.
23. ⭐ **Account groups** are managed at the account level and assignable across workspaces — the standard. **Workspace-local groups** exist only in non-federated workspaces, are restricted to that workspace, and are **legacy**.
24. **No** — "Databricks enables identity federation by default for all new workspaces, and **you cannot disable it**."
25. ⭐ **Groups** — "avoid direct grants to users whenever possible." **`MODIFY` on production tables should be reserved exclusively for service principals**, not users.
26. **`SELECT`** = query/read. **`MODIFY`** = insert, update, delete.
27. **`READ VOLUME`** and **`WRITE VOLUME`** (not `SELECT`/`MODIFY`).
28. ⭐ It lets users **discover objects and view metadata**, unusually **without needing `USE CATALOG`/`USE SCHEMA`** — and without granting data access. Recommended for "All account users" at catalog level.
29. ⭐⭐ **`MANAGE`**, plus **`EXTERNAL USE SCHEMA`** and **`EXTERNAL USE LOCATION`**. `MANAGE` is excluded "to prevent unintended escalation"; the external-use privileges must be explicit to **prevent data exfiltration**.
30. ⭐ **`CREATE TABLE`** on the schema — there is no separate `CREATE VIEW` privilege. (Plus `USE CATALOG`, `USE SCHEMA`, and `SELECT` on the sources.)
31. **`REFRESH`** for materialized views; **`APPLY TAG`** for tagging.
32. ⭐ The **object owner**, the **catalog or schema owner**, users with **`MANAGE`**, and **metastore admins**.
33. ⭐ **Updating a view definition requires ownership** — `MANAGE` alone is insufficient.
34. `GRANT <privilege> ON <securable-type> <name> TO <principal>` / `REVOKE <privilege> ON <securable-type> <name> FROM <principal>`.
35. It **succeeds anyway** — "a `REVOKE` statement succeeds even if the specified privileges were not granted in the first place."
36. ⭐⭐ **No.** `DENY` "applies exclusively to the `hive_metastore` catalog and its objects. It is **not supported by Unity Catalog**." UC uses `GRANT`/`REVOKE` only.
37. ⭐ Denial **takes precedence over any explicit or implicit grant**, and it **cascades** — denying on a schema implicitly denies on all its objects; at catalog level it cascades to all schemas.
38. ⭐⭐ **`REVOKE` the same privilege** from the principal — **not** `GRANT`, which cannot override a `DENY`.
39. ⭐ **Only a metastore admin.** Regular owners can transfer only to their own username or groups they belong to.
40. **Catalog → select the object → Permissions tab → Grant/Revoke.**
41. ⭐ **`ALTER TABLE … SET ROW FILTER`** and **`ALTER TABLE … ALTER COLUMN … SET MASK`**.
42. ⭐ **`FALSE`** — returning FALSE excludes the row.
43. ⭐ **One mask per column.** The return type **must match or be castable to the column's data type**. Masks can accept **multiple columns** as inputs.
44. ⭐⭐ Use **`is_account_group_member()`** (account-level groups). **`is_member()`** checks workspace-level groups and exists for **legacy compatibility**.
45. The current user's **email address**.
46. ⭐ **Granting users direct access to the base table** — they can then bypass the view. The docs say to avoid this.
47. ⭐⭐ Because **type mismatches between column and UDF parameter silently convert to `NULL` when ANSI mode is off**, which makes filters **return incorrect result sets silently**. ANSI mode surfaces the error immediately.
48. Any four: **simple UDFs with minimal expressions**; **prefer `CASE` over mapping tables**; **limit distinct column masks** on large tables; **reduce UDF arguments**; **avoid excessive `AND` conjuncts**; **use deterministic, non-error-throwing expressions** (e.g. `try_divide`); **favor SQL UDFs over Python**.
49. ⭐ **No** — row filters and column masks **cannot be applied to views**.
50. ⭐ **No** — "time travel queries don't work with row-level security."
51. ⭐ **Security.** "When optimization conflicts with security, the system prioritizes data protection," even at a performance cost.
52. ⭐ **Governed tags** — attributes used in policy conditions to identify which data a policy should protect.
53. ⭐ At a level in the UC hierarchy: **catalog, schema, or table**.
54. **Row filter policies, column mask policies, and GRANT policies.** ⚠️ **GRANT policies are Beta and limited to `EXECUTE` permissions on models.**
55. **Tables, materialized views, and streaming tables.**
56. ⭐⭐ The policy **activates automatically** — the new table is protected **without anyone binding anything to it**. That's ABAC's core advantage.
57. ⭐⭐ **Attach at catalog/schema level** · **apply automatically based on governed tags** · **managed centrally by admins rather than individual table owners** · **better performance optimization than table-level UDFs**.
58. ⭐ **ABAC policies with governed tags** — per-table column masks don't scale and wouldn't cover newly created tables.

</details>
