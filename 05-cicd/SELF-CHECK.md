# Domain 5 — Self-Check

**10% of the exam.** Answer without looking. Miss more than three → reread `CHEATSHEET.md`.

---

## Git Folders

1. What was the previous name for Git Folders? For Asset Bundles?
2. Name the five supported Git providers.
3. Where do you configure Git credentials, and what two authentication methods exist?
4. ⭐ What permission level do Git credentials need for private repositories?
5. ⚠️ What token type does Azure DevOps require, and what does it *not* support?
6. How many Git credentials can a user store?
7. ⭐ What single UI action commits and sends changes to the remote?
8. ⭐ Are notebook outputs included in commits by default?
9. Where are pull requests actually created?
10. What does `git reset --hard` do to your work?
11. ⭐⭐ How many users should perform Git operations on a single Git folder, and what's the recommended team pattern?

## Bundles

12. ⭐ What is a bundle, in one sentence?
13. Name four resource types a bundle can deploy.
14. How many `databricks.yml` files does a bundle have, and where does it live?
15. ⭐ A team proposes using notebook revision history as their versioning system. What's wrong with that?
16. ⭐ What's the division of labor between Git Folders and bundles?

## databricks.yml

17. Which top-level mapping is required, and which field within it is required?
18. ⭐ What does the `resources` mapping declare, and what is a resource key used for?
19. ⭐⭐ How many targets can be marked `default: true`?
20. What two forms can `run_as` take?
21. What does `include` do?
22. What does `bundle.git` track, and which deployment mode uses it?

## Variables

23. ⭐ What's the difference between a substitution and a custom variable, syntactically?
24. Name three built-in substitutions.
25. ⭐⭐ List the five ways to set a variable value, in precedence order.
26. What's the environment variable prefix for bundle variables?
27. Where does `variable-overrides.json` live?
28. ⭐ How do you define a variable holding a whole cluster spec rather than a string?
29. ⭐ What problem do lookup variables solve? Name four lookup types.
30. What command verifies that variables and substitutions resolve correctly?

## Deployment modes

31. ⭐⭐ How many deployment modes exist? What are they? Where does "test" fit?
32. ⭐ In development mode, what prefix is applied to resources?
33. ⭐⭐ What happens to job schedules and triggers in development mode?
34. How do you unpause a single job's schedule in development mode?
35. ⭐⭐ Which mode allows `--cluster-id` override at deploy time, and which forbids it?
36. ⭐ What does production mode validate about pipelines? About Git?
37. How do you bypass Git branch validation?
38. ⭐ What extra validations apply in production mode when you're *not* using a service principal?
39. ⭐ What is the `presets` mapping for, and what's the precedence order with mode defaults?

## CLI

40. What is the Databricks CLI, fundamentally?
41. ⭐ Which CLI versions are GA, preview, and legacy?
42. ⭐⭐ What's the standard command sequence for a CI/CD deployment?
43. ⭐ What does `bundle validate` check?
44. ⭐ Which flag makes `deploy` non-interactive, and why does CI need it?
45. What does `bundle plan` do?
46. ⚠️ What does `bundle destroy` do?
47. Which flag is described as "not recommended for production"?
48. ⭐ You have jobs already built in the UI and want them under bundle management without recreating them. Which two commands?
49. Name four global CLI flags.

## CI/CD workflow

50. Name the seven steps of the recommended CI/CD flow.
51. ⭐⭐ When promoting the same codebase to dev, test, and prod, what actually changes between deployments?
52. ⭐⭐ Should CI/CD authenticate as a user or a service principal?
53. ⭐ What authentication approach eliminates the need for Databricks secrets?
54. Which three CI/CD platforms are supported?
55. Name three official CI/CD best practices.

---

<details>
<summary><strong>Answers</strong></summary>

1. **Databricks Repos → Git Folders.** **Databricks Asset Bundles (DABs) → Declarative Automation Bundles.**
2. **GitHub, GitLab, Azure DevOps, Bitbucket, AWS CodeCommit.**
3. **Settings → Linked accounts → Add Git credential.** **Personal Access Token (PAT)** or **OAuth** account linking.
4. ⭐ **Write** permissions — required for private repos or to modify a public one.
5. ⚠️ An **Azure DevOps personal access token**. It does **not support Microsoft Entra ID tokens**.
6. ⭐ **Maximum 10** per user (and up to 10 per group per workspace); one default per provider.
7. ⭐ **"Commit & Push"** — a single combined action.
8. ⭐ **No** — "notebook outputs aren't included in commits by default when notebooks are saved in source file formats."
9. **In the Git provider**, via the Databricks Git integration.
10. It "replaces branch contents with another branch's state" — you **lose all uncommitted *and* committed changes**.
11. ⭐⭐ **Only one user per Git folder.** Each team member should have **their own Git folder**, working in **separate development branches**, sharing configuration via copy-link.
12. An **infrastructure-as-code tool using YAML alongside source code** to bring source control, code review, testing, and CI/CD to Databricks data and AI projects.
13. Any four: **Lakeflow Jobs, Lakeflow Pipelines, dashboards, model serving endpoints, MLflow experiments, MLflow registered models**.
14. **Exactly one**, at the **project root**.
15. ⭐ **Notebook revision history is not source control** — it doesn't version the resource definitions, doesn't support branching/review, and can't promote across environments. Use bundles versioned in Git.
16. ⭐ **Git Folders version the code** (interactive development in the workspace); **bundles deploy and promote resources** (automated CI/CD). They're complementary.
17. **`bundle`** is required; **`bundle.name`** is required within it.
18. ⭐ The Databricks objects the bundle manages (jobs, pipelines, dashboards, models), each under a **unique key**. The key is what you pass to **`databricks bundle run <key>`** and `deployment bind`.
19. ⭐⭐ **One and only one.**
20. **`user_name`** or **`service_principal_name`**.
21. Pulls in **additional configuration files using glob patterns**, enabling a modular multi-file bundle.
22. **Origin URL and branch.** ⭐ **Production mode** uses it for Git branch validation.
23. ⭐ Substitutions are **built-in** and referenced directly (`${bundle.target}`); custom variables are **declared by you** and referenced with the **`var.` prefix** (`${var.catalog}`).
24. Any three: `${bundle.name}`, `${bundle.target}`, `${workspace.current_user.userName}`, `${workspace.current_user.short_name}`, `${resources.jobs.<name>.id}`.
25. ⭐⭐ **1. `--var` CLI flag · 2. `BUNDLE_VAR_<name>` environment variable · 3. `variable-overrides.json` · 4. per-target `variables:` · 5. `default` value.**
26. **`BUNDLE_VAR_`**
27. **`.databricks/bundle/<target>/variable-overrides.json`**
28. ⭐ Set **`type: complex`** — otherwise the variable is treated as a string.
29. ⭐ They **resolve an object's ID from its name at deploy time**, because the same cluster/warehouse has a **different ID in every workspace**. Any four: **cluster, job, pipeline, warehouse, service_principal, metastore, dashboard, query, alert, instance_pool, cluster_policy, notification_destination**.
30. **`databricks bundle validate --output json`**
31. ⭐⭐ **Two: `development` and `production`.** "Test" is a **target**, typically using `mode: development` (optionally with custom `presets`).
32. ⭐ **`[dev ${workspace.current_user.short_name}]`** — plus a `dev` tag on jobs and pipelines.
33. ⭐⭐ **All job schedules and triggers are automatically PAUSED.**
34. Set **`schedule.pause_status: UNPAUSED`** on that job.
35. ⭐⭐ **Development mode allows `--cluster-id` override; production mode does NOT.**
36. ⭐ That all Lakeflow pipelines have **`development: false`**, and that the **current Git branch matches the configured branch** (optional check).
37. The **`--force`** flag.
38. ⭐ It validates that **`artifact_path`, `file_path`, `root_path`, and `state_path` are not user-specific**, and that **`run_as` and `permissions` are explicitly defined**.
39. ⭐ To **override mode defaults** (`name_prefix`, `pipelines_development`, `trigger_pause_status`, `jobs_max_concurrent_runs`). Precedence: **resource-level settings > presets > mode defaults**.
40. A **command-line wrapper around the Databricks REST API** for interacting with the platform from a terminal or automation scripts.
41. ⭐ **1.0.0+ = GA · 0.205–0.299 = Public Preview · 0.18 and below = legacy, unsupported.**
42. ⭐⭐ **`validate` → (`plan`) → `deploy` → `run`.**
43. ⭐ **Bundle configuration syntax**, and it outputs bundle identity (name, target, workspace, validation status). It's also how you confirm **variables and substitutions resolve**.
44. ⭐ **`--auto-approve`** — CI has no one available to answer interactive confirmation prompts.
45. ⭐ **Displays the deployment actions without making changes** — previews resource modifications.
46. ⚠️ **Permanently removes** deployed jobs, pipelines, and artifacts.
47. **`--select`** (deploy only specific resources).
48. ⭐ **`databricks bundle generate`** (creates config from the existing resources) then **`databricks bundle deployment bind`** (links the bundle resource to the existing one, **preserving its data**).
49. Any four: **`-p/--profile`, `-t/--target`, `--var`, `--debug`, `-o/--output`.**
50. **Version → Code → Build → Deploy → Test → Run → Monitor.**
51. ⭐⭐ **Only the `--target`** — and with it the target's variables, deployment mode, workspace host, and run-as identity. The **codebase and `databricks.yml` are identical**.
52. ⭐⭐ **A service principal** — Databricks recommends service principals rather than user credentials for CI/CD.
53. ⭐ **Workload identity federation** — described as the most secure approach.
54. **GitHub Actions** (with a purpose-built action), **Azure DevOps**, and **Jenkins**.
55. Any three: **use bundles as the primary CI/CD tool · implement version control for all infrastructure definitions · automate testing (e.g. pytest) · monitor production workloads to resolve issues rapidly.**

</details>
