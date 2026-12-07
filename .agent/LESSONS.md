# Lessons

L-0001 · 2026-12-07 · tests used GNU-only `sed -i`, would fail on macOS CI · fixtures were only ever run on Linux · CI matrix includes macos-latest; tests use `sed -i.bak` · loop

L-0002 · 2026-12-07 · shellcheck failed on first CI run (SC2001 style, tests/run.sh) · shellcheck could not run locally, so CI was the first run · indent() helper; keep shellcheck as a required CI job · loop
