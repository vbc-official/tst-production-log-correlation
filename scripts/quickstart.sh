#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="123"
SKILL_SLUG="tst-production-log-correlation"
REPO_URL="https://github.com/vbc-official/tst-production-log-correlation.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Anchor Identifier" "`trace_id`, `request_id`, `order_id`, `job_id`, or exact UTC timestamp window."
  printf '  - %s: %s\n' "Service Topology" "Ingress gateway, downstream services, queues, and DB involved in the flow."
  printf '  - %s: %s\n' "Log/Trace Store" "Query interface (Grafana Loki, Datadog, CloudWatch, OpenTelemetry/Jaeger, or log files)."
  printf '  - %s: %s\n' "Symptom" "HTTP status, timeout, or data mismatch reported."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Correlated chronological hop-by-hop timeline for the failing request."
  printf '%s\n' "2. [ ] Identified failing service/query and comparison with a healthy trace."
  printf '%s\n' "3. [ ] List of any correlation-ID propagation or structured-logging gaps."
  printf '%s\n' "4. [ ] Verified zero PII/secret exposure in newly added log fields."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
