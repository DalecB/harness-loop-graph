# AGENTS.md

A map, not a manual. Keep it under 80 lines; link out for detail.

## Map
- Architecture: <docs/architecture.md>
- Testing rules: <docs/testing.md>
- Commands: see Commands below
- Agent work records: .agent/README.md

## Commands
- test: `<command>`
- lint: `<command>`
- typecheck: `<command>`
- build: `<command>`
- dev: `<command>`
- task check: `.agent/bin/check.sh T-###` (must exit 0 before a task is reported done)

## Never
- <path or action, e.g. edit migrations/ directly>
- <path or action, e.g. read .env*>

## Gate policy
The gate is the cost of undoing, not the agent's confidence. Edit this table
to fit the project; what is written here wins over the skill's defaults.

| Tier | Examples | Who decides |
|---|---|---|
| T1 one-click undo | docs, tests, functions inside one module, new files, commits on a local branch | agent; apply when checks are green |
| T2 needs cleanup | shared helpers, auth logic, schema code, public API signatures, new or major-upgraded dependencies, config and CI, architecture patterns | agents; green + trace + independent reviewer approve |
| T3 cannot undo | running migrations on a shared or production DB, deleting data, production deploys, merge or push to main, outbound messages, spending money, secrets and permissions, force push, license and legal calls | a human only, through .agent/APPROVALS.md |

## Rules (write it twice)
Every rule is written here with its reason and enforced by a check. A rule
with only one of the two is not finished.

| Rule | Why | Enforced by |
|---|---|---|
| A task is done only when every done_when item has evidence | "should pass" is not evidence | `.agent/bin/check.sh` (evidence) |
| T2 decisions need an independent reviewer | the author cannot review their own reasoning | `.agent/bin/check.sh` (t2-review) |
| T3 actions wait for a human | they cannot be undone | `.agent/bin/check.sh` (t3-gate, pending-gate) + permission rules where configured |
| Stop a loop that has stopped learning | the same result twice teaches nothing | `.agent/bin/check.sh` (loop-budget) |
| <project rule, e.g. UI must not import the DB layer> | <reason> | <e.g. eslint no-restricted-imports> |
