# Unity Catalog connections

The piece of the ingestion stack that **a bundle cannot deploy**.

`connections` is not a Declarative Automation Bundle resource type — verified against `bundle/schema/jsonschema.json` in `databricks/cli`: 33 resource types exist (`catalogs`, `schemas`, `volumes`, `jobs`, `pipelines`, `sql_warehouses`, `external_locations`, `secret_scopes`, `clusters`, …) and **none is `connections`**.

The ingestion *pipeline* that references a connection is fully bundleable. The *connection itself* is not.

---

## Question 1 — How does the name change per environment?

The connection name is an **input to the bundle**, declared once and overridden per target.

**Declared** in [`../resources/pipeline-lakeflow-connect.yml`](../resources/pipeline-lakeflow-connect.yml):

```yaml
variables:
  salesforce_connection:
    description: Name of an existing UC connection to Salesforce.
    default: salesforce_dev          # last-resort fallback only
```

**Overridden per target** in [`../databricks.yml`](../databricks.yml) — this is where the environment story actually lives:

```yaml
targets:
  dev:
    variables:
      salesforce_connection: salesforce_dev
  test:
    variables:
      salesforce_connection: salesforce_test
  prod:
    variables:
      salesforce_connection: sfdc_production_readonly   # ← deliberately not a
                                                        #   tidy convention
```

Prod is intentionally *not* `salesforce_prod`. Real production connections are usually named by a platform team long before your project exists, and hard-coding a convention that doesn't hold is exactly the trap this pattern avoids.

### If your naming *is* consistent

Skip the per-target overrides and derive it:

```yaml
variables:
  salesforce_connection:
    default: salesforce_${bundle.target}    # salesforce_dev / _test / _prod
```

### Full precedence order

Highest wins:

| # | Method | Typical use |
|---|---|---|
| 1 | `--var salesforce_connection=x` | One-off override, break-glass |
| 2 | `BUNDLE_VAR_salesforce_connection=x` | CI runner env |
| 3 | `.databricks/bundle/<target>/variable-overrides.json` | Local, uncommitted |
| 4 | **`targets.<target>.variables`** | ← **what this project uses** |
| 5 | `default:` in the declaration | Fallback |

Check what actually resolved:

```bash
databricks bundle validate --target prod --output json | grep -A2 salesforce
```

---

## Question 2 — How does the connection get created? Is the UI the only way?

**No.** There are six ways, and the UI is the *least* automatable of them.

| # | Method | Command / resource | Idempotent? | Fit |
|---|---|---|---|---|
| 1 | **Databricks CLI** | `databricks connections create --json @f.json` | With get-first | ✅ **dev/test CI** |
| 2 | **Terraform** | `databricks_connection` resource | Yes, real state | ✅ **prod** |
| 3 | **REST API** | `POST /api/2.1/unity-catalog/connections` | With get-first | Custom tooling |
| 4 | **SQL** | `CREATE CONNECTION IF NOT EXISTS …` | Yes (`IF NOT EXISTS`) | Notebook / job task |
| 5 | **SDK** | `w.connections.create(...)` (Python/Go/Java) | With get-first | Apps |
| 6 | **UI** | Catalog Explorer → External Data → Connections | n/a | Exploration only |

⚠️ **Whichever you pick, it must run BEFORE `bundle deploy`.** Deploying a pipeline whose `connection_name` doesn't resolve will fail — the connection is a hard dependency of the pipeline, and nothing in the bundle creates it.

```
bootstrap-connections.sh <target>      ←  FIRST
databricks bundle deploy -t <target>   ←  THEN
```

### What's here

| File | Purpose |
|---|---|
| `bootstrap-connections.sh` | Idempotent get-or-create per target (method 1) |
| `templates/salesforce.json` | Request body with `__PLACEHOLDER__` tokens |
| `templates/sqlserver.json` | Same, for SQL Server CDC |

**Credentials never touch Git.** Templates carry placeholder tokens substituted at runtime from environment variables, which in CI come from your secret store. If a required variable is unset the script **skips loudly** rather than creating a connection with an empty password.

```bash
export SF_HOST=https://myorg.my.salesforce.com
export SF_CLIENT_ID=$(...)        # from your secret store
export SF_CLIENT_SECRET=$(...)

./bootstrap-connections.sh dev --dry-run   # preview, credentials redacted
./bootstrap-connections.sh dev             # apply
```

The script uses **get → update, else create**, so it's safe to run on every CI execution.

### How the script authenticates to Databricks

It doesn't handle Databricks credentials itself — it shells out to `databricks connections …` and inherits whatever the CLI is already configured with. In CI that's **workload identity federation** (`DATABRICKS_AUTH_TYPE: github-oidc`), so **no Databricks secret is needed** for the script to run; locally it's your `databricks auth login` profile.

The `SF_*` / `MSSQL_*` variables it *does* need are **source-system** credentials — Salesforce and SQL Server. Federation removes the Databricks secret, not those. See [`../../deep-dives/02-auth-and-access.md`](../../deep-dives/02-auth-and-access.md).

### Terraform, for prod

Production connections hold real credentials and change rarely — they deserve state management and drift detection:

```hcl
resource "databricks_connection" "salesforce" {
  name            = "sfdc_production_readonly"
  connection_type = "SALESFORCE"
  comment         = "Managed by Terraform"
  read_only       = true

  options = {
    host          = var.sf_host
    client_id     = var.sf_client_id
    client_secret = var.sf_client_secret
    oauth_scope   = "api refresh_token"
  }
}
```

**Recommendation: Terraform for prod, this script for dev/test.** Dev/test connections are disposable, so the lighter CLI path is fine; prod isn't.

### SQL, if you'd rather stay in the workspace

See [`../src/ingestion/lakeflow_connect/a_create_connection.sql`](../src/ingestion/lakeflow_connect/a_create_connection.sql). Run it as a bundle-deployed SQL task and it becomes self-contained — but ordering is fragile (the task must complete before the pipeline deploys), and credentials must come from a secret scope.

---

## Valid `connection_type` values

From the Databricks SDK:

`BIGQUERY` · `CONFLUENCE` · `DATABRICKS` · `DYNAMICS365` · `GA4_RAW_DATA` · `GITHUB` · `GLUE` · `HIVE_METASTORE` · `HTTP` · `HUBSPOT` · **`JDBC`** · `META_MARKETING` · `MYSQL` · `ORACLE` · `OUTLOOK` · `POSTGRESQL` · `POWER_BI` · `REDSHIFT` · **`SALESFORCE`** · `SALESFORCE_DATA_CLOUD` · `SERVICENOW` · `SHAREPOINT` · **`SQLSERVER`** · `TERADATA` · `WORKDAY_RAAS` · …

## Request body shape

```json
{
  "name": "salesforce_dev",
  "connection_type": "SALESFORCE",
  "comment": "...",
  "read_only": true,
  "options": { "host": "...", "client_id": "...", "client_secret": "..." },
  "properties": { "environment": "dev" }
}
```

`name`, `connection_type` and `options` are required. `environment_settings` carries JDBC `java_dependencies` when `connection_type` is `JDBC`.

## Privileges

| Action | Needs |
|---|---|
| Create a connection | `CREATE CONNECTION` on the metastore |
| Reference it from a pipeline | `USE CONNECTION` |

Grant to **groups**, not users. The principal running prod pipelines should be a **service principal**, referenced by its `applicationId`.

Set `CONNECTION_GRANT_GROUP` and the script will apply `USE CONNECTION` for you.
