# 7.1 — Anonymization and pseudonymization ⭐⭐

> **Objective:** "Apply **anonymization and pseudonymization** methods, such as **Hashing, Tokenization, Suppression, and generalization**, to confidential data."

⚠️ **Entirely new.** The Associate covers *access control* on sensitive data (row filters, column masks, ABAC). This is about **transforming the data itself**.

---

## The distinction that names the objective ⭐⭐

| | **Pseudonymization** | **Anonymization** |
|---|---|---|
| Original recoverable? | ⭐ **Yes** — with the key/mapping | ⭐ **No** |
| Still personal data? | ⚠️ **Yes, legally** | No |
| Techniques | Hashing, tokenization | Suppression, generalization |
| Use | Analytics needing joins | Public release, long-term retention |

⭐⭐ **Pseudonymized data is still personal data under GDPR.** Hashing an email doesn't take it out of scope — it reduces risk, it doesn't remove obligation. The docs are explicit that "eliminating the risk of reidentification often requires a complete deletion of PII data."

---

## The four techniques ⭐

### 1. Hashing — deterministic pseudonymization

> "Consistent hashing (also called **deterministic pseudonymization**) replaces sensitive data with a hashed value that is **the same across multiple tables**."

```sql
SELECT sha2(email, 256) AS email_hash FROM users;
```

| Property | |
|---|---|
| ⭐ **Deterministic** | Same input → same output, **so joins still work** |
| Reversible? | ⭐ **Not directly** — but ⚠️ **vulnerable to rainbow/dictionary attacks** on low-entropy inputs |
| ⚠️ **Salting** | A salt defeats those attacks, but ⚠️ **breaks cross-table joins unless the salt is shared** |

⭐⭐ **The tension is unavoidable: determinism is what makes hashing useful for analytics, and exactly what makes it attackable.** An unsalted `sha2(email)` can be reversed by anyone who hashes a list of known emails.

### 2. Tokenization

Replace the value with an unrelated token; keep the mapping in a **separate, tightly-controlled vault**.

| vs. hashing | |
|---|---|
| ⭐ **Reversible** with vault access | Hashing isn't |
| ⭐ **Not attackable by brute force** | The token carries no information |
| Cost | ⚠️ A vault to secure, operate and audit |

⭐ **Tokenization is the stronger choice where re-identification must be possible but tightly controlled** — the token itself leaks nothing.

### 3. Suppression

Remove or redact entirely.

```sql
SELECT
  user_id,
  NULL AS ssn,                                    -- dropped
  concat('***-**-', substring(ssn, 8, 4)) AS ssn_last4,   -- partial
  region
FROM users;
```

⭐ **Partial suppression is often the sweet spot** — last-4 digits support customer service without exposing the identifier.

### 4. Generalization

Reduce precision until individuals stop being distinguishable.

```sql
SELECT
  floor(age / 10) * 10          AS age_band,      -- 34 -> 30
  left(postcode, 3)             AS postcode_area, -- SW1A 1AA -> SW1
  date_trunc('MONTH', birth_date) AS birth_month
FROM users;
```

⚠️ **Generalization is where re-identification usually survives.** A rare combination — age band + postcode area + condition — can still identify one person. **Quasi-identifiers combine.**

---

## Choosing ⭐

| Requirement | Technique |
|---|---|
| Join across tables on a person, without their identity | ⭐ **Deterministic hashing** |
| Re-identify later, under strict control | ⭐ **Tokenization** |
| Field never needed | ⭐ **Suppression** |
| Aggregate analysis only | ⭐ **Generalization** |
| Different users see different fidelity | **Column masks / ABAC** 🔗 |
| ⭐ **Legally erase** | ⭐ **Deletion** — not any of the above |

> ⭐⭐ **The last row is the one to internalise.** Databricks states plainly that "the safest option is complete erasure." Masking satisfies *access control*; only deletion satisfies *erasure*.
>
> [`03-purging-retention.md`](03-purging-retention.md)

---

## Where to apply it ⭐

| Layer | Approach |
|---|---|
| **Bronze** | ⭐ Keep raw — it's the reprocessable source of truth. Restrict access hard |
| ⭐ **Silver** | ⭐ **Apply pseudonymization here** — the transformation boundary |
| **Gold** | Generalize for analytics |
| **Access-time** | Column masks / ABAC for per-user fidelity |

⚠️ **Anonymizing in bronze destroys reprocessability.** If the transformation is wrong you cannot recover — bronze is the single source of truth precisely because it's untouched. Protect it with **access control** instead.

⭐ Access-control alternatives are unchanged: [`../../de-associate/07-governance/06-row-column-security.md`](../../de-associate/07-governance/06-row-column-security.md) · [`../../de-associate/07-governance/07-abac-policies.md`](../../de-associate/07-governance/07-abac-policies.md)

---

## 🔑 Remember

- ⭐⭐ **Pseudonymization is reversible and still legally personal data; anonymization is not reversible**
- **Hashing and tokenization pseudonymize; suppression and generalization anonymize**
- ⭐ **Deterministic hashing preserves joins** — `sha2(col, 256)`
- ⚠️⭐ **Unsalted hashes are vulnerable to dictionary attacks**; salting protects but **breaks cross-table joins**
- ⭐ **Tokenization is reversible via a vault and leaks nothing** — stronger, but a vault to operate
- **Suppression** removes; ⭐ **partial suppression** (last 4) is often enough
- ⚠️ **Generalization is where re-identification survives** — quasi-identifiers combine
- ⭐ **Apply in silver, not bronze** — anonymizing bronze destroys reprocessability
- ⭐⭐ **Masking ≠ erasure. Only deletion is erasure.**
