# Build log

Plan: `11_Build_Plan_EN.md`. One entry per step: date, step, status, result numbers, and anything that differs from the plan.
A later session resumes from the first step that is not marked DONE. Gates are recorded here with their numbers.

| Date | Step | Status | Result numbers | Differs from the plan |
|---|---|---|---|---|
| 2026-12-07 | 0. Project folder | DONE | Repo from the zip at `c9e5602` (`work/direction-1-pilot`); `git fetch` shows nothing newer; branch `work/interim-build` created and pushed | Zip unpacked to a temp folder, checked, then copied in. `README.md` and `pilot.jsonl` came with CRLF endings; restored to the committed LF versions (same text). `Project Notes/sources/` and the other local-only files were already excluded by `.git/info/exclude` |
