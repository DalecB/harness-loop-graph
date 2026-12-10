# <T-###> · <short title>
goal: <one sentence>
inputs: <issue or request verbatim, related files, logs>
output: <a reviewable artifact: PR, document, script>
constraints: <what is forbidden; fence = paths that may be edited>
assumptions: <where the request could be read two ways and which reading was taken (D-####)>
done_when:
- [DW1] <deterministic check: `command` exits 0 / test name passes>
- [DW2] <deterministic check: screenshot condition, API response, measured number>
undo_tier: <T1|T2|T3 — the highest tier of any node in the task>
unverified:
- [R1] <what only the real environment can show> · how: <the check to run there> · status: open
