# File formats checked by `check.sh`

`scripts/check.sh` reads these files with plain `grep`/`awk`. Keep the
keys and markers exactly as shown; everything else in the files is free text.
All paths are relative to `.agent/`.

## `tasks/<T-###>/contract.md`

```markdown
goal: Fix the login redirect loop for expired sessions
inputs: issue #142, src/auth/, logs/2026-11-17.log
output: PR on branch fix/login-loop
constraints: do not touch migrations/
assumptions: "expired" means the session cookie is past maxAge (D-0011)
done_when:
- [DW1] `npm test -- auth.redirect.spec.ts` exits 0
- [DW2] `npm run lint` exits 0
- [DW3] after.png shows /login, not /dashboard, for an expired cookie
undo_tier: T2
unverified:
- [R1] SSO provider redirect on the real tenant · how: log in on staging · status: open
- [R2] Safari keeps the cookie after restart · how: real device · status: accepted A-0005
```

- Each done_when item starts with `- [DW<n>]`. IDs are unique per task.
- `unverified` items start with `- [R<n>]`, then the item, `how:` the check to
  run in the real environment, and `status:` one of `open`,
  `verified (<date>)` or `accepted A-####` (an approved approval).
- An optional first line `# T-### · <title>` gives the dashboard a title;
  the checker ignores it.

## `tasks/<T-###>/graph.md`

```markdown
mode: graph            # or: single-loop

| id | job | input | output | done_when | role | tier | status |
|----|-----|-------|--------|-----------|------|------|--------|
| N1 | reproduce bug as a test | issue | failing test | red on main | implementer | T1 | frozen |
| N2 | fix redirect | N1 test | diff | DW1 | implementer | T2 | frozen |
| N3 | deploy to prod | PR | release | smoke ok | human | T3 | pending |

edges: N1→N2, N2→N3
```

- Node rows start with `| N<n> |`. The **last** column is the status.
- Status values: `pending`, `running`, `frozen` (done, read-only), `blocked`.
- `mode: single-loop` still needs one node row (`| N1 | … | T1 | running |`),
  so the node can be marked `blocked` when the loop gives up.
- The **second to last** column is the undo tier: `T1`, `T2` or `T3`.

## `tasks/<T-###>/runs.md`

```markdown
### N2 · attempt 1
changed: moved the session check before the redirect middleware
EXPECTED: 302 → /login
SAW: 302 → /dashboard
evidence: evidence/T-003/n2-a1.log
```

- One block per attempt. Header: `### N<n> · attempt <k>`.
- A review is its own block, `### N<n> · review <k>`, with `VERDICT: approve|changes`.
  The checker does not count reviews as attempts.
- `SAW:` is compared verbatim across attempts of the same node, so write it as
  one normalized line (no timestamps, PIDs or temp paths).
- Other lines (`changed:`, `tools:`, `evidence:`) are free text to the checker.

## `tasks/<T-###>/summary.md`

```markdown
## Done-when checks
- [x] DW1 — evidence: evidence/T-003/n2-a2.log
- [x] DW2 — evidence: evidence/T-003/lint.log
- [ ] DW3 — screenshot not taken (see A-0004)

## Unverified
- R1 open — log in on staging (A-0006 asks for the test tenant)
- R2 accepted A-0005

Final check: evidence/T-003/final.log
```

- One line per done_when ID. `[x]` means passed; it must name an
  `evidence:` path that exists under `.agent/`.
- Every `R<n>` id from the contract appears in summary.md with its state.

## `DECISIONS.md` (append-only, all tasks)

```markdown
## D-0012 · 2026-11-17 · T-003/N2 · T2
Decision: move refresh-token validation from middleware to service
Options: A) keep in middleware, reorder  B) move to service  C) swap library
Why: A is a dead end (runs.md a1); C is out of scope; B matches user.service
Evidence: evidence/T-003/n2-a2.log
Decided by: agent(implementer) + reviewer approve
Undo: revert commit abc123
```

- Header: `## D-<####> · <date> · <T-###>[/N<n>] · <T1|T2>`.
- A `T2` entry must have a `Decided by:` line that contains both
  `reviewer` and `approve`.

## `APPROVALS.md` (human gate queue, all tasks)

```markdown
## A-0003 · T-003 · status: pending
Request: run migration 0042 on the production DB
Recommend: approve. Adds a nullable column, no lock (dry run: evidence/T-003/migrate-dry.log)
Alternative: wait for the next deploy window
Undo: 0042_down (dry run verified)
Nodes: N5
Continuing meanwhile: N3, N4
Unverified: R1
```

- Header: `## A-<####> · <T-###> · status: <pending|approved|rejected|blocked>`.
- `Nodes:` lists the graph nodes that wait on this decision.
- `Unverified:` (optional) names the contract's `R<n>` items this decision
  depends on, so the human sees what is still unchecked.

## `SESSIONS.md` (optional, one per repo)

Used when each repo has its own long-lived worker session per feature.
Not read by `check.sh`; the dashboard reads it.

```markdown
| feature | branch | dispatch id | workspace | stage | open checks | status |
|---|---|---|---|---|---|---|
| checkout-v2 | feat/checkout-v2 | ctx_a1b2c3d4e5f6 | /abs/path | dev | 1 | 2026-12-09 16:20 dev 3c9e1a7 deployed |
```

- One row per feature. Look here before starting a new session; reuse the one listed.
- `stage`: `impl`, `review`, `dev`, `master` or `done`. After the merge, `done`.
- `open checks`: how many real-environment checks are left (a number).
- `status`: one short line that starts with `YYYY-MM-DD HH:MM`, newest state only.
  Put longer history under the table as `### <feature> history`.
- A read-only worker on another provider (review, diagnosis) gets its own row:
  put the role and provider in `feature`, e.g. `checkout-v2 · review (codex)`.

## What `check.sh` enforces

| Rule | Fails when |
|---|---|
| evidence | a done_when ID is missing from summary.md, is `[ ]`, has no `evidence:` path, or the path does not exist |
| t2-review | a `T2` decision for the task lacks `Decided by: … reviewer … approve` |
| t3-gate | a `T3` node is `frozen` without an `approved` approval listing it in `Nodes:` |
| pending-gate | a node is `frozen` while a `pending`/`blocked` approval still lists it |
| loop-budget | a node that is not `blocked` has more attempts than `HLG_MAX_ATTEMPTS` (default 3), or repeats the same `SAW:` 3+ times |
| unverified | a contract `- [R<n>]` id is missing from summary.md, or an item is `accepted` under an approval that is not `approved` |
