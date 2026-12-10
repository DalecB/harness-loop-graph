# Approvals

The human gate queue. Agents add requests; only a human changes a status to
`approved` or `rejected`. Batch requests and give each a recommendation, so
"all as recommended" is a complete answer. Entry format:

    ## A-<####> · <T-###> · status: <pending|approved|rejected|blocked>
    Request: <the exact action, e.g. run migration 0042 on the production DB>
    Recommend: <approve|reject>. <impact, with an evidence path>
    Alternative: <the other option>
    Undo: <how to reverse it, and whether that was verified>
    Nodes: <nodes waiting on this, e.g. N5>
    Continuing meanwhile: <independent nodes, e.g. N3, N4>
    Unverified: <contract R# items this depends on, or omit>

Use `blocked` when a loop gave up: attach what was tried and every dead end.
Write real entries below, unindented.
