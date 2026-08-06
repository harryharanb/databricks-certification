#!/usr/bin/env bash
# =============================================================================
# bootstrap-connections.sh — create/reconcile Unity Catalog connections
#
# WHY THIS EXISTS
#
# `connections` is NOT a Declarative Automation Bundle resource type. Verified
# against bundle/schema/jsonschema.json in databricks/cli: 33 resource types
# exist and none of them is `connections`.
#
# So a UC connection cannot be created by `databricks bundle deploy`, even
# though the ingestion pipeline that REFERENCES it can. This script closes that
# gap and MUST RUN BEFORE `bundle deploy`, because deploying a pipeline whose
# connection_name does not resolve will fail.
#
#   bootstrap-connections.sh <target>   <-- FIRST
#   databricks bundle deploy -t <target>
#
# IDEMPOTENT: uses get-then-create-or-update, so it is safe to run on every
# CI execution.
#
# CREDENTIALS never touch Git. Templates carry __PLACEHOLDER__ tokens that are
# substituted at runtime from environment variables, which in CI come from your
# secret store.
#
# USAGE
#   export SF_HOST=... SF_CLIENT_ID=... SF_CLIENT_SECRET=...
#   ./bootstrap-connections.sh dev
#   ./bootstrap-connections.sh prod --dry-run
# =============================================================================

set -euo pipefail

TARGET="${1:-}"
DRY_RUN=false
[[ "${2:-}" == "--dry-run" ]] && DRY_RUN=true

if [[ -z "$TARGET" ]]; then
  echo "usage: $0 <dev|test|prod> [--dry-run]" >&2
  exit 1
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEMPLATES="$SCRIPT_DIR/templates"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

# -----------------------------------------------------------------------------
# Connection names PER TARGET.
#
# These MUST match the per-target `variables:` in databricks.yml -- that is the
# contract between this script and the bundle. Prod deliberately does not
# follow the dev/test convention, because real production names rarely do.
# -----------------------------------------------------------------------------
case "$TARGET" in
  dev)   SF_NAME="salesforce_dev"            ; MSSQL_NAME="sqlserver_dev"        ;;
  test)  SF_NAME="salesforce_test"           ; MSSQL_NAME="sqlserver_test"       ;;
  prod)  SF_NAME="sfdc_production_readonly"  ; MSSQL_NAME="mssql_sales_cdc_prod" ;;
  *)     echo "unknown target: $TARGET (expected dev|test|prod)" >&2; exit 1     ;;
esac

echo "target      : $TARGET"
echo "salesforce  : $SF_NAME"
echo "sqlserver   : $MSSQL_NAME"
echo "dry run     : $DRY_RUN"
echo

# -----------------------------------------------------------------------------
# Render a template, substituting __TOKENS__ from the environment.
# Fails loudly if a required variable is unset -- a connection created with an
# empty password is worse than one that was never created.
# -----------------------------------------------------------------------------
render() {
  local template="$1" out="$2" conn_name="$3"; shift 3
  local content; content="$(cat "$template")"

  content="${content//__CONNECTION_NAME__/$conn_name}"
  content="${content//__TARGET__/$TARGET}"

  local missing=()
  for var in "$@"; do
    local value="${!var:-}"
    if [[ -z "$value" ]]; then missing+=("$var"); continue; fi
    content="${content//__${var}__/$value}"
  done

  if (( ${#missing[@]} )); then
    echo "  SKIP — unset environment variable(s): ${missing[*]}" >&2
    return 1
  fi

  printf '%s' "$content" > "$out"
}

# -----------------------------------------------------------------------------
# get -> update, else create. This is what makes the script idempotent.
# -----------------------------------------------------------------------------
apply() {
  local name="$1" body="$2"

  if $DRY_RUN; then
    echo "  [dry-run] would reconcile '$name' with:"
    python3 -c "
import json,sys
d=json.load(open('$body'))
d['options']={k:'***REDACTED***' for k in d.get('options',{})}
print('\n'.join('    '+l for l in json.dumps(d,indent=2).splitlines()))
"
    return 0
  fi

  if databricks connections get "$name" >/dev/null 2>&1; then
    echo "  exists — updating '$name'"
    databricks connections update "$name" --json "@$body" >/dev/null
    echo "  updated"
  else
    echo "  not found — creating '$name'"
    databricks connections create --json "@$body" >/dev/null
    echo "  created"
  fi
}

# -----------------------------------------------------------------------------
# Salesforce
# -----------------------------------------------------------------------------
echo "Salesforce ($SF_NAME)"
if render "$TEMPLATES/salesforce.json" "$WORK/sf.json" "$SF_NAME" \
      SF_HOST SF_CLIENT_ID SF_CLIENT_SECRET; then
  apply "$SF_NAME" "$WORK/sf.json"
fi
echo

# -----------------------------------------------------------------------------
# SQL Server
# -----------------------------------------------------------------------------
echo "SQL Server ($MSSQL_NAME)"
export MSSQL_PORT="${MSSQL_PORT:-1433}"
if render "$TEMPLATES/sqlserver.json" "$WORK/mssql.json" "$MSSQL_NAME" \
      MSSQL_HOST MSSQL_PORT MSSQL_USER MSSQL_PASSWORD; then
  apply "$MSSQL_NAME" "$WORK/mssql.json"
fi
echo

# -----------------------------------------------------------------------------
# Grants
#
# Grant to GROUPS, not individual users. The principal that runs prod pipelines
# should be a SERVICE PRINCIPAL, referenced by applicationId.
# -----------------------------------------------------------------------------
if ! $DRY_RUN && [[ -n "${CONNECTION_GRANT_GROUP:-}" ]]; then
  for conn in "$SF_NAME" "$MSSQL_NAME"; do
    if databricks connections get "$conn" >/dev/null 2>&1; then
      echo "granting USE CONNECTION on $conn to $CONNECTION_GRANT_GROUP"
      databricks grants update connection "$conn" \
        --json "{\"changes\":[{\"principal\":\"$CONNECTION_GRANT_GROUP\",\"add\":[\"USE_CONNECTION\"]}]}" \
        >/dev/null || echo "  (grant failed — check privileges)"
    fi
  done
fi

echo "done. Now run:  databricks bundle deploy --target $TARGET"
