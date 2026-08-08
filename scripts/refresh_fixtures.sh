#!/usr/bin/env bash
# Re-download job traces from GitLab into evals/fixtures/.
# Fixture filename is derived from the branch name, which is the label.
set -euo pipefail

PROJECT_ID="84864805"
API="https://gitlab.com/api/v4"
OUT="evals/fixtures"

: "${GITLAB_TOKEN:?set GITLAB_TOKEN first}"
mkdir -p "$OUT"

api() { curl -sf --header "PRIVATE-TOKEN: $GITLAB_TOKEN" "$@"; }

# newest failed pipeline per fail/* branch
api "$API/projects/$PROJECT_ID/pipelines?status=failed&per_page=100" \
| python3 -c "
import json,sys
seen={}
for p in json.load(sys.stdin):
    r=p['ref']
    if r.startswith('fail/') and r not in seen:
        seen[r]=p['id']
for r,i in seen.items(): print(r,i)
" | while read -r ref pipeline_id; do

    fixture=$(echo "${ref#fail/}" | tr '-' '_').log

    job_id=$(api "$API/projects/$PROJECT_ID/pipelines/$pipeline_id/jobs" \
      | python3 -c "
import json,sys
jobs=[j for j in json.load(sys.stdin) if j['status']=='failed']
print(jobs[0]['id'] if jobs else '')
")

    if [ -z "$job_id" ]; then
        echo "  SKIP $ref (no failed job)" >&2
        continue
    fi

    api "$API/projects/$PROJECT_ID/jobs/$job_id/trace" > "$OUT/$fixture"
    printf "  %-28s pipeline=%s job=%s  %s lines\n" \
        "$ref" "$pipeline_id" "$job_id" "$(wc -l < "$OUT/$fixture")"
done