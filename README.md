# Harness · Loop · Graph

A Claude Code skill for multi-step agent work: subagents decide and verify on their own, only what cannot be undone reaches a human, and every decision leaves a file behind.

English | [한국어](./README.ko.md)

![Overview: a request becomes a contract, then a graph of nodes, each running a verify loop; check.sh gates completion; irreversible T3 steps go to a batched approval queue; everything is recorded in .agent/](./assets/overview.svg)

## The Problems

Give an agent a task with more than one step and the same failures show up:

- **It declares done without proof.** "This should pass now" arrives instead of a test log.
- **It asks about everything, or about nothing.** Either you approve a variable rename, or you find out about the production migration afterwards.
- **State lives only in chat.** The session ends and the decisions, attempts and dead ends go with it.
- **It repeats dead ends.** The third attempt is the first attempt again, with more confidence.
- **Parallel agents collide.** Two workers edit the same file and one silently overwrites the other.
- **The same mistake happens twice.** The output got fixed. Whatever let the mistake through did not.
- **It grades its own work.** The agent that wrote the change is the one that says the change is fine.

## The Solution

Three parts, five principles. The **harness** sets what the agent can touch. The **loop** closes on evidence. The **graph** splits the work across agents with separate context.

| Principle | Addresses |
|-----------|-----------|
| **Gate by Undo Cost** | Asking about everything or nothing |
| **Evidence, Not Confidence** | Done without proof, self-grading |
| **If It's Not in a File, It Didn't Happen** | State lost with the chat, repeated dead ends |
| **Split by Failure, Run in Parallel** | Colliding agents, loops that stopped learning |
| **Fix the System, Not Just the Output** | The same mistake twice |

## The Five Principles in Detail

### 1. Gate by Undo Cost

**Who decides depends on what it costs to take the decision back, not on how sure the model feels.**

| Tier | Examples | Who decides |
|------|----------|-------------|
| **T1** one-click undo | docs, tests, module-internal refactors, local commits | The agent, once checks are green |
| **T2** needs cleanup | shared helpers, auth logic, public API signatures, new dependencies, CI config | Agents: green checks plus an independent reviewer's approval |
| **T3** cannot be undone | production migrations, data deletion, deploys, pushes to main, outbound messages, spend, secrets | A human, only |

- T3 requests go to `.agent/APPROVALS.md` with options, a recommendation, the impact and the undo path.
- Requests are batched. Each carries a recommendation, so "all as recommended" is a complete reply.
- Only the nodes that depend on the pending decision pause. Independent nodes keep running.
- With nobody at the keyboard, the agent prepares everything up to the T3 step and stops there.

**The test:** Did a human get asked something that `git revert` could have answered?

### 2. Evidence, Not Confidence

**A claim without an evidence file is not a claim.**

- `done_when` is written before the work starts, as deterministic checks: a test name, a command that exits 0, a screenshot condition.
- Every check is seen red first. A check that was already green proves nothing.
- Each attempt records EXPECTED and SAW, with a path to the raw log.
- The reviewer gets the contract, the diff and the evidence. It never gets the implementer's reasoning.

**The test:** Could someone who never saw the chat confirm the task is done, from files alone?

### 3. If It's Not in a File, It Didn't Happen

**Chat is not storage.**

- `.agent/DECISIONS.md` holds what was chosen, the options, why, and how to undo it.
- `.agent/APPROVALS.md` is the human gate queue.
- `.agent/tasks/<T-###>/runs.md` logs every attempt, including the failed ones.
- `.agent/LESSONS.md` records each failure and the fix it led to.
- One writer: only the orchestrator writes these files. Subagents return structured results.
- Commits are per node and carry `Task:`, `Node:` and `Decision:` trailers, so git history doubles as the audit log.

**The test:** Start a fresh session. Can it continue the task without asking what happened?

### 4. Split by Failure, Run in Parallel

**Start with one loop. Add a node only where the failure cause is different.**

- If folding the work into a single loop loses nothing, there is no graph. That choice is recorded too.
- Work with one right answer (merge, sort, dedupe, aggregate) is a code node, not a model node.
- The early-start test, applied to every edge: "what breaks if B starts before A?" If nothing breaks, delete the edge and run both.
- Parallel implementers get disjoint fences, in separate git worktrees where possible.
- The same SAW twice means the loop has stopped learning. A diagnostician with fresh context reframes the problem once. If the result is still the same, the node is marked `blocked` and goes to a human with every dead end attached.

**The test:** Can you name, for each node, the one way it fails that no other node shares?

### 5. Fix the System, Not Just the Output

**Every failure upgrades the layer that let it through.**

| Failure | Becomes | Layer |
|---------|---------|-------|
| Could not see needed information | a read-only tool or command | harness |
| Edited a file it should not touch | a deny rule or a fence | harness |
| "Fixed" with no reproducing test | a required CI check | loop |
| Same error repeated | a stop condition, a better feedback format | loop |
| Parallel nodes overlapped | a scope-splitting rule | graph |
| Trivial and risky changes reviewed alike | an undo tier reclassified | graph |

- Write it twice: every rule exists as prose in `AGENTS.md`, with its reason, and as an enforcing check (lint, CI, hook or permission). One without the other is unfinished.
- "Tell the agent to be more careful" is not a lesson. It is allowed only when no structural fix exists, with that reason written down.

**The test:** If this failure happened again tomorrow, what would stop it besides the model remembering?

See [EXAMPLES.md](./EXAMPLES.md) for each principle in a concrete scenario.

## The Skill Checks Itself

Principle 5 applies to this skill as well. Its rules are prose in `skills/harness-loop-graph/SKILL.md` and code in `skills/harness-loop-graph/scripts/check.sh`, a dependency-free bash script that refuses to call a task done when the record says otherwise.

| Rule | Fails when |
|------|------------|
| `evidence` | a `done_when` ID is missing from `summary.md`, unchecked, names no `evidence:` path, or the path does not exist |
| `t2-review` | a T2 decision has no `Decided by:` line containing `reviewer` and `approve` |
| `t3-gate` | a T3 node is `frozen` with no `approved` approval listing it |
| `pending-gate` | a node is `frozen` while a `pending` or `blocked` approval still lists it |
| `loop-budget` | a node that is not `blocked` has more than 3 attempts, or the same `SAW:` 3 or more times |

A T3 node marked done while its approval is still pending:

```
$ .agent/bin/check.sh T-001
FAIL [t3-gate] T-001: N3 is a frozen T3 node with no approved approval listing it
FAIL [pending-gate] T-001: N3 is frozen but an approval for it is still pending/blocked
check.sh: 2 violation(s)
```

A clean record prints `check.sh: ok (1 task(s))` and exits 0. Violations exit 1, usage errors exit 2. The file formats it reads are in `skills/harness-loop-graph/references/formats.md`, and `bash tests/run.sh` exercises every rule.

What it does not do: `check.sh` checks the record, not reality. It can tell that an evidence file exists. It cannot tell whether the file is truthful, or whether the reviewer actually read the diff. That gap is what the independent reviewer is for.

## Install

**Requirements:** bash 3.2+ with awk, grep and sed. Claude Code for the permission rules and the trace hook (other agents get a logging fallback). `jq` is optional. The harness creates a tracked `.agent/` directory in your repo; only `.agent/traces/` is git-ignored.

**Option A: Claude Code plugin (recommended)**

From within Claude Code, add the marketplace:
```
/plugin marketplace add DalecB/harness-loop-graph
```

Then install the plugin:
```
/plugin install harness-loop-graph@harness-loop-graph
```

**Option B: copy the skill**

Copy `skills/harness-loop-graph` into `~/.claude/skills/` (all projects) or `.claude/skills/` (one project):
```bash
git clone https://github.com/DalecB/harness-loop-graph
cp -r harness-loop-graph/skills/harness-loop-graph ~/.claude/skills/
```

## Usage

Bootstrap once per repository:
```
set up harness-loop-graph in this repo
```
This scouts the project, records a baseline of test, lint and build, writes `AGENTS.md` and `.agent/` (with the checker at `.agent/bin/check.sh`), and merges permissions and the trace hook into `.claude/settings.json`. An existing `AGENTS.md` or `CLAUDE.md` is merged into, never overwritten.

Then run tasks:
```
fix issue #142 with harness-loop-graph
```
You get back a short message: the result, any approvals waiting (batched, each with a recommendation), and the path to `summary.md`.

## Key Insight

A line from [Andrej Karpathy's post](https://x.com/karpathy/status/2015883857489522876) on coding with LLMs describes the loop at the center of this skill:

> "Don't tell it what to do, give it success criteria and watch it go."

This repository is an independent project; Karpathy has no involvement in it. What it adds is the rest of what a loop needs before you can walk away from it:

- A **harness**, so the loop has limits on what it may touch and leaves a trace of what it did.
- A **graph**, so each part of the work goes to an agent whose context holds only that part, and nobody reviews their own work.
- A **gate**, so the one category the loop must not close by itself, the irreversible, waits for a person.

## How to Know It's Working

- **Approvals arrive in batches, each with a recommendation.** Most of your replies are one line.
- **Every finished task has a `summary.md` with evidence paths**, and `check.sh` exits 0 on it.
- **`.agent/LESSONS.md` grows, and the same failure stops coming back.**
- **Reviewers sometimes request changes.** A reviewer that always approves is a smell.
- **A fresh session picks up a task from `.agent/`** without asking you to recap.

## Customization

- **Gate policy.** The tier table is copied into the `Gate policy` section of your project's `AGENTS.md`. Edit it there and your version wins.
- **Walls.** The deny and ask lists in `.claude/settings.json` start from `skills/harness-loop-graph/templates/` and should be adjusted to the risky areas found during bootstrap.
- **Loop budget.** `check.sh` reads `HLG_MAX_ATTEMPTS` (default 3).
- **Roles.** Role prompts are in `skills/harness-loop-graph/references/roles.md`.

## Tradeoff Note

This workflow is heavy for trivial work. For a typo or an obvious one-liner, use single-loop mode or skip the skill.

The hooks and permission rules are specific to Claude Code. Elsewhere there is a fallback: the orchestrator writes the tools and commands it used into `runs.md` by hand, and role prompts are attached to general-purpose agents.

`check.sh` validates bookkeeping, not truth. It makes skipping a step visible. It does not make a dishonest record honest.

## Related Work

- [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills), `agent-harness`: an executable loop controller that refuses to close while tasks are unverified.
- [stellarlinkco/myclaude](https://github.com/stellarlinkco/myclaude), `harness`: long-running, multi-session work with git rollback on failure and error categories.
- [Dfintz/Fintz-harness-kit](https://github.com/Dfintz/Fintz-harness-kit): an operating contract for many coding agents (Claude Code, Codex, Cursor, and others), shipped as a skill and a Claude Code plugin with a runnable loop engine.
- Birgitta Böckeler, ["Harness engineering for coding agent users"](https://martinfowler.com/articles/harness-engineering.html) on martinfowler.com: the framing that an agent is a model plus a harness.

This repository's angle: a decision policy based on undo cost, human approvals batched with recommendations, and a rule that maps each failure to the layer that should absorb it.

## License

MIT. See [LICENSE](./LICENSE).

The original Korean version of the skill, by the author, is in [`docs/ko/`](./docs/ko/SKILL.original.md).
