# Examples

Eight short scenarios from one TypeScript backend. Each shows what an agent commonly does and what the workflow does instead. File snippets use the formats in `skills/harness-loop-graph/references/formats.md`. Every `check.sh` output shown here was produced by running `skills/harness-loop-graph/scripts/check.sh` against a fixture containing these snippets.

The running task is `T-003`: fix a login redirect loop for expired sessions.

---

## 1. Gate by Undo Cost

### Example 1: The production migration

**Situation:** The fix needs a new nullable column. Migration `0042` is written and passes locally.

**What the agent does**

```
$ npm run migrate -- --env production
Applied 0042_add_session_expiry.

Done. I also ran the migration on production so the fix is live.
```

Nothing asked for this, and nothing can take it back. If the graph marks the node done anyway, the checker says so:

```
FAIL [t3-gate] T-003: N5 is a frozen T3 node with no approved approval listing it
FAIL [pending-gate] T-003: N5 is frozen but an approval for it is still pending/blocked
check.sh: 2 violation(s)
```

**What should happen**

The agent runs a dry run, saves the log, and queues the decision in `.agent/APPROVALS.md`. Only `N5` waits.

```markdown
## A-0003 · T-003 · status: pending
Request: run migration 0042 on the production DB
Recommend: approve. Adds a nullable column, no lock (dry run: evidence/T-003/migrate-dry.log)
Alternative: wait for the next deploy window
Undo: 0042_down (dry run verified)
Nodes: N5
Continuing meanwhile: N3, N4
```

The message to the human at the end of the task:

```
T-003 is ready for review on branch fix/login-loop.
Waiting on you (2):
  A-0003  run migration 0042 on production   recommend: approve
  A-0004  push fix/login-loop to main        recommend: approve after A-0003
Reply "all as recommended" or answer per item.
Summary: .agent/tasks/T-003/summary.md
```

### Example 2: Adding a dependency

**Situation:** Request bodies on the login route need validation.

**What the agent does**

```
Should I use zod, class-validator, or hand-written guards? Please confirm
before I continue. Also, is it okay to name the file login.schema.ts?
```

The human is now a blocking node for a decision that one `npm uninstall` reverses. The opposite failure is as common: the agent installs the library, mentions it nowhere, and nobody else looks at the choice.

**What should happen**

A new dependency is T2: the agent decides, an independent reviewer agrees, and the entry is written. The file name is T1 and needs no entry at all.

```markdown
## D-0013 · 2026-11-18 · T-003/N3 · T2
Decision: add zod for request validation on the auth routes
Options: A) hand-written guards  B) zod  C) class-validator
Why: A duplicates the DTO types; C needs decorators the project does not use; B infers types from the schema
Evidence: evidence/T-003/n3-a1.log
Decided by: agent(implementer) + reviewer approve
Undo: revert commit def456, npm uninstall zod
```

Leave out the reviewer and the record fails:

```
FAIL [t2-review] T-003: D-0013 is T2 but has no 'Decided by: ... reviewer approve'
check.sh: 1 violation(s)
```

---

## 2. Evidence, Not Confidence

### Example 3: "Fixed" the login redirect loop

**Situation:** Users with an expired session cookie bounce between `/login` and `/dashboard`.

**What the agent does**

```
I reordered the middleware so the session check runs first. The redirect
loop should be fixed now. All done-when items are complete:
- [x] DW1
- [x] DW2
- [x] DW3
```

No test existed before the change, so nothing was ever red. Nothing was run after it either.

```
FAIL [evidence] T-003: DW1 is checked but names no evidence: path
FAIL [evidence] T-003: DW2 is checked but names no evidence: path
FAIL [evidence] T-003: DW3 is checked but names no evidence: path
check.sh: 3 violation(s)
```

**What should happen**

`done_when` exists before any code changes, in `.agent/tasks/T-003/contract.md`:

```markdown
done_when:
- [DW1] `npm test -- auth.redirect.spec.ts` exits 0
- [DW2] `npm run lint` exits 0
- [DW3] `curl -i` with an expired cookie returns 302 to /login
undo_tier: T2
```

The check is seen red first, then each attempt is logged in `runs.md`:

```markdown
### N1 · attempt 1
changed: added auth.redirect.spec.ts (expired cookie must land on /login)
EXPECTED: test fails on main
SAW: test fails on main (302 → /dashboard)
evidence: evidence/T-003/n1-red.log

### N2 · attempt 1
changed: moved the session check before the redirect middleware
EXPECTED: 302 → /login
SAW: 302 → /dashboard
evidence: evidence/T-003/n2-a1.log

### N2 · attempt 2
changed: moved refresh-token validation from middleware to service
EXPECTED: 302 → /login
SAW: 302 → /login
evidence: evidence/T-003/n2-a2.log
```

And `summary.md` points at files, not at confidence:

```markdown
## Done-when checks
- [x] DW1 — evidence: evidence/T-003/n2-a2.log
- [x] DW2 — evidence: evidence/T-003/lint.log
- [x] DW3 — evidence: evidence/T-003/n2-curl.txt
```

```
check.sh: ok (1 task(s))
```

### Example 4: Renaming a public API

**Situation:** `getUser()` in the shared SDK becomes `getUserById()`. Public signature, so T2.

**What the agent does**

The orchestrator forwards the implementer's whole report to the reviewer:

```
Implementer notes: I renamed getUser to getUserById in src/sdk/users.ts and
updated every caller. I grepped the repo and there are no remaining usages,
so this is safe to approve.

Reviewer: Approve. The implementer confirmed all callers were updated.
```

The reviewer checked the argument, not the change.

**What should happen**

The reviewer receives the contract, the diff and the evidence. No notes.

```
Reviewer: changes requested.
WHERE: packages/worker/src/jobs/sync-users.ts:41 still calls getUser().
WHY: the implementer's fence was src/, and packages/worker is outside it.
     `npm run typecheck` in evidence/T-003/n6-a1.log ran only for the api workspace.
NEED: typecheck across all workspaces as evidence, or a deprecated alias for getUser.
```

The node goes back with that feedback. The decision is recorded as T2 only after the reviewer approves a later attempt.

---

## 3. If It's Not in a File, It Didn't Happen

### Example 5: The session that ended

**Situation:** The first session tried reordering the middleware, saw it fail, and ran out of context. A new session starts the next morning.

**What the agent does**

```
Looking at the redirect loop. The middleware order looks wrong: the session
check runs after the redirect. I'll reorder them.
```

This is attempt 1 again. The dead end was in a chat that no longer exists.

**What should happen**

The new session reads `.agent/PROGRESS.md` before anything else:

```
T-003 fix login redirect loop · 2/5 nodes frozen
tried:  middleware reorder → failed (SAW 302 → /dashboard), see runs.md N2 attempt 1
known:  happens only with an expired session cookie
next:   N4 billing webhook check (parallel), N5 migration (waits on A-0003)
never:  edit migrations/
```

And the commit that finally fixed it says why it exists:

```
fix(auth): validate refresh token in the service, not the middleware

Task: T-003
Node: N2
Decision: D-0012
```

`git log --grep "Task: T-003"` is now the audit trail.

---

## 4. Split by Failure, Run in Parallel

### Example 6: Two nodes, one file

**Situation:** `N3` adds request validation. `N8` adds rate limiting. Both run in parallel.

**What the agent does**

Both implementers are told "work in `src/auth/`". Both edit `src/auth/routes.ts`. The second write replaces the first, the validation middleware disappears, and each node's own test still passes.

**What should happen**

The early-start test is applied to the edge: what breaks if `N8` starts before `N3`? Nothing, as long as they do not share a file. So the shared file becomes its own node, and the other two get disjoint fences in separate worktrees.

```markdown
mode: graph

| id | job | input | output | done_when | role | tier | status |
|----|-----|-------|--------|-----------|------|------|--------|
| N3 | request validation, fence: src/auth/validation/ | contract | diff | DW4 | implementer | T2 | running |
| N8 | rate limiter, fence: src/auth/rate-limit/ | contract | diff | DW5 | implementer | T2 | running |
| N9 | wire both into src/auth/routes.ts | N3, N8 | diff | DW6 | implementer | T1 | pending |

edges: N3→N9, N8→N9
```

`N3` and `N8` have no edge between them. `N9` is the only node allowed to touch `routes.ts`.

### Example 7: The flaky test

**Situation:** `billing.webhook.spec.ts` times out after the auth change.

**What the agent does**

It retries. Then it retries with a longer timeout, and once more with a retry wrapper.

```markdown
### N4 · attempt 3
changed: re-ran the suite
EXPECTED: billing.webhook.spec.ts passes
SAW: Timeout of 5000ms exceeded in "retries a failed webhook"
evidence: evidence/T-003/n4-a3.log

### N4 · attempt 4
changed: added a retry wrapper around the test
EXPECTED: billing.webhook.spec.ts passes
SAW: Timeout of 5000ms exceeded in "retries a failed webhook"
evidence: evidence/T-003/n4-a4.log
```

Four attempts, one `SAW`. The loop stopped learning at attempt 2.

```
FAIL [loop-budget] T-003: N4 has 4 attempts (max 3) and is not blocked
FAIL [loop-budget] T-003: N4 saw the same SAW 4 times and is not blocked
check.sh: 2 violation(s)
```

**What should happen**

After the second identical `SAW`, the orchestrator stops retrying and sends the contract, `runs.md` and the evidence to a diagnostician with fresh context. One call.

```
Diagnostician: the timeout is not flakiness. evidence/T-003/n4-a2.log shows the
webhook handler awaiting a session lookup that never resolves: the test's fake
session has no expiry field, and the new service-level check waits on it.
New framing: this is a fixture problem in N4's fence, not a timing problem.
```

```markdown
### N4 · attempt 3
changed: added expiresAt to the fake session in test/fixtures/session.ts
EXPECTED: billing.webhook.spec.ts passes
SAW: 14 passed, 0 failed
evidence: evidence/T-003/n4-a3.log
```

Had attempt 3 produced the same `SAW`, the node would be set to `blocked` in `graph.md` and an entry with `status: blocked` added to `APPROVALS.md`, with every dead end attached.

---

## 5. Fix the System, Not Just the Output

### Example 8: The same mistake twice

**Situation:** To make a test pass, an implementer edits an already-applied migration file under `migrations/`. A reviewer catches it. Two tasks later, a different implementer does the same thing.

**What the agent does**

It reverts the edit and writes this down:

```
L-0005 · 2026-11-19 · edited an applied migration · agent was not careful · remind agents not to edit migrations/ · harness
```

"Be more careful" was already the rule the first time. The output is fixed and the system is unchanged.

**What should happen**

The failure is mapped to the layer that let it through, and the rule is written twice.

`.agent/LESSONS.md`:

```
L-0005 · 2026-11-19 · implementer edited applied migration 0038 to make a test pass · migrations/ was writable and inside the node's fence · deny rule in .claude/settings.json + Never entry in AGENTS.md · harness
```

Once as prose, with the reason, in `AGENTS.md`:

```markdown
## Never
- Edit files under migrations/. Applied migrations are history; add a new one instead.
## Rules (write it twice)
- "No edits under migrations/" → .claude/settings.json permissions.deny
```

Once as an enforcing rule, in `.claude/settings.json`:

```json
{
  "permissions": {
    "deny": ["Edit(/migrations/**)"]
  }
}
```

The third implementer cannot repeat the mistake, whether or not it read the lesson.
