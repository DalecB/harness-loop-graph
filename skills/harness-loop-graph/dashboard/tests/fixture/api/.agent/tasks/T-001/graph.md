mode: graph

| id | job | input | output | done_when | role | tier | status |
|----|-----|-------|--------|-----------|------|------|--------|
| N1 | coupon spec (red) | request | failing test | red on main | implementer | T1 | frozen |
| N2 | coupon validation | N1 test | diff | DW1 | implementer | T2 | frozen |
| N3 | review | diff | verdict | approve | reviewer | T1 | frozen |
| N4 | run migration 0042 | PR | prod table | smoke ok | human | T3 | pending |

edges: N1→N2, N2→N3, N3→N4
