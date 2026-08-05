# 2.4 — File Detection Modes: Directory Listing vs. File Notification ⭐

> **Objective:** Use Auto Loader … **in batch modes (for example, directory listing or file notification)** to land data into Unity Catalog–governed tables.

The objective names both modes explicitly. Expect a question on **which to choose**.

---

## Side-by-side ⭐

| | **Directory listing** | **File notification** |
|---|---|---|
| **How it finds files** | **Lists the input directory** | **Subscribes to cloud file events** |
| **Setup required** | ⭐ **Minimal — just storage read access** | Notification + queue services (Databricks can create them) |
| **Permissions needed** | Low | ⭐ **Higher** — SNS/SQS/Event Grid/Pub-Sub permissions |
| **Scale** | Limited by LIST API throughput | ⭐ **Millions of files per hour** |
| **Cost at scale** | ⚠️ **High — continuous `LIST` API calls** | ⭐ **Lower** |
| **Speed** | Slower | ⭐ **"Faster and more scalable"** |
| **Best for** | Infrequent, smaller-scale ingestion | High-volume, cost-sensitive, continuous pipelines |
| **Ordering guarantee** | ❌ None | ❌ None |

### ⭐ The default recommendation

> Databricks recommends **"file notification mode using file events on external locations instead of directory listing mode for most workloads, particularly with continuous triggers such as `Trigger.ProcessingTime`."**
>
> Reason: **"directory listing mode continuously lists the entire directory and can significantly increase `LIST` API costs."**

---

## Directory listing mode

### How it works

Auto Loader identifies new files by **scanning the input directory**. Unlike standard Spark (which lists all subdirectories in parallel), Databricks optimized this to use **"a flattened response from storage,"** significantly reducing API calls.

Example given in the docs: processing daily hourly data takes ~**8,761 API calls** with traditional methods; directory listing mode reduces this substantially based on each provider's page size:

| Storage | Results per response |
|---|---|
| **S3** | 1,000 |
| **ADLS** | 5,000 |
| **GCS** | 1,024 |

### When to use it

- **Minimal setup** — only cloud storage access permissions
- Appropriate for **infrequent, smaller-scale** ingestion
- Requires **DBR 9.1+** for optimal performance

### Incremental listing — ⚠️ DEPRECATED

- Was available for S3, ADLS, GCS; leveraged **lexical file ordering**
- `cloudFiles.useIncrementalListing = auto` let Auto Loader detect applicable directories
- ⚠️ **Deprecated** — "Databricks recommends using file notification mode with file events instead"
- Never guaranteed file **processing order**

---

## File notification mode

### How it works

> "In file notification mode, Auto Loader **automatically sets up a notification service and queue service** that subscribes to file events from the input directory."

Instead of scanning, it **listens** for file-creation events.

### Cloud services per provider ⭐

| Cloud storage | Notification service | Queue service | Resource limit |
|---|---|---|---|
| **Amazon S3** | **AWS SNS** | **AWS SQS** | **100 per bucket** |
| Azure Data Lake | Azure Event Grid | Azure Queue Storage | 500 per account |
| **Google Cloud Storage** | **Google Pub/Sub** | **Google Pub/Sub** | 100 per bucket |
| Azure Blob Storage | Azure Event Grid | Azure Queue Storage | 500 per account |

> For AWS, memorize: **SNS (notification) + SQS (queue)**.

### Two configuration approaches

| | **File events** ⭐ *(recommended)* | **Classic mode** |
|---|---|---|
| Queues | **One notification queue per external location**, Databricks-managed | **One queue per Auto Loader stream**, user-managed |
| Credentials | Minimal user-supplied | **Elevated cloud permissions** |
| Queue limits | **Eliminates per-stream queue creation limits** | Subject to the per-bucket/account limits above |
| Setup | Minimal | Manual resource configuration |

### Required permissions (AWS)

An **IAM policy covering SNS, SQS, and S3 bucket notification operations**, attached to your IAM user or role.

### Advantages

- Processing **millions of files hourly**
- **Automatic Databricks resource management**
- **Fewer IAM policies** required
- **Eliminates per-stream queue creation**

### Limitations ⚠️

| Limitation | Detail |
|---|---|
| **Cache expiry** | "If Auto Loader runs **infrequently**, this cache can expire, and Auto Loader **falls back to directory listing**" |
| **No ordering** | "Does not guarantee the order in which files are discovered or processed" |
| **Event delivery** | Cloud providers **don't guarantee 100% event delivery** in rare conditions — mitigate with **`cloudFiles.backfillInterval`** |
| **Run cadence** | With file events, run streams **at least every 7 days** to keep incremental discovery |

---

## Decision guide

| Scenario | Mode |
|---|---|
| Small volume, runs occasionally, minimal setup wanted | **Directory listing** |
| High file volume, continuous trigger, `LIST` API costs are a problem | ⭐ **File notification (file events)** |
| Millions of files per hour | **File notification** |
| Limited cloud permissions available | **Directory listing** |
| Extremely latency-sensitive | **Classic file notification mode** |
| Need guaranteed processing order | ❌ **Neither** — no mode guarantees ordering |

---

## 🔑 Remember

- ⭐ **Directory listing = lists the directory. File notification = subscribes to cloud events.**
- ⭐ **Databricks recommends file notification for most workloads** — directory listing drives up **`LIST` API costs**
- Directory listing: **minimal setup, only storage read access** — the low-permission option
- File notification: **faster and more scalable**, handles **millions of files/hour**, needs **more permissions**
- ⭐ **AWS: SNS (notification) + SQS (queue)**; limit **100 per bucket**
- **GCS: Pub/Sub for both** · **Azure: Event Grid + Queue Storage**, 500 per account
- ⭐ **File events (recommended) = one Databricks-managed queue per external location**; classic = one queue per stream
- **Neither mode guarantees file ordering**
- File notification **falls back to directory listing** if the cache expires from infrequent runs
- Use **`backfillInterval`** to cover missed cloud events
- **Incremental listing (`useIncrementalListing`) is deprecated**
