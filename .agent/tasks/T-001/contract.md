goal: package the harness-loop-graph skill as a public, installable GitHub repo in the format of forrestchang/andrej-karpathy-skills
inputs: docs/ko/SKILL.original.md (author's Korean skill), the reference repo's README/EXAMPLES/plugin layout
output: this repository (README, README.ko, EXAMPLES, English SKILL.md, templates, check.sh, tests, CI, plugin manifests)
constraints: no publishing or pushing (T3, author decides); no personal data; author name left as the OWNER placeholder (later set to DalecB)
assumptions: English SKILL.md is canonical and the Korean original is kept under docs/ko (D-0002)
done_when:
- [DW1] `bash tests/run.sh` exits 0
- [DW2] tests were red before check.sh existed
- [DW3] an independent reviewer on a different model approves the package
undo_tier: T3
