mode: graph

| id | job | input | output | done_when | role | tier | status |
|----|-----|-------|--------|-----------|------|------|--------|
| N1 | formats spec, check.sh, tests | Korean skill | script + 19 tests | DW1, DW2 | implementer (orchestrator) | T1 | frozen |
| N2 | English SKILL.md, roles, templates, trace.sh | Korean skill, formats.md | skill directory | templates pass check.sh | implementer (Fable) | T2 | frozen |
| N3 | README.md, README.ko.md, EXAMPLES.md | Korean skill, reference repo, check.sh | docs | snippets accepted by check.sh | implementer (Fable) | T2 | frozen |
| N4 | independent review + fixes | N1-N3 | verdict | DW3 | reviewer (Opus) | T1 | frozen |
| N5 | publish public repo on GitHub | this repo | public repo | author approval | human | T3 | pending |

edges: N1→N2 and N1→N3 (both must match formats.md); N2 ∥ N3 (early-start test: README only needs the fixed layout); N2,N3→N4; N4→N5
