# .agent/

The working record of every agent task in this repo. If it is only in the
chat, it does not exist. Formats: see the skill's `references/formats.md`.

## Layout
| Path | What it is | How it is written |
|---|---|---|
| BASELINE.md | test/lint/build state when the harness was installed | once, at install |
| PROGRESS.md | current state of the task in flight | overwritten, kept short |
| DECISIONS.md | decision log, all tasks | append-only |
| APPROVALS.md | human gate queue, all tasks | append; only the status changes |
| LESSONS.md | failure → lesson → layer | append-only |
| tasks/T-###/contract.md | goal, fence, done_when | before any work starts |
| tasks/T-###/graph.md | nodes, edges, tier, status | status updated as nodes move |
| tasks/T-###/runs.md | one block per attempt, EXPECTED/SAW | append-only |
| tasks/T-###/summary.md | final report with evidence per done_when item | at wrap-up |
| evidence/T-###/ | test logs, screenshots, API responses, diffs | by verifier runs |
| evidence/baseline/ | raw logs behind BASELINE.md | once, at install |
| traces/YYYY-MM-DD.jsonl | tool-call trace written by the hook | Claude Code only, git-ignored |
| bin/check.sh, bin/trace.sh | the checker and the trace hook | trace.sh only on Claude Code |

## Rules
- **Single writer.** Only the orchestrator (the main session) writes the log
  files: DECISIONS, APPROVALS, LESSONS, PROGRESS and everything under `tasks/`.
  A verifier writes only the evidence file it is given. Subagents return
  structured results; the orchestrator logs them.
- **Append-only logs.** Never rewrite a DECISIONS, LESSONS or runs entry. Add a new one that supersedes it.
- **Evidence paths are relative to `.agent/`**, e.g. `evidence/T-003/n2-a2.log`.
- **Frozen is read-only.** A frozen node's output is not touched again.
- **Commit everything except `traces/`** (may contain secrets). Large binaries
  are ignored too; record their path and hash in summary.md.

## Before calling a task done
```sh
.agent/bin/check.sh T-003 > .agent/evidence/T-003/check.log 2>&1; echo "exit=$?" >> .agent/evidence/T-003/check.log
```
Exit 0 is required. Fix the record or the work, never the checker.

### check.sh enforces
| Rule | Fails when |
|---|---|
| evidence | a done_when ID is missing from summary.md, unchecked, has no `evidence:` path, or the path does not exist |
| t2-review | a T2 decision of the task lacks `Decided by: … reviewer … approve` |
| t3-gate | a T3 node is frozen without an approved approval listing it in `Nodes:` |
| pending-gate | a node is frozen while a pending/blocked approval still lists it |
| loop-budget | a non-blocked node has more than 3 attempts, or the same `SAW:` 3+ times |

### check.sh does not enforce (judgment, on the orchestrator)
- the check was red at least once before the fix
- the evidence file actually shows what the summary claims
- the reviewer ran in a separate context and never saw the implementer's reasoning
- a decision was tiered honestly (a T2 logged as T1 passes the script)
- no T3 action was run outside the graph
- only the orchestrator wrote these files
- a failure produced a LESSONS entry
