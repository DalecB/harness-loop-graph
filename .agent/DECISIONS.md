# Decisions

## D-0002 · 2026-12-07 · T-001/N2 · T2
Decision: English SKILL.md is canonical; the author's Korean original stays in docs/ko/
Options: A) Korean only  B) English canonical + Korean original kept  C) two maintained SKILL.md files
Why: A limits reach; C means two copies drift. README.ko.md covers Korean readers.
Evidence: evidence/T-001/n4-review.md
Decided by: agent(orchestrator) + reviewer approve
Undo: swap SKILL.md for docs/ko/SKILL.original.md

## D-0003 · 2026-12-07 · T-001/N1 · T1
Decision: check.sh in bash 3.2 + POSIX awk/grep/sed, no dependencies
Options: A) bash+awk  B) Python  C) Node
Why: runs on stock macOS and Linux; the skill targets any stack
Evidence: evidence/T-001/n1-tests-green.log
Decided by: agent(orchestrator)
Undo: revert commit

## D-0004 · 2026-12-07 · T-001/N2 · T1
Decision: task templates live in templates/task/
Options: A) flat templates/  B) templates/task/
Why: the four files are copied as one unit into tasks/T-###/
Evidence: evidence/T-001/n4-review.md
Decided by: agent(implementer)
Undo: move files, update SKILL.md paths

## D-0005 · 2026-12-07 · T-001/N2 · T2
Decision: permission examples use prefix forms and Edit() denies; the original's mid-pattern wildcards were dropped
Options: A) keep Bash(*migrate*)  B) prefix forms per current Claude Code docs
Why: Write() rules do not match per the docs; mid-pattern argument matching is fragile
Evidence: evidence/T-001/n4-review.md
Decided by: agent(implementer) + reviewer approve
Undo: edit templates/settings.json
