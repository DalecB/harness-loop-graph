mode: graph

| id | job | input | output | done_when | role | tier | status |
|----|-----|-------|--------|-----------|------|------|--------|
| N1 | field test (red) | request | failing test | red | implementer | T1 | frozen |
| N2 | coupon field | N1 test | diff | DW1 DW2 | implementer | T1 | frozen |
| N3 | review | diff | verdict | approve | reviewer | T1 | blocked |

edges: N1→N2, N2→N3, N3→N4
