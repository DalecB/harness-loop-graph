mode: graph

| id | job | input | output | done_when | role | tier | status |
|----|-----|-------|--------|-----------|------|------|--------|
| N1 | coupon report | request | job + CSV | DW1 | implementer | T2 | frozen |
| N2 | schedule on the production cron | N1 job | cron entry | first run ok | human | T3 | pending |

edges: N1→N2
