# 7.4 — Secrets and notebook variable management ⭐

> **Objective** *(from sample question 6)*: "Understand the **Notebook development environment**, **variable management** and creating **secure, configurable code**."

⚠️ **Appears only in the sample questions, not the section outline.**

---

## Secrets ⭐

Secrets live in **secret scopes** and are read with `dbutils.secrets`:

```python
password = dbutils.secrets.get(scope="db_creds", key="jdbc_password")
```

| Secret ACL | Grants |
|---|---|
| **`READ`** | Read secrets and list keys |
| **`WRITE`** | Create and modify secrets |
| **`MANAGE`** | Change ACLs |

> [`../../deep-dives/02-auth-and-access.md`](../../deep-dives/02-auth-and-access.md)

---

## ⭐⭐ Sample question 6 — automatic redaction `[OFFICIAL]`

> *The security team uploads a password to the secrets module and configures permissions. The code becomes:*
> ```python
> password = dbutils.secrets.get(scope="db_creds", key="jdbc_password")
> print(password)
> df = (spark.read.format("jdbc")
>         .option("url", connection).option("dbtable", tablename)
>         .option("user", username).option("password", password))
> ```
> **What happens when this is executed?**
>
> ⭐ **Answer: A — the connection succeeds; the string `"REDACTED"` is printed.**

⭐⭐ **Secrets are automatically redacted in notebook output.** The variable holds the real value — the JDBC connection works — but any attempt to display it prints `REDACTED`.

Why the others fail:

| Option | Why wrong |
|---|---|
| **B** — the password prints in plain text | ⚠️ Redaction is exactly what prevents this |
| **C / D** — an interactive input box appears | ⚠️ `dbutils.secrets.get` is **non-interactive** — it reads from the scope or errors |

> ⭐ **The design intent:** a secret can be *used* but not *revealed*. A notebook committed to Git or shared with output intact can't leak the value.

⚠️ **Redaction is not a security boundary.** Anyone with `READ` on the scope can obtain the value by other means. It protects against **accidental disclosure** — output, screenshots, logs — not against a determined reader.

---

## Configurable code ⭐

Three ways to parameterize a notebook:

| Mechanism | For |
|---|---|
| ⭐ **Widgets** (`dbutils.widgets`) | ⭐ **Job task parameters** — catalog, date, environment |
| ⭐ **Secrets** (`dbutils.secrets`) | ⭐ **Credentials — never widgets** |
| **Spark conf** | Pipeline configuration values |

```python
dbutils.widgets.text("catalog", "lakehouse_dev", "Catalog")
catalog = dbutils.widgets.get("catalog")                      # config

password = dbutils.secrets.get(scope="db_creds", key="pw")    # credential
```

⚠️ **Never put a credential in a widget.** Widget values appear in the UI, in run history, and in the job definition — all of them readable.

⭐ **Bundle variables handle environment differences; widgets carry them into the notebook; secrets stay separate.** → [`../../de-associate/05-cicd/04-variables-overrides.md`](../../de-associate/05-cicd/04-variables-overrides.md)

---

## Anti-patterns ⚠️

| ❌ | Why | ✅ |
|---|---|---|
| Hardcoded credential in a notebook | It's in Git forever | ⭐ **`dbutils.secrets`** |
| Credential in a **widget** | Visible in UI and run history | ⭐ **Secret scope** |
| Credential in a **cluster env var** | Visible to everyone on the cluster | Secret scope |
| ⚠️ Writing a secret to a table or file | ⭐ **Redaction doesn't follow it** | Don't |
| `print(secret)` to "check it works" | Prints `REDACTED` anyway | Test the connection |
| One scope for all environments | Dev access implies prod access | Scope per environment |

⭐⭐ **The dangerous one is writing a secret into data.** Redaction applies to notebook *output*, not to values you persist. A secret written to a Delta table is stored in plain text and inherits none of the protection.

---

## Notebook variable management

| Practice | Why |
|---|---|
| ⭐ **Widgets at the top, read once** | Reading repeatedly invites drift |
| ⭐ **Logic in importable functions** | Testable without the notebook |
| ⚠️ **Beware hidden state** | Out-of-order execution leaves stale variables — ⭐ **"Run all" before trusting a result** |
| Temp views are session-scoped | ⚠️ Global temp views unsupported on serverless |

> [`../01-python-and-testing/01-python-project-structure.md`](../01-python-and-testing/01-python-project-structure.md)

---

## 🔑 Remember

- ⭐ Read secrets with **`dbutils.secrets.get(scope=…, key=…)`**; ACLs are **`READ` / `WRITE` / `MANAGE`**
- ⭐⭐ **Secrets are automatically REDACTED in notebook output** — `print(secret)` shows `REDACTED` while the value still works (sample Q6)
- ⚠️ `dbutils.secrets.get` is **non-interactive** — no input box, ever
- ⚠️ **Redaction guards against accidental disclosure, not against someone with `READ`**
- ⭐⭐ **Widgets for configuration; secrets for credentials** — never a credential in a widget
- ⚠️⭐⭐ **Redaction does not follow a secret written into a table or file**
- ⭐ **Bundle variables → widgets → notebook**; secrets stay out of that path
- ⚠️ **Notebook state persists out of order** — "Run all" before trusting output
