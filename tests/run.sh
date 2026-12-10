#!/usr/bin/env bash
# Tests for skills/harness-loop-graph/scripts/check.sh
# Each case builds a passing .agent/ fixture, breaks exactly one rule,
# and asserts the exit code and the rule tag in the output.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
CHECK="$ROOT/skills/harness-loop-graph/scripts/check.sh"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT
pass=0; fail=0
indent() { while IFS= read -r l; do printf '     %s\n' "$l"; done <<<"$1"; }

# --- a fixture that satisfies every rule --------------------------------
make_good() {
  local a="$1/.agent"
  mkdir -p "$a/tasks/T-001" "$a/evidence/T-001"
  echo "ok" > "$a/evidence/T-001/n1-a1.log"
  echo "ok" > "$a/evidence/T-001/n2-a2.log"
  cat > "$a/tasks/T-001/contract.md" <<'EOF'
goal: fix redirect loop
done_when:
- [DW1] `npm test -- redirect.spec.ts` exits 0
- [DW2] `npm run lint` exits 0
undo_tier: T3
unverified:
- [R1] redirect on production-size sessions · how: staging restore · status: verified (2026-12-02)
- [R2] SSO provider accepts the new redirect · how: real login · status: accepted A-0005
EOF
  cat > "$a/tasks/T-001/graph.md" <<'EOF'
mode: graph

| id | job | input | output | done_when | role | tier | status |
|----|-----|-------|--------|-----------|------|------|--------|
| N1 | repro test | issue | failing test | red | implementer | T1 | frozen |
| N2 | fix | N1 | diff | DW1 | implementer | T2 | frozen |
| N3 | deploy | PR | release | smoke | human | T3 | frozen |

edges: N1→N2, N2→N3
EOF
  cat > "$a/tasks/T-001/runs.md" <<'EOF'
### N2 · attempt 1
changed: reorder middleware
EXPECTED: 302 → /login
SAW: 302 → /dashboard
evidence: evidence/T-001/n1-a1.log

### N2 · attempt 2
changed: move check to service
EXPECTED: 302 → /login
SAW: 302 → /login
evidence: evidence/T-001/n2-a2.log
EOF
  cat > "$a/tasks/T-001/summary.md" <<'EOF'
## Done-when checks
- [x] DW1 — evidence: evidence/T-001/n2-a2.log
- [x] DW2 — evidence: evidence/T-001/n1-a1.log

## Unverified
- R1 verified on a staging restore (evidence/T-001/n2-a2.log)
- R2 accepted A-0005
EOF
  cat > "$a/DECISIONS.md" <<'EOF'
## D-0001 · 2026-12-01 · T-000 · T2
Decision: install harness
Decided by: agent + reviewer approve

## D-0002 · 2026-12-02 · T-001/N2 · T2
Decision: move check to service
Decided by: agent(implementer) + reviewer approve

## D-0003 · 2026-12-02 · T-001/N2 · T1
Decision: rename helper
Decided by: agent(implementer)
EOF
  cat > "$a/APPROVALS.md" <<'EOF'
## A-0001 · T-001 · status: approved
Request: deploy to production
Nodes: N3

## A-0005 · T-001 · status: approved
Request: close T-001 with R2 (SSO redirect) unverified
EOF
}

# run_case NAME EXPECTED_EXIT EXPECTED_TAG MUTATION...
run_case() {
  local name="$1" want="$2" tag="$3"; shift 3
  local d="$TMP/$name"; mkdir -p "$d"; make_good "$d"
  ( cd "$d" && eval "$*" )
  local out; out="$(cd "$d" && "$CHECK" 2>&1)"; local got=$?
  if [ "$got" -eq "$want" ] && { [ -z "$tag" ] || grep -q "\[$tag\]" <<<"$out"; }; then
    pass=$((pass+1)); echo "ok   $name"
    [ -n "${VERBOSE:-}" ] && indent "$out"
  else
    fail=$((fail+1)); echo "FAIL $name (exit $got, want $want, tag '$tag')"; indent "$out"
  fi
}

run_case good 0 "" ":"
run_case evidence-missing-id 1 evidence \
  "sed -i.bak '/DW2/d' .agent/tasks/T-001/summary.md"
run_case evidence-unchecked 1 evidence \
  "sed -i.bak 's/- \[x\] DW2/- [ ] DW2/' .agent/tasks/T-001/summary.md"
run_case evidence-file-absent 1 evidence \
  "rm .agent/evidence/T-001/n1-a1.log"
run_case evidence-no-path 1 evidence \
  "sed -i.bak 's/DW2 — evidence: .*/DW2 — looked fine/' .agent/tasks/T-001/summary.md"
run_case t2-no-reviewer 1 t2-review \
  "sed -i.bak 's/agent(implementer) + reviewer approve/agent(implementer)/' .agent/DECISIONS.md"
run_case t2-other-task-ignored 0 "" \
  "sed -i.bak 's/agent + reviewer approve/agent/' .agent/DECISIONS.md"
run_case t3-frozen-unapproved 1 t3-gate \
  "sed -i.bak '/A-0001/s/status: approved/status: pending/' .agent/APPROVALS.md"
run_case t3-approved-other-node 1 t3-gate \
  "sed -i.bak 's/^Nodes: N3/Nodes: N9/' .agent/APPROVALS.md"
run_case t3-pending-ok 0 "" \
  "sed -i.bak 's/| T3 | frozen |/| T3 | pending |/; /A-0001/s/status: approved/status: pending/' .agent/tasks/T-001/graph.md .agent/APPROVALS.md"
run_case pending-gate 1 pending-gate \
  "printf '\n## A-0002 · T-001 · status: pending\nRequest: x\nNodes: N2, N4\n' >> .agent/APPROVALS.md"
run_case loop-too-many-attempts 1 loop-budget \
  "for k in 3 4; do printf '\n### N2 · attempt %s\nSAW: err %s\n' \$k \$k >> .agent/tasks/T-001/runs.md; done"
run_case loop-same-saw 1 loop-budget \
  "sed -i.bak 's/SAW: 302 → \/login/SAW: 302 → \/dashboard/' .agent/tasks/T-001/runs.md; printf '\n### N2 · attempt 3\nSAW: 302 → /dashboard\n' >> .agent/tasks/T-001/runs.md"
run_case loop-blocked-ok 0 "" \
  "for k in 3 4; do printf '\n### N2 · attempt %s\nSAW: same\n' \$k >> .agent/tasks/T-001/runs.md; done; sed -i.bak 's/| T2 | frozen |/| T2 | blocked |/' .agent/tasks/T-001/graph.md"
run_case unverified-missing 1 unverified \
  "sed -i.bak '/^- R2/d' .agent/tasks/T-001/summary.md"
run_case unverified-accepted-unapproved 1 unverified \
  "sed -i.bak 's/accepted A-0005/accepted A-0009/' .agent/tasks/T-001/contract.md"
run_case unverified-none-ok 0 "" \
  "sed -i.bak '/^unverified:/,\$d' .agent/tasks/T-001/contract.md; sed -i.bak '/^## Unverified/,\$d' .agent/tasks/T-001/summary.md"
run_case no-summary-skipped 0 "" \
  "rm .agent/tasks/T-001/summary.md"

# usage errors
d="$TMP/usage"; mkdir -p "$d"
(cd "$d" && "$CHECK" >/dev/null 2>&1); rc=$?; if [ "$rc" -eq 2 ]; then pass=$((pass+1)); echo "ok   no-agent-dir"; else fail=$((fail+1)); echo "FAIL no-agent-dir"; fi
make_good "$d"
(cd "$d" && "$CHECK" T-999 >/dev/null 2>&1); rc=$?; if [ "$rc" -eq 2 ]; then pass=$((pass+1)); echo "ok   unknown-task"; else fail=$((fail+1)); echo "FAIL unknown-task"; fi
(cd "$d" && "$CHECK" T-001 >/dev/null 2>&1); rc=$?; if [ "$rc" -eq 0 ]; then pass=$((pass+1)); echo "ok   explicit-task"; else fail=$((fail+1)); echo "FAIL explicit-task"; fi
(cd "$TMP" && "$CHECK" -d "$d/.agent" T-001 >/dev/null 2>&1); rc=$?; if [ "$rc" -eq 0 ]; then pass=$((pass+1)); echo "ok   dir-flag"; else fail=$((fail+1)); echo "FAIL dir-flag"; fi

echo "---"; echo "$pass passed, $fail failed"
[ "$fail" -eq 0 ]
