# 2.7 — Lakeflow Connect: Managed Connectors

> **Objective:** **Configure Lakeflow Connect** to reliably ingest data from diverse enterprise sources into Unity Catalog–governed tables.

---

## What managed connectors give you

Managed connectors sit at the **top of the ETL stack** (see `01-ingestion-patterns.md`) and handle for you:

- **Source-specific authentication**
- **CDC (change data capture)**
- **Edge case handling**
- **Long-term API maintenance**
- **Automated retries**
- **Automated schema evolution**

They provide "efficient **incremental reads and writes** to make data ingestion faster, scalable, and more cost-efficient," under **Unity Catalog governance** on **serverless compute**.

---

## Connector categories

| Category | Sources |
|---|---|
| **Database connectors (CDC)** | MySQL · PostgreSQL · SQL Server · Oracle |
| **SaaS connectors** | Salesforce, Workday, ServiceNow, Google Ads, Jira, SharePoint… (31+) |
| **File source connectors** | Google Drive, SharePoint |
| **Query-based connectors** | Direct database querying |
| **Streaming connectors** | RabbitMQ, message buses |
| **Community connectors** | Built and maintained by the **community**, not Databricks |
| **Custom connectors** | User-built |

> ⭐ **Managed = fully supported by Databricks. Community = built and maintained by the community.** That distinction is testable.

---

## Database connectors & CDC ⭐

Four databases: **MySQL · PostgreSQL · Microsoft SQL Server · Oracle**

Each uses **change data capture (CDC) for efficient incremental loads** — tracking changes in the source rather than performing full reloads, then applying them **incrementally to Delta tables**.

### The five components ⭐

```
┌─────────────┐
│ CONNECTION  │  Unity Catalog object storing auth credentials for the source
└──────┬──────┘
       ▼
┌──────────────────────┐
│ INGESTION GATEWAY    │  ⭐ Runs on CLASSIC compute
│                      │  Runs CONTINUOUSLY to capture changes before
│                      │  change logs are truncated in the source
└──────┬───────────────┘
       ▼
┌──────────────────────┐
│ STAGING STORAGE      │  A Unity Catalog VOLUME
│                      │  Temporarily stores extracted data
│                      │  ⭐ Auto-purged after 30 DAYS
└──────┬───────────────┘
       ▼
┌──────────────────────┐
│ INGESTION PIPELINE   │  ⭐ Runs on SERVERLESS compute
│                      │  Moves data from staging → destination
└──────┬───────────────┘
       ▼
┌──────────────────────┐
│ DESTINATION TABLES   │  STREAMING TABLES — Delta tables with extra
│                      │  support for incremental data processing
└──────────────────────┘
```

### ⭐ The compute split — memorize this

| Component | Compute |
|---|---|
| **Ingestion gateway** | **Classic** |
| **Ingestion pipeline** | **Serverless** |

The gateway must run **continuously** — it has to capture changes **before change logs are truncated** in the source database.

### Networking

The gateway runs in **your workspace** and needs network access to the source. Supported: **VPN, Azure ExpressRoute, AWS Direct Connect, VPC/VNet peering, and public endpoints** — including cross-cloud.

---

## SaaS connectors

> "Fully-managed connectors for ingesting data from **enterprise SaaS applications**." Each handles **authentication, incremental reads, schema evolution, and automated retries** specific to its source.

**31+ connectors**, including:

| Group | Examples |
|---|---|
| Business & CRM | **Salesforce**, HubSpot, Microsoft Dynamics 365, **Workday HCM**, NetSuite, ServiceNow |
| Marketing & Ads | Google Ads, Meta Ads, TikTok Ads, Salesforce Marketing Cloud |
| Collaboration | **Jira**, Confluence, Monday.com, Smartsheet, **SharePoint**, Outlook, Zendesk |
| Analytics | Google Analytics, Pendo |
| Developer & Security | GitHub, OpenAI, Anthropic, Netskope Logs, Wiz Audit Logs |

### Three components (simpler than CDC — no gateway)

1. **Connection** — a **Unity Catalog securable object** storing app auth credentials
2. **Ingestion pipeline** — copies data into destination tables, **runs on serverless compute**
3. **Destination tables** — **streaming tables**

> ⭐ **SaaS connectors have no gateway** (no change log to tail) — so **everything is serverless**. Database CDC connectors add the classic-compute gateway.

---

## Common threads across all managed connectors

| Element | Always true |
|---|---|
| **Connection** | A **Unity Catalog securable object** holding credentials |
| **Destination** | **Streaming tables** (Delta + incremental processing support) |
| **Ingestion pipeline compute** | **Serverless** |
| **Governance** | **Unity Catalog** |

---

## 🔑 Remember

- Managed connectors handle: ⭐ **auth · CDC · edge cases · API maintenance · retries · schema evolution**
- **Managed = Databricks-supported** · **Community = community-built and maintained**
- Database CDC connectors: ⭐ **MySQL, PostgreSQL, SQL Server, Oracle** (four)
- CDC pipeline components: **Connection → Ingestion gateway → Staging storage → Ingestion pipeline → Destination tables**
- ⭐ **Gateway = classic compute, runs continuously** (must beat change-log truncation)
- ⭐ **Ingestion pipeline = serverless compute**
- ⭐ **Staging storage is a UC volume; data auto-purged after 30 days**
- **Destination tables are always streaming tables**
- **Connections are Unity Catalog securable objects**
- **SaaS connectors: 3 components, no gateway, fully serverless**; 31+ sources
- Networking for the gateway: **VPN, ExpressRoute, Direct Connect, VPC/VNet peering, public endpoints**

---

## Going deeper

> 📎 **The full architecture in one diagram** — source database through every
> UC-governed component to bronze — why the destination tables are already
> **SCD-merged rather than a raw event log**, and the bundle-schema constraints
> that only show up on an actual deploy →
> [`../../deep-dives/07-lakeflow-connect.md`](../../deep-dives/07-lakeflow-connect.md)
>
> Not required for the exam — the exam-relevant facts are all above.
