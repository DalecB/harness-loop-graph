mode: <graph|single-loop>

| id | job | input | output | done_when | role | tier | status |
|----|-----|-------|--------|-----------|------|------|--------|
| N1 | <write the failing check> | <issue> | <failing test> | <red on current code> | implementer | T1 | pending |
| N2 | <make it pass> | <N1 test> | <diff> | <DW1> | implementer | T1 | pending |

edges: <N1→N2 (why N2 cannot start first); N3 ∥ N2>
