# Authentication & access — methods, personas, and how to set up a real team

> ### 📎 Not required for any exam
>
> The DE Associate objectives mention service principals only in passing and never cover OAuth flows, entitlements, or admin roles. What the exam *does* need — `GRANT`/`REVOKE`, the `USE CATALOG` + `USE SCHEMA` chain, managed vs. external tables, and "use service principals for production" — is in
> [`../de-associate/07-governance/`](../de-associate/07-governance/) and [`../de-associate/05-cicd/`](../de-associate/05-cicd/).
>
> This page is for **doing the job**: which authentication method to use for whom, and what to actually grant them.

**Extends:** [`../de-associate/07-governance/03-security-hierarchy.md`](../de-associate/07-governance/03-security-hierarchy.md) · [`../de-associate/05-cicd/07-cicd-workflow.md`](../de-associate/05-cicd/07-cicd-workflow.md) · used by [`../lakehouse/ci/github-actions-deploy.yml`](../lakehouse/ci/github-actions-deploy.yml)

**Sources:** [Authentication overview](https://docs.databricks.com/aws/en/dev-tools/auth/) · [OAuth token federation](https://docs.databricks.com/aws/en/dev-tools/auth/oauth-federation) · [OAuth M2M](https://docs.databricks.com/aws/en/dev-tools/auth/oauth-m2m) · [OAuth U2M](https://docs.databricks.com/aws/en/dev-tools/auth/oauth-u2m) · [PATs](https://docs.databricks.com/aws/en/dev-tools/auth/pat) · [GitHub OIDC](https://docs.databricks.com/aws/en/dev-tools/auth/provider-github) · [Identity best practices](https://docs.databricks.com/aws/en/admin/users-groups/best-practices) · [Service principals](https://docs.databricks.com/aws/en/admin/users-groups/service-principals) · [Entitlements](https://docs.databricks.com/aws/en/security/auth/entitlements) · [ACLs](https://docs.databricks.com/aws/en/security/auth/access-control/)

---

## Two questions, always

Every access problem is really two:

| | Question | Mechanism |
|---|---|---|
| **Authentication** | *Who are you?* | OAuth federation · OAuth M2M · OAuth U2M · PAT |
| **Authorization** | *What may you do?* | Admin roles · entitlements · workspace ACLs · Unity Catalog privileges |

Most "permission denied" confusion comes from solving one and assuming the other followed. They don't.

---

# 1. Authentication methods

## The recommendation has moved

The authentication overview lists **three** primary methods — and **personal access tokens are not among them**:

| Method | Status | For |
|---|---|---|
| ⭐ **OAuth token federation** | **Recommended** | Users *and* service principals, via your IdP |
| **OAuth M2M** | Standard for automation | Service principals, unattended |
| **OAuth U2M** | Standard for humans | Users, browser-based |
| ⚠️ **PAT** | Legacy | Falling back only |

---

## 1.1 OAuth token federation ⭐ — the recommended path

> "Eliminates the need to manage and rotate Databricks secrets such as personal access tokens and Databricks OAuth client secrets."

Users and service principals exchange a **JWT from your identity provider** for a Databricks OAuth token. There is no Databricks-side secret to store, rotate, or leak.

**Two flavours:**

| | **Account-wide token federation** | **Workload identity federation** |
|---|---|---|
| For | All users and SPs in the account | Automated workloads **outside** Databricks |
| Source of the token | Your IdP | The runtime environment (GitHub Actions, etc.) |
| Use when | Centralising token issuance through the IdP | CI/CD, external schedulers, apps |

> "Strongly recommended for workloads" — the SDKs and CLI **automatically** fetch the workload identity token and exchange it. No code changes beyond configuration.

### Setup shape

1. Choose account-wide or workload identity federation
2. Create a **federation policy** (needs your account ID or service principal ID)
3. Point the IdP or CI tool at it

### GitHub Actions — the concrete case

Create the policy once:

```bash
databricks account service-principal-federation-policy create <service-principal-id> --json '{
  "oidc_policy": {
    "issuer":   "https://token.actions.githubusercontent.com",
    "audiences": ["<databricks-account-id>"],
    "subject":  "repo:my-org/my-repo:environment:prod"
  }
}'
```

Then the workflow needs **no secret at all**:

```yaml
permissions:
  id-token: write        # lets GitHub mint the OIDC token
  contents: read

env:
  DATABRICKS_AUTH_TYPE: github-oidc
  DATABRICKS_HOST:      https://my-workspace.cloud.databricks.com/
  DATABRICKS_CLIENT_ID: <service-principal-application-id>
  # note the absence of DATABRICKS_CLIENT_SECRET
```

| Policy field | Value |
|---|---|
| **Issuer** | `https://token.actions.githubusercontent.com` |
| **Subject** | ⭐ Leave as `sub` — encodes repo + branch/tag/PR/environment. Use `job_workflow_ref` for reusable workflows |
| **Audiences** | Your **Databricks account ID** (the default if omitted) |
| **Entity type** | ⭐ **Environment** recommended over Branch — set `environment:` in the workflow |

> ⭐ **Prefer Environment over Branch.** A branch-scoped policy trusts anything that can push that branch; an environment-scoped one can additionally require approvals and restrict who may deploy. Working example: [`../lakehouse/ci/github-actions-deploy.yml`](../lakehouse/ci/github-actions-deploy.yml).

---

## 1.2 OAuth M2M — service principals with a secret

For unattended work where federation isn't available: "automated CLI commands or REST API calls made from scripts or applications."

```bash
export DATABRICKS_HOST=https://my-workspace.cloud.databricks.com
export DATABRICKS_CLIENT_ID=<application-id>
export DATABRICKS_CLIENT_SECRET=<oauth-secret>
```

Account-level operations instead point `DATABRICKS_HOST` at `https://accounts.cloud.databricks.com` and add `DATABRICKS_ACCOUNT_ID`.

| Detail | Value |
|---|---|
| Access token lifetime | ⭐ **1 hour**, then "a new token is automatically requested" |
| OAuth secrets per SP | ⭐ **Maximum 5** |
| Secret lifetime | Up to **730 days** (2 years) |
| Visibility | ⚠️ **Shown only once** — lost means regenerate |
| Scope | Account-level or workspace-level (the latter limited to one workspace's APIs) |

Created at **Settings → Identity and access → Service principals → [pick one] → Secrets**.

> The 1-hour access token is not the thing you protect — it rotates itself. The **client secret** is the long-lived credential, and it's exactly what federation removes.

---

## 1.3 OAuth U2M — humans at a browser

Browser-based consent flow. The user signs in, approves scopes, and the tool receives a token on their behalf.

```bash
# Workspace-level
databricks auth login --host https://my-workspace.cloud.databricks.com

# Account-level
databricks auth login --host https://accounts.cloud.databricks.com --account-id <account-id>
```

Credentials are saved as a **configuration profile** in `~/.databrickscfg` (`%USERPROFILE%\.databrickscfg` on Windows). Access tokens last **1 hour**; refresh tokens renew them without re-authenticating.

**Selecting a profile:**

```bash
databricks workspace list --profile DEVELOPMENT     # flag
export DATABRICKS_CONFIG_PROFILE=DEVELOPMENT        # environment
WorkspaceClient(profile="DEVELOPMENT")              # Python SDK
```

Unnamed, tools use the **`DEFAULT`** profile.

> ⚠️ I could not find a documented statement of the exact order in which the SDK resolves credentials when several are present (env vars vs. profile vs. explicit arguments). Treat mixing them as undefined and pick one mechanism per environment rather than relying on precedence.

---

## 1.4 Personal access tokens — legacy

> "Databricks recommends using OAuth instead of PATs for user account authentication because OAuth provides stronger security."

| Detail | Value |
|---|---|
| Lifetime | Configurable; workspace maximum typically **730 days** |
| ⭐ **Auto-revocation** | ⭐ **Revoked automatically after 90 days unused** |
| Admin control | PAT auth can be **disabled workspace-wide** |
| For service principals | Workspace admin runs `databricks token-management create-obo-token`, after which the SP can mint its own |
| ⚠️ Scope hazard | A token with the **`authentication` scope can create new tokens with any scope** |

**Use only when** a tool has no OAuth support at all. Everything Databricks ships — CLI, SDKs, Terraform, JDBC/ODBC drivers — supports OAuth.

> ⭐ The 90-day auto-revocation is worth knowing operationally: a PAT wired into a quarterly job will silently stop working.

---

# 2. Choosing a method

```
Is this a human, interactively?
├─ YES → OAuth U2M  (databricks auth login)
│         └─ with SSO + MFA enforced at the IdP
│
└─ NO (automation) → Where does it run?
     │
     ├─ INSIDE Databricks (a job, a pipeline)
     │     → run_as a SERVICE PRINCIPAL
     │       no credentials in code at all
     │
     └─ OUTSIDE Databricks (CI/CD, external scheduler, app)
          │
          ├─ Platform can issue OIDC tokens? (GitHub, GitLab, …)
          │     → ⭐ WORKLOAD IDENTITY FEDERATION — no secret
          │
          └─ No OIDC available
                → OAuth M2M (client ID + secret)
                   store the secret in the CI platform's secret store,
                   rotate before the 730-day expiry

PATs → only when the tool supports nothing else.
```

---

# 3. The identity and authorization model

## 3.1 Three identity types

| Type | Referenced by | For |
|---|---|---|
| **User** | Email address | Humans |
| **Service principal** | ⭐ **`applicationId`** | Automation — "secure, API-only access … without relying on individual user credentials" |
| **Group** | Name | ⭐ **How permissions should actually be assigned** |

**Account groups vs. workspace-local groups:** use account groups. Workspace-local groups "cannot receive" Unity Catalog access policies, cross-workspace permissions, or workspace assignment. Identity federation is **on by default for all new workspaces and cannot be disabled**.

## 3.2 Admin roles

| Role | Can | ⚠️ Cannot |
|---|---|---|
| **Account admin** | Add/update/delete users, SPs, groups **account-wide**; assign admin roles; grant workspace access | — |
| **Workspace admin** | Add identities **to the account**; manage workspace access; create SP tokens; auto-`Manage` on groups they create | ⭐ **Update or delete users/service principals in the account** |
| **Group manager** | Manage membership, delete groups | — |
| **Service principal manager** | Add/update/remove roles on SPs | — |
| **Metastore admin** | UC metastore governance | *Optional and discretionary* — assign only if your model needs it |

> ⭐ **The workspace-admin ceiling is the one that surprises people.** A workspace admin can *add* an identity to the account but cannot *modify or remove* one. Deprovisioning is an account-admin (or SCIM) operation.

## 3.3 Entitlements — workspace-level booleans

| Entitlement | Grants |
|---|---|
| **`workspace-access`** | Core workspace: notebooks, jobs, models, pipelines |
| **`databricks-sql-access`** | Databricks SQL: dashboards, queries, SQL warehouses |
| **`allow-cluster-create`** | ⚠️ Create **unrestricted** clusters |
| **`allow-instance-pool-create`** | Create instance pools |

⭐ Members of the `users` group get **`workspace-access` + `databricks-sql-access` by default**. The entitlement cannot be removed from the `admins` group.

> ⭐ **Think hard before granting `allow-cluster-create`.** It bypasses compute policies — the main cost control. Prefer assigning a **policy** that permits the shapes you want.

## 3.4 Workspace ACLs

Each object type has its own ladder. The ones that matter here:

| Object | Levels |
|---|---|
| **Jobs** | `CAN VIEW` → **`CAN MANAGE RUN`** → `IS OWNER` / `CAN MANAGE` |
| ⭐ **Lakeflow pipelines** | `CAN VIEW` → **`CAN RUN`** → `CAN MANAGE` → `IS OWNER` *(separate ladder!)* |
| **Compute** | `CAN ATTACH TO` → `CAN RESTART` → `CAN MANAGE` |
| **Secrets** | `READ` → `WRITE` → `MANAGE` |
| **SQL warehouses** | `CAN VIEW` → `CAN MONITOR` → `CAN USE` → `IS OWNER` / `CAN MANAGE` |
| **Git folders** | `CAN READ` → `CAN RUN` → `CAN EDIT` → `CAN MANAGE` |

"Each permission includes the grants of permissions below it."

> ⚠️ **Jobs and pipelines are different objects with different ladders.** Granting `CAN MANAGE RUN` on a job does nothing for the pipeline that job triggers. Ops users need both.

## 3.5 Unity Catalog privileges

The data layer, covered fully in [`../de-associate/07-governance/04-privileges.md`](../de-associate/07-governance/04-privileges.md). The essentials for provisioning:

- ⭐ **`USE CATALOG` + `USE SCHEMA` are prerequisites for everything.** `SELECT` alone always fails.
- `SELECT` = read · `MODIFY` = write · `READ VOLUME`/`WRITE VOLUME` for files
- ⭐ **`ALL PRIVILEGES` excludes `MANAGE`** (and the two `EXTERNAL USE` privileges)
- **`BROWSE`** = discover metadata *without* data access — good default for the whole company
- Privileges **inherit downward** and cover **future** objects

---

# 4. The persona matrix ⭐

Five personas, each with its authentication method *and* its authorization.

---

## 4.1 Platform admin — account setup, day 0

*Creates the account, workspaces, metastore. The smallest group in the org.*

| | |
|---|---|
| **Auth (interactive)** | **OAuth U2M against the account console** — `databricks auth login --host https://accounts.cloud.databricks.com --account-id <id>` |
| **Auth (automation)** | **OAuth M2M** with an account-level service principal, for Terraform |
| **Identity** | User + a dedicated account-level SP for IaC |
| **Role** | ⭐ **Account admin** |
| **Scope** | Account console: workspaces, metastores, SSO/SCIM, network config, budgets |

**Why an SP for Terraform:** infrastructure shouldn't be tied to one person's account. When they leave, the state doesn't become unmanageable.

⚠️ Account admins can do anything. Keep the number **small**, enforce **SSO + MFA**, and prefer performing routine work as a lower-privileged identity.

---

## 4.2 Workspace admin

*Creates catalogs and schemas, manages users/groups within the workspace, configures secrets and connections.*

| | |
|---|---|
| **Auth** | **OAuth U2M via SSO** |
| **Identity** | User in an account group, e.g. `workspace-admins` |
| **Role** | **Workspace admin** (+ **metastore admin** only if your model requires it) |
| **Entitlements** | All, including `allow-cluster-create` |
| **Workspace ACLs** | `CAN MANAGE` on compute, jobs, pipelines, warehouses; **`MANAGE` on secret scopes** |
| **UC privileges** | `CREATE SCHEMA`, `CREATE TABLE`, `CREATE CONNECTION`, `MANAGE`, `APPLY TAG` on their catalogs |
| ⚠️ **Cannot** | ⭐ **Update or delete account-level users/SPs** — that's account admin. Also cannot create catalogs without `CREATE CATALOG` on the metastore |

**Owns:** the UC connections that bundles can't deploy (see [`../lakehouse/connections/README.md`](../lakehouse/connections/README.md)), secret scopes, compute policies.

---

## 4.3 Data engineer

*Builds pipelines, runs them, reads and writes data.*

| | |
|---|---|
| **Auth** | **OAuth U2M via SSO**; `databricks auth login` for the CLI |
| **Identity** | Account group `data-engineers` |
| **Entitlements** | `workspace-access`, `databricks-sql-access`. ⚠️ **Not `allow-cluster-create`** — give a **compute policy** instead |
| **Workspace ACLs** | `CAN MANAGE` on their own jobs/pipelines · `CAN USE` on a SQL warehouse · `CAN EDIT` on Git folders · `READ` on the secret scopes they need |
| **UC — dev** | `USE CATALOG` + `USE SCHEMA` + **`SELECT` + `MODIFY`** + `CREATE TABLE` |
| **UC — prod** | ⭐ **`SELECT` only** |
| ⚠️ **Cannot** | Write to production data, or change production job schedules |

> ⭐ **The dev/prod asymmetry is the whole point.** Engineers build freely in dev and read prod for debugging, but **production writes happen only through a service principal**. Databricks states this directly: reserve `MODIFY` on production tables **exclusively for service principals**.

---

## 4.4 Ops user — monitor, retry, repair

*Watches every pipeline, restarts what failed, escalates what doesn't.*

| | |
|---|---|
| **Auth** | **OAuth U2M via SSO** |
| **Identity** | Account group `data-ops` |
| **Entitlements** | `workspace-access` (+ `databricks-sql-access` if they use dashboards) |
| **Jobs** | ⭐ **`CAN MANAGE RUN`** — "trigger and cancel job runs" |
| **Pipelines** | ⭐ **`CAN RUN`** — *separate ladder, easy to forget* |
| **Compute** | `CAN RESTART` (start/restart/terminate, no reconfiguration) |
| **SQL warehouses** | `CAN MONITOR` |
| **UC** | `USE CATALOG` + `USE SCHEMA` + **`SELECT`** — enough to investigate, not to fix data by hand |
| ⚠️ **Cannot** | Edit job definitions, **pause or resume schedules**, or change permissions — all `CAN MANAGE` |

### ⚠️ One honest gap

The docs define `CAN MANAGE RUN` as **"can trigger and cancel job runs"** and **never explicitly mention repair runs**.

A repair re-runs the unsuccessful tasks of an existing run, so it is *reasonable* to expect `CAN MANAGE RUN` to cover it — but **I could not verify this in the documentation**. If your ops team's core function is repair, **test it with a real `CAN MANAGE RUN` user before designing the rota around it**. The fallback is `CAN MANAGE`, which is broader than you probably want.

> This is the same class of gap as the MV write-back mechanism in [`01-mv-incremental-refresh.md`](01-mv-incremental-refresh.md) — flagged rather than guessed.

---

## 4.5 Service users — the automation identities

⭐ **Not one service principal. Several, split by blast radius.**

### 4.5a ETL service principals — one per medallion layer

| | |
|---|---|
| **Auth** | **OAuth M2M** — or nothing at all, if the job simply sets `run_as` |
| **Identity** | `sp-etl-bronze`, `sp-etl-silver`, `sp-etl-gold` |
| **Entitlements** | `workspace-access` only |
| **Workspace ACLs** | `IS OWNER` on the jobs/pipelines it runs |
| **UC** | ⭐ **`MODIFY` on its own layer, `SELECT` on the layer upstream** |
| ⚠️ **Cannot** | Touch any other layer, or deploy anything |

```yaml
# lakehouse/databricks.yml
run_as:
  service_principal_name: ${var.prod_service_principal}
```

⚠️ **Provisioning gotcha:** whoever creates a service principal becomes its **Service Principal Manager**, but must be **separately granted the Service Principal User role** to run jobs as it. Creating the SP is not enough.

### 4.5b CI/CD service principal — one per environment

| | |
|---|---|
| **Auth** | ⭐ **Workload identity federation** (GitHub OIDC) — **no stored secret** |
| **Identity** | `sp-cicd-dev`, `sp-cicd-test`, `sp-cicd-prod` |
| **Entitlements** | `workspace-access` |
| **Workspace ACLs** | `CAN MANAGE` on the jobs/pipelines it deploys |
| **UC** | `USE CATALOG`, `USE SCHEMA`, `CREATE TABLE`, `CREATE SCHEMA` — **structure, not content** |
| ⚠️ **Deliberately not** | ⭐ **`MODIFY` on any table** |

> ⭐⭐ **The identity that deploys should not be the identity that writes data.**
>
> A compromised CI/CD principal can then redeploy your pipelines — bad — but cannot silently rewrite the gold layer. Keeping deploy rights and data rights in different principals means one breach doesn't give both.

**Per environment, not one for all three:** a single CI/CD principal with prod access means every dev-branch workflow run holds production credentials.

---

## Summary table

| Persona | Auth | Identity | Jobs | Pipelines | UC data |
|---|---|---|---|---|---|
| **Platform admin** | U2M (account) + M2M for IaC | User + account SP | — | — | Metastore admin |
| **Workspace admin** | U2M via SSO | Account group | `CAN MANAGE` | `CAN MANAGE` | `CREATE`/`MANAGE` |
| **Data engineer** | U2M via SSO | Account group | `CAN MANAGE` (own) | `CAN MANAGE` (own) | dev `MODIFY` / prod `SELECT` |
| **Ops** | U2M via SSO | Account group | ⭐ `CAN MANAGE RUN` | ⭐ `CAN RUN` | `SELECT` |
| **ETL SP** | M2M / `run_as` | SP per layer | `IS OWNER` | `IS OWNER` | `MODIFY` own layer |
| **CI/CD SP** | ⭐ **WIF, no secret** | SP per env | `CAN MANAGE` | `CAN MANAGE` | ⚠️ **no `MODIFY`** |

---

# 5. Setup sequence

## Day 0 — account foundations

1. **First account admin** signs in to the account console.
2. ⭐ **Enable SSO with MFA**, and configure **unified login** so "all users, including account and workspace admins, must sign in using SSO."
3. ⭐ **Configure identity sync at the ACCOUNT level** — Automatic Identity Management where supported, otherwise **SCIM**. Account-level "is preferred over workspace-level setup for consistency."
4. Create the **Unity Catalog metastore** and its root storage.
5. Decide whether you need a **metastore admin** at all — it's optional.

## Day 1 — groups and workspaces

6. Create **account groups** mirroring your org: `workspace-admins`, `data-engineers`, `data-ops`, `analysts`. ⚠️ **Not workspace-local groups.**
7. Create workspaces (dev / test / prod) and assign groups.
8. Grant entitlements **to groups**. Withhold `allow-cluster-create`; publish **compute policies** instead.
9. Create catalogs per environment and grant with the full chain:

```sql
GRANT USE CATALOG ON CATALOG prod_catalog TO `data-engineers`;
GRANT USE SCHEMA  ON SCHEMA  prod_catalog.gold TO `data-engineers`;
GRANT SELECT      ON SCHEMA  prod_catalog.gold TO `data-engineers`;   -- read only
GRANT BROWSE      ON CATALOG prod_catalog TO `account users`;         -- discovery
```

## Day N — automation identities

10. Create **service principals** per ETL layer and per CI/CD environment.
11. ⚠️ Assign the **Service Principal User** role to the teams that need to run jobs as them.
12. Set up **federation policies** for CI/CD principals — no secrets to store.
13. Point `run_as` at the ETL principals and transfer job ownership to them.
14. Grant UC privileges narrowly: `MODIFY` on one layer only.

---

# 6. Best practices

| Practice | Why |
|---|---|
| ⭐ **Grant to groups, never users** | "Members inherit permissions assigned to their group." Individual grants are invisible at review time and survive offboarding |
| ⭐ **SCIM at the account level** | Offboarding actually works — remove in the IdP, access disappears everywhere |
| ⭐ **Account groups, not workspace-local** | Workspace-local groups can't hold UC permissions or cross-workspace access |
| ⭐ **SSO + MFA + unified login** | Applies to admins too |
| ⭐ **Service principals for production** | "Create service principals to run production jobs or modify production data" — prevents accidental overwrites and survives people leaving |
| ⭐ **Federation over secrets** | Nothing to rotate, nothing to leak |
| **Few admins per level** | Databricks recommends a "limited number" at each level |
| **Own objects with groups** | An object owned by a departed employee is a problem |
| **`BROWSE` broadly, `SELECT` narrowly** | Discovery without exposure |
| **Compute policies over `allow-cluster-create`** | Keeps cost controls intact |
| **Separate SPs by blast radius** | Per layer, per environment |

---

# 7. Anti-patterns

| ❌ Anti-pattern | Why it hurts | ✅ Instead |
|---|---|---|
| **PAT in a CI secret** | Long-lived, manually rotated, silently **auto-revoked after 90 days unused** | Workload identity federation |
| **Production jobs owned by a person** | Breaks when they leave; their access becomes production access | Service principal `run_as` |
| **One service principal for everything** | Compromise it and you own deploy *and* data | One per layer, one per environment |
| **`ALL PRIVILEGES` as a shortcut** | Broader than intended — and still **excludes `MANAGE`**, so it doesn't even do what people expect | Grant the specific privileges |
| **Granting `SELECT` and stopping** | Fails without `USE CATALOG` + `USE SCHEMA` | Grant the full three-level chain |
| **Workspace-local groups** | Can't hold UC permissions; invisible to other workspaces | Account groups |
| **`allow-cluster-create` for everyone** | Bypasses compute policies and cost controls | Assign a policy |
| **Ops team given `CAN MANAGE`** | Lets them edit definitions and pause schedules | `CAN MANAGE RUN` on jobs + `CAN RUN` on pipelines |
| **Same CI/CD principal for all environments** | Every dev workflow run holds prod credentials | One per environment |

---

## 🔑 Takeaways

- ⭐ **OAuth token federation is the recommended method** — it eliminates Databricks secrets entirely. PATs aren't even listed among the three primary methods any more.
- **Humans → OAuth U2M via SSO. Automation inside Databricks → `run_as` a service principal. Automation outside → workload identity federation, falling back to M2M.**
- OAuth access tokens last **1 hour** and refresh themselves; the thing worth protecting is the **client secret** (max 5 per SP, up to 730 days) — which federation removes.
- ⚠️ **PATs are auto-revoked after 90 days unused**, and a token with the `authentication` scope can mint tokens of any scope.
- ⭐ **Workspace admins cannot update or delete account identities** — that's account admin.
- ⭐ **Jobs and pipelines have separate ACL ladders.** Ops needs `CAN MANAGE RUN` **and** `CAN RUN`.
- ⚠️ **`CAN MANAGE RUN` is documented as "trigger and cancel" — repair is not explicitly mentioned. Test it before relying on it.**
- ⭐ **Whoever creates a service principal must still be granted the Service Principal User role** to run jobs as it.
- ⭐⭐ **The identity that deploys should not be the identity that writes data.**
- **Grant to groups, sync with SCIM at account level, use account groups, and keep admin counts small.**
