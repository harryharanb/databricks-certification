# 1.1 — Python project structure for bundles

> **Objective:** "Design and implement a **scalable Python project structure** optimized for Declarative Automation Bundles (DABs), enabling **modular development, deployment automation, and CI/CD integration**."

🔗 Bundle fundamentals — `databricks.yml`, targets, variables, deployment modes — are unchanged → [`../../de-associate/05-cicd/`](../../de-associate/05-cicd/). This is about how to lay out **Python code** inside one.

---

## The shape ⭐

```
my_project/
├── databricks.yml              bundle · variables · targets
├── resources/                  jobs, pipelines, schemas, volumes
│   └── job-etl.yml
├── src/
│   ├── my_package/             ⭐ importable, testable business logic
│   │   ├── __init__.py
│   │   ├── transforms.py         pure DataFrame functions
│   │   ├── quality.py
│   │   └── io.py
│   ├── pipelines/              thin pipeline definitions
│   │   └── bronze_to_silver.py
│   └── notebooks/              thin entry points
│       └── run_etl.py
├── tests/
│   ├── unit/                   ⭐ no workspace needed
│   └── integration/            runs against a dev target
├── pyproject.toml              package metadata + dependencies
└── requirements-dev.txt
```

⭐ **The principle: logic lives in an importable package; notebooks and pipeline files are thin wrappers.** That's what makes it testable, because `tests/unit` can `import my_package` and call functions directly — impossible if the logic sits in notebook cells.

> This is the same argument as `DataFrame.transform` in [`07-testing.md`](07-testing.md), applied at the project level.

---

## Wheel-based deployment ⭐

Package `src/my_package` as a wheel, built and deployed by the bundle:

```yaml
artifacts:
  my_package:
    type: whl
    build: python -m build --wheel
    path: .

resources:
  jobs:
    etl_job:
      tasks:
        - task_key: transform
          python_wheel_task:
            package_name: my_package
            entry_point: run_etl          # a console_scripts entry point
          libraries:
            - whl: ../dist/*.whl
```

| Approach | When |
|---|---|
| ⭐ **`python_wheel_task`** | Production. Versioned, testable, dependency-managed |
| **`notebook_task`** | Interactive work, or when you want notebook output visible in the run |
| **`spark_python_task`** | A standalone script |

⭐ **The wheel path is what "deployment automation" means in the objective** — code is built, versioned and installed rather than synced as loose files.

---

## Keeping notebooks thin

```python
# src/notebooks/run_etl.py
# Databricks notebook source
from my_package.transforms import clean_nulls, standardize_types
from my_package.io import read_bronze, write_silver

dbutils.widgets.text("catalog", "lakehouse_dev")
catalog = dbutils.widgets.get("catalog")

df = read_bronze(spark, catalog)
result = df.transform(clean_nulls).transform(standardize_types)
write_silver(result, catalog)
```

⭐ **Everything importable, nothing clever in the notebook.** The notebook handles widgets and wiring; the package handles logic. Unit tests never touch the notebook.

---

## Environment separation

Per-target variables carry environment differences — never branching logic in code:

```yaml
targets:
  dev:  { variables: { catalog: lakehouse_dev  } }
  prod: { variables: { catalog: lakehouse_prod } }
```

⚠️ **Avoid `if env == "prod"` inside Python.** It makes the dev path untested by construction — the branch that matters only executes in production.

> Variable precedence: [`../../de-associate/05-cicd/04-variables-overrides.md`](../../de-associate/05-cicd/04-variables-overrides.md)

---

## Worked example in this repo

[`../../lakehouse/`](../../lakehouse/) is a working bundle with this shape — `resources/` for definitions, `src/` split by concern, environment differences in per-target variables.

⚠️ **It is deliberately simpler than the above:** notebook tasks rather than wheels, no `src/my_package`. It was built for the Associate exam, where wheels aren't an objective. Treat it as the bundle mechanics reference and this file as the production layout.

---

## 🔑 Remember

- ⭐ **Logic in an importable package; notebooks and pipeline files are thin wrappers**
- That structure is what makes ⭐ **unit tests possible without a workspace**
- ⭐ **`python_wheel_task` for production**, notebook tasks for interactive work
- Build wheels through the bundle's **`artifacts`** block
- ⭐ **Environment differences belong in per-target variables, not `if` statements in code**
- Split `tests/unit` (no workspace) from `tests/integration` (deployed target)
