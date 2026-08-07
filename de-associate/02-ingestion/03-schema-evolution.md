# 2.3 — Schema Inference & Evolution ⭐

> **Objective:** Use Auto Loader with **schema enforcement and schema evolution** in batch modes to land data into Unity Catalog–governed tables.

The **five evolution modes** and the **rescued data column** are among the most precisely testable facts in Domain 2. Memorize them.

---

## Schema inference

### How it samples

> Auto Loader samples **"the first 50 GB or 1000 files that it discovers, whichever limit is crossed first."**

The FAQ phrases it as the **most recent by file modification time**: 50 GB of data or 1000 files.

- Inferred schema is stored in a **`_schemas` directory** inside `cloudFiles.schemaLocation`, tracking changes over time
- Takes "a couple of minutes for very large source directories" during **initial** inference; minimal impact during stream execution
- ⚠️ **If the source directory is empty, you must provide a schema** — there's no data to infer from

### Default types by format

| Format family | Inference behavior |
|---|---|
| **Untyped** (JSON, CSV, XML) | ⭐ Columns default to **strings** |
| **Typed** (Parquet, Avro) | Merges individual file schemas |

To get Spark's real type inference, set:

```python
.option("cloudFiles.inferColumnTypes", "true")   # default is false
```

### Enabling inference & evolution

```python
.option("cloudFiles.schemaLocation", "<path-to-schema>")
```

> **This one option turns on both schema inference and schema evolution.** No schema location → no evolution.

---

## Schema evolution modes ⭐⭐

Set with `cloudFiles.schemaEvolutionMode`:

| Mode | Behavior |
|---|---|
| ⭐ **`addNewColumns`** *(default when no schema is provided)* | **Stream fails with `UnknownFieldException`** after adding the new columns to the schema location; **restart the stream to resume** with the evolved schema |
| **`addNewColumnsWithTypeWidening`** | Adds new columns **and widens compatible types** (e.g. `int` → `long`) |
| **`rescue`** | **Never evolves the schema**; all new columns go into the **rescued data column** |
| **`failOnNewColumns`** | Stream **fails permanently**; requires you to **update the schema or remove the offending data** |
| **`none`** | **Ignores new columns**; no automatic schema updates |

> ⚠️ **The default is `addNewColumns` when a schema is *not* provided, and `none` when a schema *is* provided.**

### The `addNewColumns` gotcha ⭐

This trips people up: the default mode **fails the stream on a new column**. That is *by design* — the failure is how it hands you the evolved schema.

```
new column appears
      ↓
schema updated in schemaLocation
      ↓
stream FAILS with UnknownFieldException
      ↓
you restart the stream
      ↓
stream resumes with the evolved schema  ✅
```

In production this is handled by a job **retry policy** — the restart is automatic. (See Domain 4, Lakeflow Jobs retries.)

> From the FAQ: schema changes are "**evaluated on the fly**" during micro-batches without performance penalties, and on restart Auto Loader "**picks up the evolved schema from the schema location**."

---

## The rescued data column ⭐

Auto Loader automatically adds a **`_rescued_data`** column containing unmatched data **as JSON**.

It captures records with:
- **Missing columns**
- **Type mismatches**
- **Case mismatches**

It preserves **both the problematic values and the source file path**.

> **The point:** data that doesn't fit the schema is **never silently dropped** — it lands in `_rescued_data` so you can inspect and recover it. This is the *enforcement* half of "schema enforcement and evolution."

**Exam framing:** "how do you ensure malformed or unexpected fields aren't lost during ingestion?" → **the rescued data column**.

---

## Schema hints

Override inferred types **without supplying a full schema**:

```python
.option("cloudFiles.schemaHints", "date DATE, user_info.dob DATE")
```

- Uses **SQL-style** type declarations
- Works for **simple types, structs, arrays, and maps**
- Use it when inference gets a column wrong (e.g. a date read as a string) but you don't want to declare everything

---

## Type widening

`addNewColumnsWithTypeWidening` handles compatible promotions automatically — e.g. a column inferred as `int` that later receives `long` values widens rather than failing.

---

## 🔑 Remember

- Inference samples ⭐ **the first 50 GB or 1000 files, whichever comes first**
- Schema stored in a **`_schemas` directory** under `cloudFiles.schemaLocation`
- ⭐ **`cloudFiles.schemaLocation` is what enables both inference and evolution**
- **Untyped formats (JSON/CSV/XML) infer as STRING**; set **`inferColumnTypes=true`** for real types
- **Empty source directory ⇒ you must supply a schema**
- Five modes: ⭐ **`addNewColumns` (default) · `addNewColumnsWithTypeWidening` · `rescue` · `failOnNewColumns` · `none`**
- ⭐ **`addNewColumns` FAILS the stream with `UnknownFieldException`, then a restart resumes with the evolved schema** — the failure is intentional
- Default is **`addNewColumns` without a provided schema**, **`none` with one**
- **`rescue`** = never evolve, everything new → rescued column
- **`failOnNewColumns`** = permanent failure, manual intervention
- ⭐ **`_rescued_data`** captures **missing columns, type mismatches, case mismatches** — as JSON, with the **source file path**
- **`schemaHints`** override specific types without a full schema — works on **structs, arrays, maps** too
