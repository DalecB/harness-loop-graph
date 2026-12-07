#!/usr/bin/env sh
# trace.sh — Claude Code PostToolUse hook. Appends one JSON line per tool call
# to .agent/traces/YYYY-MM-DD.jsonl. Reads the hook payload on stdin.
# Never blocks the agent: always exits 0.
# Traces can contain secrets. Keep .agent/traces/ in .gitignore.
dir="${CLAUDE_PROJECT_DIR:-.}/.agent/traces"
mkdir -p "$dir" 2>/dev/null || exit 0
f="$dir/$(date +%Y-%m-%d).jsonl"
ts="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
if command -v jq >/dev/null 2>&1; then
  jq -c --arg ts "$ts" \
    '{ts:$ts, session:.session_id, tool:.tool_name, input:(.tool_input|tostring|.[0:2000])}' \
    >> "$f" 2>/dev/null
else
  # No jq: keep the raw payload (already JSON) on one line.
  { printf '{"ts":"%s","raw":' "$ts"; tr -d '\n'; printf '}\n'; } >> "$f" 2>/dev/null
fi
exit 0
