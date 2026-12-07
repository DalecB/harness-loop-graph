# Baseline

State of the repo when the harness was installed. Failures listed here
predate agent work and are not blamed on later tasks.

date: <YYYY-MM-DD>
commit: <git sha>

| check | command | result | log |
|---|---|---|---|
| test | `<command>` | <pass / N failing> | evidence/baseline/test.log |
| lint | `<command>` | <pass / N errors> | evidence/baseline/lint.log |
| typecheck | `<command>` | <pass / N errors / none> | evidence/baseline/typecheck.log |
| build | `<command>` | <pass / fail> | evidence/baseline/build.log |

## Known failures
- <test or rule name — one line each, or "none">
