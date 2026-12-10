#!/usr/bin/env bash
# check.sh — refuse to call a task done when the record says otherwise.
#
#   usage: check.sh [-d AGENT_DIR] [T-### ...]
#   exit:  0 all rules pass · 1 violations found · 2 usage / missing files
#
# Rules (formats in references/formats.md):
#   evidence      every done_when ID is [x] in summary.md with an existing evidence: path
#   t2-review     every T2 decision of the task records "reviewer ... approve"
#   t3-gate       a frozen T3 node has an approved approval listing it
#   pending-gate  no frozen node is still listed by a pending/blocked approval
#   loop-budget   a non-blocked node has <= HLG_MAX_ATTEMPTS attempts and no SAW repeated 3+ times
#   unverified    every contract '- [R<n>]' item is named in summary.md; 'accepted A-####' cites an approved approval
#
# Portable: bash 3.2+, POSIX awk/grep/sed. No dependencies.
set -u

AGENT=".agent"
MAX="${HLG_MAX_ATTEMPTS:-3}"

usage() { echo "usage: check.sh [-d AGENT_DIR] [T-### ...]" >&2; exit 2; }

while getopts "d:h" opt; do
  case "$opt" in
    d) AGENT="$OPTARG" ;;
    *) usage ;;
  esac
done
shift $((OPTIND - 1))

[ -d "$AGENT/tasks" ] || { echo "check.sh: no $AGENT/tasks directory (run from the project root or pass -d)" >&2; exit 2; }

if [ "$#" -gt 0 ]; then
  TASKS="$*"
else
  TASKS=""
  for d in "$AGENT"/tasks/T-*; do
    [ -d "$d" ] && TASKS="$TASKS ${d##*/}"
  done
fi
for t in $TASKS; do
  [ -d "$AGENT/tasks/$t" ] || { echo "check.sh: unknown task $t" >&2; exit 2; }
done

violations=0
fail() { echo "FAIL [$1] $2: $3"; violations=$((violations + 1)); }

# --- parsers (print one record per line) --------------------------------

# graph.md -> "N2 T2 frozen"
graph_nodes() {
  [ -f "$1" ] || return 0
  awk -F'|' '
    function trim(s) { gsub(/^[ \t]+|[ \t]+$/, "", s); return s }
    /^\|[ \t]*N[0-9]+[ \t]*\|/ { print trim($2), trim($(NF-2)), trim($(NF-1)) }
  ' "$1"
}

# APPROVALS.md -> "approved N3" for the given task
approval_nodes() {
  [ -f "$AGENT/APPROVALS.md" ] || return 0
  awk -v task="$1" '
    function trim(s) { gsub(/^[ \t]+|[ \t]+$/, "", s); return s }
    /^## A-/ {
      n = split($0, f, " · "); cur = (n >= 3) ? trim(f[2]) : ""
      st = ""; if (n >= 3) { st = f[3]; sub(/.*status:[ \t]*/, "", st); st = trim(st) }
      next
    }
    /^Nodes:/ && cur == task {
      s = $0; sub(/^Nodes:/, "", s); gsub(/,/, " ", s)
      k = split(s, ids, /[ \t]+/)
      for (i = 1; i <= k; i++) if (ids[i] != "") print st, ids[i]
    }
  ' "$AGENT/APPROVALS.md"
}

# APPROVALS.md -> status of one approval id ("approved", "pending", ...; empty if absent)
approval_status() {
  [ -f "$AGENT/APPROVALS.md" ] || return 0
  awk -v id="$1" '
    /^## A-/ {
      n = split($0, f, " · "); a = f[1]; sub(/^## /, "", a); gsub(/[ \t]/, "", a)
      if (a == id && n >= 3) { st = f[3]; sub(/.*status:[ \t]*/, "", st); sub(/[ \t].*/, "", st); print st; exit }
    }
  ' "$AGENT/APPROVALS.md"
}

# DECISIONS.md -> IDs of T2 decisions for the task that lack reviewer approval
t2_without_review() {
  [ -f "$AGENT/DECISIONS.md" ] || return 0
  awk -v task="$1" '
    function trim(s) { gsub(/^[ \t]+|[ \t]+$/, "", s); return s }
    function flush() { if (open && !ok) print id; open = 0 }
    /^## D-/ {
      flush()
      n = split($0, f, " · ")
      if (n >= 4) {
        id = trim(f[1]); sub(/^## /, "", id)
        tk = trim(f[3]); sub(/\/.*/, "", tk)
        if (tk == task && trim(f[4]) == "T2") { open = 1; ok = 0 }
      }
      next
    }
    open && /^Decided by:/ { l = tolower($0); if (l ~ /reviewer/ && l ~ /approve/) ok = 1 }
    END { flush() }
  ' "$AGENT/DECISIONS.md"
}

# runs.md -> "N2 <attempts> <max identical SAW count>"
run_stats() {
  [ -f "$1" ] || return 0
  awk '
    /^### N[0-9]+ · attempt/ { node = $2; att[node]++; next }
    /^SAW:/ && node != "" {
      key = node SUBSEP $0; c[key]++
      if (c[key] > mx[node]) mx[node] = c[key]
    }
    END { for (n in att) print n, att[n], (mx[n] ? mx[n] : 0) }
  ' "$1"
}

# --- rules ----------------------------------------------------------------

for t in $TASKS; do
  dir="$AGENT/tasks/$t"

  # evidence: only once the task claims to be finished (summary.md exists)
  if [ -f "$dir/summary.md" ]; then
    ids="$( [ -f "$dir/contract.md" ] && sed -n 's/^- \[\(DW[0-9][0-9]*\)\].*/\1/p' "$dir/contract.md" )"
    [ -n "$ids" ] || fail evidence "$t" "contract.md has no '- [DW<n>]' done_when items"
    for id in $ids; do
      line="$(grep -E "^- \[[xX ]\] $id([^0-9]|$)" "$dir/summary.md" | head -n 1)"
      if [ -z "$line" ]; then fail evidence "$t" "$id is missing from summary.md"; continue; fi
      case "$line" in
        "- [ ]"*) fail evidence "$t" "$id is not checked"; continue ;;
      esac
      path="$(printf '%s\n' "$line" | sed -n 's/.*evidence:[[:space:]]*\([^[:space:]]*\).*/\1/p')"
      if [ -z "$path" ]; then fail evidence "$t" "$id is checked but names no evidence: path"
      elif [ ! -e "$AGENT/$path" ]; then fail evidence "$t" "$id evidence $path does not exist"
      fi
    done
  fi

  # unverified: real-environment checks the contract could not run here
  if [ -f "$dir/contract.md" ]; then
    if [ -f "$dir/summary.md" ]; then
      rids="$(sed -n 's/^- \[\(R[0-9][0-9]*\)\].*/\1/p' "$dir/contract.md")"
      for id in $rids; do
        grep -Eq "(^|[^A-Za-z0-9])$id([^0-9]|$)" "$dir/summary.md" ||
          fail unverified "$t" "$id is missing from summary.md (report it as verified, accepted or still open)"
      done
    fi
    while read -r id ap; do
      [ -n "$id" ] || continue
      st="$(approval_status "$ap")"
      [ "$st" = "approved" ] || fail unverified "$t" "$id is accepted under $ap, which is '${st:-missing}', not approved"
    done <<EOF
$(sed -n 's/^- \[\(R[0-9][0-9]*\)\].*status:[[:space:]]*accepted[[:space:]]*\(A-[0-9][0-9]*\).*/\1 \2/p' "$dir/contract.md")
EOF
  fi

  for d in $(t2_without_review "$t"); do
    fail t2-review "$t" "$d is T2 but has no 'Decided by: ... reviewer approve'"
  done

  approvals="$(approval_nodes "$t")"
  stats="$(run_stats "$dir/runs.md")"

  while read -r node tier status; do
    [ -n "$node" ] || continue
    if [ "$status" = "frozen" ]; then
      if [ "$tier" = "T3" ] && ! printf '%s\n' "$approvals" | grep -qx "approved $node"; then
        fail t3-gate "$t" "$node is a frozen T3 node with no approved approval listing it"
      fi
      if printf '%s\n' "$approvals" | grep -Eqx "(pending|blocked) $node"; then
        fail pending-gate "$t" "$node is frozen but an approval for it is still pending/blocked"
      fi
    fi
  done <<EOF
$(graph_nodes "$dir/graph.md")
EOF

  while read -r node attempts same; do
    [ -n "$node" ] || continue
    status="$(graph_nodes "$dir/graph.md" | awk -v n="$node" '$1 == n { print $3 }')"
    [ "$status" = "blocked" ] && continue
    if [ "$attempts" -gt "$MAX" ]; then
      fail loop-budget "$t" "$node has $attempts attempts (max $MAX) and is not blocked"
    fi
    if [ "$same" -ge 3 ]; then
      fail loop-budget "$t" "$node saw the same SAW $same times and is not blocked"
    fi
  done <<EOF
$stats
EOF
done

if [ "$violations" -eq 0 ]; then
  echo "check.sh: ok ($(echo "$TASKS" | wc -w | tr -d ' ') task(s))"
  exit 0
fi
echo "check.sh: $violations violation(s)"
exit 1
