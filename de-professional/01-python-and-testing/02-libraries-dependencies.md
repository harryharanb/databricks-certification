# 1.2 — Libraries and dependencies

> **Objective:** "**Manage and troubleshoot** external third-party library installations and dependencies in Databricks, including **PyPI packages, local wheels, and source archives**."

---

## Three installation scopes ⭐

| Scope | How | Lifetime | ⚠️ Serverless |
|---|---|---|---|
| ⭐ **Notebook-scoped** | `%pip install` in a cell | That session | ✅ Supported |
| **Cluster-scoped** | Libraries tab / bundle `libraries:` | Cluster lifetime, all users | ⚠️ **Not supported** |
| **Job/task-scoped** | `libraries:` on a task | The run | ⚠️ **Not for notebook tasks** on serverless |

⚠️ Recall from the Associate: serverless supports **no compute-scoped libraries, no Maven coordinates, no JARs in notebooks**, and notebook-scoped libraries are **not cached across sessions**. → [`../../de-associate/01-platform/08-serverless-limitations.md`](../../de-associate/01-platform/08-serverless-limitations.md)

---

## The three source types the objective names ⭐

### PyPI packages

```python
%pip install great-expectations==0.18.8      # ⭐ always pin
%pip install -r requirements.txt
```

⭐ **Pin versions.** An unpinned install resolves differently over time, so a pipeline that worked in March breaks in June with no code change.

### Local wheels

```python
%pip install /Volumes/main/default/libs/my_package-1.2.0-py3-none-any.whl
```

⭐ **Store wheels in a Unity Catalog volume** — governed, versioned, and reachable from serverless (unlike DBFS, whose access is limited). This is also how the UC JDBC connection loads its driver JAR.

In a bundle, prefer building the wheel as an **artifact** → [`01-python-project-structure.md`](01-python-project-structure.md).

### Source archives

```python
%pip install /Volumes/main/default/libs/my_package-1.2.0.tar.gz
%pip install git+https://github.com/org/repo.git@v1.2.0
```

⚠️ **Source archives build at install time** — slower, and they need build tooling present. A wheel is pre-built; prefer it.

⚠️ **`git+https://` requires outbound network access.** It fails inside restricted networks and in **serverless UDFs, which cannot reach the internet at all**.

---

## Troubleshooting ⭐

The objective says "manage **and troubleshoot**." The failure modes:

| Symptom | Cause | Fix |
|---|---|---|
| ⭐ **Import fails after install** | Cluster-scoped libraries install **at startup** | ⭐ **Restart the cluster** |
| ⭐ **Works in dev, fails in prod** | Unpinned version resolved differently | **Pin exact versions** |
| **`ImportError` for a dependency you never installed** | Transitive conflict with a **DBR pre-installed** library | Check the **DBR release notes**; pin compatible versions |
| **Unexpected behaviour, no error** | ⭐ Your version silently lost to the runtime's | Check `%pip list` for the *actual* resolved version |
| ⚠️ **Works on classic, fails on serverless** | Compute-scoped libraries, Maven, or JARs | Use **notebook-scoped** or a **wheel from a volume** |
| ⚠️ **Slow every run on serverless** | Notebook-scoped libraries **not cached across sessions** | Package into a wheel; keep the dependency list small |
| **UDF can't reach a service** | ⚠️ **Serverless UDFs have no internet access** | Redesign — fetch outside the UDF |

⭐ **The most common real cause is a version conflict with the runtime's own libraries.** Databricks Runtime ships a fixed set; your install has to coexist. Always check release notes before blaming your code.

---

## Reproducibility ⭐

| Practice | Why |
|---|---|
| ⭐ **Pin exact versions** | Same result in March and June |
| ⭐ **Declare in `requirements.txt` / `pyproject.toml`** | Reviewable, diffable, in Git |
| **Prefer wheels over source archives** | No build step, no build tooling |
| ⭐ **Store artifacts in UC volumes** | Governed, versioned, serverless-reachable |
| **Use an LTS runtime for production** | The pre-installed set stops moving underneath you |

⚠️ **A `%pip install` typed into a notebook is not reproducible.** It isn't in Git, doesn't survive a detach, and nobody else gets it. Fine for exploration; not for anything scheduled.

---

## 🔑 Remember

- Three scopes: ⭐ **notebook-scoped (`%pip`) · cluster-scoped · job/task-scoped**
- ⚠️ **Serverless: no compute-scoped libraries, no Maven, no JARs in notebooks**, and notebook-scoped libraries are **not cached across sessions**
- Three sources: **PyPI · local wheels · source archives**
- ⭐ **Always pin versions** — unpinned installs drift
- ⭐ **Store wheels in a UC volume** — governed and serverless-reachable
- ⚠️ **Source archives build at install time**; prefer pre-built wheels
- ⚠️ **`git+https://` needs outbound network**; ⭐ **serverless UDFs have no internet access at all**
- ⭐ **Cluster-scoped libraries install at startup — restart after changes**
- ⭐ **Most conflicts are with DBR pre-installed libraries** — check the release notes
- **LTS runtimes** keep the pre-installed set stable for production
