# Wrong Answer Log

Log every miss here. **The pattern across misses matters more than any individual question.**

---

## Score tracker

| Attempt | Date | Exam | Score | % | D1 | D2 | D3 | D4 | D5 | D6 | D7 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | | Exam 1 | ___/45 | ___% | /3 | /9 | /10 | /7 | /5 | /4 | /7 |
| 2 | | Exam 2 | ___/45 | ___% | /3 | /10 | /10 | /7 | /4 | /5 | /6 |
| 3 | | | | | | | | | | | |
| 4 | | | | | | | | | | | |

**Pass guide:** 32+ (71%) borderline · 36+ (80%) ready · 40+ (89%) comfortable

---

## Misses

Copy this block for each wrong answer.

```
### Exam __ · Q__ · Domain __

Topic:
My answer:          Correct answer:
Why I got it wrong:
  [ ] Didn't know the fact
  [ ] Knew it but misread the scenario
  [ ] Confused two similar concepts — which?
  [ ] Fell for a distractor — which one, and why was it tempting?
  [ ] Ran out of time / guessed
Study file to reread:
```

---

### Exam 1 · Q__ · Domain __

Topic:
My answer:          Correct answer:
Why I got it wrong:
Study file to reread:

---

### Exam 1 · Q__ · Domain __

Topic:
My answer:          Correct answer:
Why I got it wrong:
Study file to reread:

---

### Exam 1 · Q__ · Domain __

Topic:
My answer:          Correct answer:
Why I got it wrong:
Study file to reread:

---

## Concept confusion checklist

Tick anything you've mixed up. These are the pairs most likely to cost you points.

| Confused pair | Got it? |
|---|---|
| PySpark `union()` (keeps dupes) vs. SQL `UNION` (removes) | ☐ |
| `distinct()` (all columns) vs. `dropDuplicates(subset)` | ☐ |
| `explode()` (drops NULL rows) vs. `explode_outer()` | ☐ |
| `summary()` (has percentiles) vs. `describe()` | ☐ |
| Managed table DROP (deletes data) vs. external (keeps it) | ☐ |
| `Upstream failed` vs. `Excluded` in Run if conditions | ☐ |
| Cooldown (rate cap) vs. debouncing (wait for burst to end) | ☐ |
| Directory listing vs. file notification mode | ☐ |
| Auto Loader `inferColumnTypes` (false) vs. `read_files` (true) | ☐ |
| View vs. materialized view vs. streaming table | ☐ |
| Row filter (which rows) vs. column mask (which values) | ☐ |
| `is_account_group_member()` vs. `is_member()` (legacy) | ☐ |
| Enforced constraints (NOT NULL, CHECK) vs. informational (PK, FK, UNIQUE) | ☐ |
| Retries (automatic) vs. repair (manual) | ☐ |
| `mode: development` vs. `mode: production` | ☐ |
| `spark.default.parallelism` (RDD) vs. `spark.sql.shuffle.partitions` (SQL/DF) | ☐ |
| Driver OOM (bigger driver) vs. executor OOM (more partitions) | ☐ |
| Spill fix: MORE partitions, not fewer | ☐ |
| Run history 60 days vs. runs-list filter 48 hours | ☐ |
| Managed drop recovery 7 days vs. conversion rollback 14 days | ☐ |

---

## Recurring themes

After 2+ attempts, write down the patterns you notice:

**Domains I consistently score lowest in:**


**Concepts I keep confusing:**


**Question styles that trip me up** (e.g. "which is *not*", long scenarios, similar-sounding options):


**Facts I need to brute-force memorize:**


---

## Pre-exam final review

The night before, reread **only** the cheat sheets for your two weakest domains, plus the confusion checklist above.

[Platform](../01-platform/CHEATSHEET.md) · [Ingestion](../02-ingestion/CHEATSHEET.md) · [Transformation](../03-transformation/CHEATSHEET.md) · [Lakeflow Jobs](../04-lakeflow-jobs/CHEATSHEET.md) · [CI/CD](../05-cicd/CHEATSHEET.md) · [Troubleshooting](../06-troubleshooting/CHEATSHEET.md) · [Governance](../07-governance/CHEATSHEET.md)
