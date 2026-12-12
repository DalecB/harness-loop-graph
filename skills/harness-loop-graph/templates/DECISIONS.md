# Decisions

Append-only. One entry per decision, newest last. Never edit an old entry;
add a new one that supersedes it. `T-000` is the harness install itself.
A T2 entry needs `Decided by:` to contain `reviewer` and `approve`.

## D-0001 · <YYYY-MM-DD> · T-000 · T2
Decision: install the harness-loop-graph harness (.agent/, AGENTS.md, <actual restrictions and logging mode>)
Options: <A) defaults as shipped  B) adjusted gate policy / deny list: what and why>
Why: <how the commands were inferred, why these restrictions, which danger zones were found>
Evidence: evidence/baseline/<file>
Decided by: agent(orchestrator) + reviewer approve
Undo: <revert commit … / delete .agent/ and the merged sections>
