# Build log

Plan: `11_Build_Plan_EN.md`. One entry per step: date, step, status, result numbers, and anything that differs from the plan.
A later session resumes from the first step that is not marked DONE. Gates are recorded here with their numbers.

| Date | Step | Status | Result numbers | Differs from the plan |
|---|---|---|---|---|
| 2026-12-07 | 0. Project folder | DONE | Repo from the zip at `c9e5602` (`work/direction-1-pilot`); `git fetch` shows nothing newer; branch `work/interim-build` created and pushed | Zip unpacked to a temp folder, checked, then copied in. `README.md` and `pilot.jsonl` came with CRLF endings; restored to the committed LF versions (same text). `Project Notes/sources/` and the other local-only files were already excluded by `.git/info/exclude` |
| 2026-12-07 | 1. Environment and smoke test | DONE | All pins resolved (torch 2.15.0+cu132, transformers 5.26.0; Python 3.12.16 in `D:\venvs\suff312`). Qwen2.5-1.5B-Instruct rev `989aa798`. RTX 4080: 8/8 zero-shot replies parse; 32/32 overfit answers exact after 17 epochs (loss 0.0016); peak 5.45 GB; training about 1.7 s per batch of 4 at about 1,900 tokens (about 40 min per full run) | **transformers 5.26 downloads and runs "kernels" from the Hugging Face Hub by default.** In the first run it fetched `kernels-community/liger-kernels` and began importing it before failing on a missing library. Now switched off (`USE_HUB_KERNELS=NO` in `common.py` and `env.ps1`); the downloaded kernel cache was deleted. `uv` lives in its own venv `D:\venvs\uvtool`. The training script was written straight into `Code/training/` with the Step 2 fixes, so the smoke test checks the real code |
