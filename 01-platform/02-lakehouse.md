# 1.2 — The Lakehouse & Medallion Architecture

> **Objective:** Understand the core components of the Databricks Data Intelligence Platform.
>
> Sources: [Lakehouse](https://docs.databricks.com/aws/en/lakehouse/) · [Medallion](https://docs.databricks.com/aws/en/lakehouse/medallion)

---

## What a lakehouse is

"A data management system that **combines the benefits of data lakes and data warehouses**."

It exists so organizations don't have to maintain **separate systems** for different analytical workloads (ML vs. BI).

| | Traditional data warehouse | Traditional data lake | **Lakehouse** |
|---|---|---|---|
| BI performance | Good | Poor | **Good** |
| Varied data types | Slow to process | Good | **Good** |
| Cost | High | Low | **Low** |
| Validation / reliability | Strong | Often lacking | **Strong** |
| Open formats | No (proprietary) | Yes | **Yes** |

Result: "open, direct access to data stored in **standard data formats**" combined with "**low query latency and high reliability** for BI and advanced analytics."

---

## Three foundational technologies

| Technology | Role in the lakehouse |
|---|---|
| **Apache Spark** | Scalable distributed processing, with **compute decoupled from storage** |
| **Delta Lake** | Optimized **storage layer** — ACID transactions, schema enforcement |
| **Unity Catalog** | **Governance** — fine-grained access control, data lineage |

> These three are the answer to "what are the core components of the platform?"

---

## Architectural layers

| Layer | What happens |
|---|---|
| **Ingestion** | Raw data from various sources and formats lands here; converted to **Delta tables** with schema validation and governance registration |
| **Processing & Curation** | Cleanse and enrich; schema-on-write plus Delta **schema evolution** without disrupting downstream workflows |
| **Serving** | Polished, optimized data serving ML, analytics, and BI — all under **unified governance** |

---

## Medallion architecture

"A data design pattern used to **organize data logically**." Goal: "**incrementally and progressively improve the structure and quality of data** as it flows through each layer."

### Bronze — Raw

- Raw ingestion **without validation**, data kept "in its original formats"
- **Appended incrementally** over time
- Serves as "the **single source of truth**, preserving the data's fidelity"
- Retains all historical records → enables **reprocessing and auditing**
- Accepts streaming and batch from cloud storage, message buses, federated systems
- **Users:** data engineers, data operations, compliance & audit teams

### Silver — Validated

- **Schema enforcement**, **data deduplication**, **normalization**
- Resolves data quality issues: **null values, late-arriving data**
- Structures data into "a more consumable format for downstream processing"
- Begins data modeling for semi-structured information
- **Users:** data engineers, data analysts, data scientists

### Gold — Enriched

- "**Aggregated** data tailored for analytics and reporting"
- "**Aligns with business logic** and requirements"
- Optimized for **query and dashboard performance**
- Typically **fewer datasets** than preceding layers
- **Users:** business analysts, BI developers, data scientists, ML engineers, executives, operational teams

```
   BRONZE          →         SILVER          →         GOLD
   raw, as-is                cleaned                   aggregated
   append-only               deduped, typed            business logic
   single source             null/late handled         BI-optimized
   of truth                  normalized                fewest datasets
   ─────────────             ─────────────             ─────────────
   engineers,                engineers,                analysts, BI,
   ops, audit                analysts, DS              ML, execs
```

> Deeper coverage of building each layer → `../03-transformation/` (Domain 3, 22%).

---

## 🔑 Remember

- Lakehouse = **data lake economics + data warehouse reliability**, on **open formats**
- The three pillars: **Apache Spark + Delta Lake + Unity Catalog**
- Layers: **Ingestion → Processing/Curation → Serving**
- **Bronze = raw & the single source of truth** (not silver — this is a common trap)
- **Silver = validated**: schema enforcement, dedup, normalization, nulls, late arrivals
- **Gold = enriched**: aggregated, business-aligned, **fewest datasets**
- Medallion **progressively improves structure and quality**, layer by layer
