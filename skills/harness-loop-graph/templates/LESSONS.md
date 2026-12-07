# Lessons

Append-only. One line per failure. Fix the layer, not only the output.
Layer is one of: harness (what the agent can see and touch), loop (how done
is judged), graph (how work is split and gated).
"Tell the agent to be careful" is not a fix. Allowed only when no structural
fix exists, and then say why.

Format:
`L-#### · date · symptom · cause · fix (file or check) · layer`

<!-- example
L-0001 · 2026-11-17 · N2 "fixed" the bug with no reproducing test · check was written after the fix · CI job requires auth.redirect.spec.ts · loop
-->
