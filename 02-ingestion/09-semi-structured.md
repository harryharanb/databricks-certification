# 2.9 — Semi-Structured & Nested Data

> **Objective:** Ingest **semi-structured and unstructured data** (for example, **JSON and nested data**) via Lakeflow Connect and other managed connectors into Unity Catalog–governed Delta tables.

---

## Four ways to store semi-structured data ⭐

| Storage method | Read performance | Write performance | Stats / data skipping |
|---|---|---|---|
| ⭐ **`VARIANT`** (DBR 15.3+) | **Good** — "optimized encoding that outperforms JSON strings for reads and writes" | **Good** | — |
| **Structs** | ⭐ **Best on read** | — | ✅ **Supports data skipping and statistics** |
| **Maps / Arrays** | Balanced | Balanced | ❌ **Statistics cannot be collected** |
| **JSON strings** | ⚠️ **Worst on read** — "must parse the entire string for every query" | Good | ❌ |

### When to use each

| Method | Use when |
|---|---|
| **`VARIANT`** | ⭐ **Recommended for most semi-structured JSON use cases** (DBR 15.3+) |
| **Structs** | Schema is **known and stable**, and you want **best read performance** with **native column functionality** |
| **Maps / Arrays** | Semi-structured datasets with **around 500 fields** |
| **JSON strings** | **Rapidly evolving schemas** where flexibility beats performance |

---

## Querying JSON strings — the `:` operator

Store JSON in a single string column and navigate with **colon notation**:

```sql
SELECT raw:user.name, raw:events[0].type
FROM bronze_raw;
```

This is flexible, but ⚠️ **the worst performing option on read** — every query re-parses the whole string.

---

## ⭐ The key performance rule

> For **frequently filtered** fields stored as JSON or maps, Databricks recommends **extracting them into separate columns**, because:
>
> "**Stats collection, partitioning, and clustering are not available for fields within JSON strings or maps.**"

**Exam framing:** "queries filtering on a nested JSON field are slow — what do you do?" → **extract that field into its own column** so statistics, partitioning, and clustering apply.

---

## The ingestion pattern for nested JSON

```
1. LAND raw JSON            → bronze (Auto Loader / read_files / COPY INTO)
   nested structure intact, _rescued_data catches surprises
                ↓
2. FLATTEN & TYPE           → silver
   explode arrays, navigate structs, cast types,
   promote hot filter fields to real columns
                ↓
3. AGGREGATE                → gold
```

Relevant tools (detail in Domain 3):
- **`explode`** — arrays → rows
- **struct navigation** — `col.field.subfield`
- **`from_json`** — parse a JSON string into a struct given a schema
- **`:` operator** — query JSON strings directly
- **Higher-order functions** — operate on arrays without exploding

---

## Ingesting nested data with Auto Loader

Recall from `03-schema-evolution.md`:

- **JSON is an untyped format → columns infer as STRING** unless `inferColumnTypes = true`
- **`schemaHints` works on structs, arrays, and maps** — e.g. `"user_info.dob DATE"` reaches into a nested field
- ⭐ **`_rescued_data`** catches fields that don't match — critical for evolving nested JSON
- `'multiLine' = 'true'` (`COPY INTO` FORMAT_OPTIONS) for **multi-line JSON objects**

---

## Unstructured data

- Auto Loader supports **`BINARYFILE`** format, plus **beta FILE references** for documents and images
- `read_files` with `format => 'binaryFile'` reads unstructured files; select `_metadata` for file details:

```sql
SELECT * EXCEPT (content), _metadata
FROM read_files('/Volumes/catalog/schema/volume', format => 'binaryFile');
```

- Managed **file source connectors** cover **Google Drive** and **SharePoint**

---

## 🔑 Remember

- Four storage options: ⭐ **`VARIANT` · structs · maps/arrays · JSON strings**
- ⭐ **`VARIANT` (DBR 15.3+) is recommended for most semi-structured JSON**
- **Structs = best read performance** and ⭐ **the only option supporting data skipping + statistics**
- ⚠️ **Statistics cannot be collected on maps or arrays**, or on fields inside JSON strings
- **JSON strings = worst read performance** — the whole string is parsed every query
- Maps/arrays suit datasets with **~500 fields**
- ⭐ **Extract frequently filtered fields into real columns** — stats, partitioning, and clustering don't reach inside JSON or maps
- Query JSON strings with the **`:` operator**
- **`schemaHints` can target nested fields** (`user_info.dob DATE`)
- **`_rescued_data`** is the safety net for evolving nested JSON
- **`multiLine = true`** for multi-line JSON
- Unstructured: **`BINARYFILE`** format, **`_metadata`** column, **Google Drive / SharePoint** managed connectors
