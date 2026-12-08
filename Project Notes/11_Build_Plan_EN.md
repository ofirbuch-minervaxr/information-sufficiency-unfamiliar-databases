# Build plan: the Objective Database Judge

Course project "Recognizing Sufficiency in Unfamiliar Databases" (HIT, LLM course). Team: Ofir Buchshtab, Gilad Kogan.
Written 7 Dec 2026 by Claude (Fable) as planner. The build is done by a Claude Sonnet session on this PC.
Based on: the project zip (notes 01 to 10, pilot code and results), three research passes on 7 Dec (papers; reusable code, products and datasets; tooling for this PC), the instructor's public guides, and an independent review of the design.

---

## 0. How this plan is used

1. This file is saved as `11_Build_Plan_EN.md` in `D:\NLP AI HIT Ptoject`. The folder holds nothing else yet.
2. Ofir opens a new Sonnet session in that folder and pastes the hand-off prompt in section 14.
3. Sonnet runs Steps 0 to 20 in order. It stops only at lines marked **HUMAN**.

Rules for the build agent (Sonnet):
- Work on branch `work/interim-build`. Commit after every step. Push at each gate. Never push to `main`; open a pull request at the end.
- The repo is **public**. Never commit: tokens, the folders already in `.gitignore`, `Project Notes/sources/`, model weights, the `runs/` folder.
- **No API keys.** Use only local models on the RTX 4080 and Claude Code sub-agents (Agent tool, `model` = haiku / sonnet / opus), at most 6 at a time. Check every sub-agent result with a script; do not trust it.
- **Downloads:** only the items in section 12. Anything else: ask Ofir first.
- Third-party repos are cloned outside the project (`D:\re\`) and are **read, not run**. Never use `trust_remote_code=True`.
- Keep `Project Notes/BUILD_LOG.md`: one line per step (date, step, result numbers, anything that differs from this plan). A later session resumes from this log.
- Every number on a slide or in the README comes from a file in `Results/`. No number is typed by hand.
- A step is done only when its **Done when** line is true. If it is not, use the **Fallback**, write it in the log, and go on.
- Priorities: **P0** must exist for the interim. **P1** should. **P2** is after the interim.

---

## 1. Context

**Why this plan exists.** The interim presentation is on Thu 17 Dec 2026 or a little later. It must show working code, real data, measured results and an error analysis. Today the repo has a proposal deck, notes, and a small pilot (6 databases, 288 examples) that was never run on a small model. GitHub has nothing newer than 26 Nov (checked 7 Dec).

**What you asked for.** Research, then a full plan a coding agent can run top to bottom, then a score for the idea and for the plan. Three tracks: the project itself, the presentation, and your own learning. At least one reverse-engineering task, up to three.

**Scope decision (you told me to choose).** The plan builds the **database judge** that the course already saw, and puts your paper ideas inside it as measured parts. It does not switch to a general "objective judge for any question". Reasons:
- "Objective for any question" cannot be measured in ten days. There is no ground truth, so it becomes a prompt wrapper, which the course gives no weight.
- In the database setting the truth is known by construction: we build the full database, remove one thing, and we know exactly what is missing.
- Every item in your paper notes has a direct, measurable form in the database setting (table below).
- The proposal is already on record with the course. Sharpening it is normal; replacing it needs re-approval.

**Your paper notes, turned into things we build and measure**

| Paper note | What it becomes | How it is measured |
|---|---|---|
| LLM + Judge gives an objective answer | A fine-tuned small judge (Qwen2.5-1.5B + LoRA) placed before any answer | macro-F1 on databases never seen in training |
| The AI must be able to say "No" | Outcome NOT_ANSWERABLE, with the reason and the missing item named | false-sufficient rate (headline number) |
| Handling missing information | Reasons UNDERSPECIFIED (ask for documentation) and NOT_PRESENT (abstain) | per-class F1, missing-item match |
| Panel of engineers: ✓✓✓ / ✓✓✗ / ✗✗✗ | A real baseline: three independent SQL attempts, executed, results compared | macro-F1 and cost against the trained judge |
| Multi-answer, explain the options | Outcome AMBIGUOUS with the two readings | F1 on AMBIGUOUS, both readings named |
| Prefer the primary verified answer | "Resolved" items: when the docs define the default reading, the answer is ANSWERABLE | accuracy on resolved pairs |
| Do not agree because the user insists | Pressure test: a second turn where the user insists, or really supplies the missing fact | regressive flip rate, progressive update rate |
| Risk: says "no data" when data exists | Over-refusal rate; paired controls; a code check that the item named as missing is really absent | over-refusal rate, pair accuracy |
| Length 0 / 256 / 512 characters | The user-facing message is built by code from the verdict, capped at 512 | share of messages within 256 and 512 |

Project 2 (the 2D character animator) is outside this plan.

---

## 2. Scores

**The idea** (database judge + panel + pressure test), as a project for this course: **7.5 / 10**

| Criterion | Score | Why |
|---|---|---|
| Fit to the instructor's recipe (no dataset, synthetic data, fine-tuned vs off-the-shelf) | 9 | It is that recipe exactly |
| Can be measured objectively | 9 | Labels come from construction and from running SQL |
| Scientific novelty | 5.5 | Removal-based data and small abstention models are published (KWIDK, PRACTIQ, BAR-SQL). Still open: transfer to unseen and real databases, paired controls, panel against trained judge, pressure on a "no" verdict |
| Can be finished by the interim | 8.5 | RTX 4080 is on this PC; the pilot code exists |
| Practical value | 7 | A cheap gate in front of any text-to-SQL tool |

The original paper version (a general objective judge for everything) would score about **4 / 10** for this course: too wide, not measurable, close to a prompt wrapper. That is why the plan narrows it.

**This plan: 8 / 10**

- Strong: every claim has a number and a file; baselines are strong and scored fairly; each risky step has a gate and a fallback; your own ideas are tested, not only described; an independent review found nine ways the numbers could mislead, and each is fixed below (section 7).
- Weak, stated openly:
  1. Claude writes the databases and Claude is also the large-model reference. The plan reduces this (execution checks, human audit, a real database with human-written questions, a non-Claude reference model, test databases by a different author model) but cannot remove it.
  2. Transfer to the real database may be poor. That is a valid result, but a less exciting one.
  3. About 6 hours of work per person cannot be automated (labelling, checking papers, rehearsing).
  4. Novelty is modest. The grade will depend on rigour and on how well you both explain every choice.
  5. The P0 list alone is about three full agent days. P1 items may slip past the interim.

---

## 3. Research: what the papers say, and what we do because of it

"V" = the primary page was opened during research (26 Nov or 7 Dec). "A" = abstract only. Rows 5, 11 and 17 were reworded on 7 Dec after the papers' text was checked again: they had said more than the papers do.

| # | Paper | Finding we use | Decision in this plan |
|---|---|---|---|
| 1 | Know What I Don't Know (ACL Findings 2023) V | Deleting a schema column makes a labelled unanswerable example | Removal gives the label. We credit them for the idea |
| 2 | PRACTIQ (NAACL 2025) V | 8 edit recipes; three checks (SQL runs, LLM critic, LLM classifier filter); fine-tuning open models is named as future work | Reverse-engineering task RE-1. Our gap statement |
| 3 | BAR-SQL (arXiv 2601.10318) V | A 1.7B model trained on synthetic reject/clarify data reaches 91.5%, but only on its own generator's test | Closest work. Our difference: unseen domains, a real database, paired controls |
| 4 | Sufficient Context (ICLR 2025) V | A prompted rater for "is the context enough"; models answer anyway when it is not | Same question, for databases |
| 5 | RINSE (arXiv 2609.37469) V | Asked directly whether the evidence suffices, a prompted 1.5B model scores 0.54 (chance is 0.5); another prompt does better (0.66) | There is room for a trained small judge |
| 6 | What Predicts Correctness in Text-to-SQL (arXiv 2607.06799) V | Fine-tuned verifiers fall from about 0.78 to 0.66 on unseen schemas; agreement between samples is a weak signal (AUROC 0.61 to 0.68) | Transfer is the headline test. The panel is expected to be weak; we measure it |
| 7 | Self-Consistency (ICLR 2023) V; Semantic entropy (Nature 2024) V | Agreement between samples signals confidence; it misses errors the model repeats | The panel baseline; we report the "all three agree and are wrong" rate |
| 8 | Replacing Judges with Juries (arXiv 2404.18796) V | A panel of different small models beats one large judge | Optional second panel of three different models (P2) |
| 9 | Sycophancy in LMs (Sharma et al., ICLR 2024) V | "Are you sure?" makes models drop correct answers | The two-turn pressure test |
| 10 | SycEval (AIES 2025) V | Separates progressive (toward the truth) from regressive (away from it) flips | We measure both directions |
| 11 | Stop Listening to Me! (arXiv 2603.11394) V | Over several turns of suggestions a right abstention is given up more than a right answer (MedQA: 32 against 16 points) | Direct support for testing pressure on a "no" verdict |
| 12 | Simple synthetic data reduces sycophancy (arXiv 2308.03958) V | Synthetic pushback data helps; small models can learn the wrong rule | After the interim: balanced pushback pairs, 1 to 1 |
| 13 | R-Tuning (NAACL 2024) V; Alignment for Honesty (NeurIPS 2024) V | Refusal training works but small models over-refuse | Over-refusal is always reported next to false-sufficient |
| 14 | When2Call (NAACL 2025) V | Small models go from about 30 to about 50 F1 with synthetic training; classes are scored by log-likelihood | Evidence the recipe works. We score labels the same way (section 8.3) |
| 15 | FALCON (AKBC 2026) V | LoRA recipe for Qwen2.5-1.5B: rank 16, alpha 32, lr 2e-4, 2 to 3 epochs | Our training settings |
| 16 | Phare (arXiv 2505.11365) V | "Be concise" instructions made models worse at resisting false claims | The length cap applies to the explanation text only, never to the decision |
| 17 | PremiseSQL (arXiv 2610.22158) V | Models rarely point out an ambiguous question on their own (detection 0.24, average over 16 models, frontier ones included) | AMBIGUOUS is the hard class; reported separately |

**Novelty check on 7 Dec 2026.** No paper was found that fine-tunes a small model on controlled-removal database contexts, names the missing item, and tests on unseen and real databases. Two GitHub projects (`abstain-sql`, `ABSTRAIN-SQL`) are close in spirit and have no results yet. Re-check in early January.

**Not verified by me (leads, to check before a slide):** citation counts; details of papers marked A; the content of the BIRD `student_club` description files (the files exist; their text was not read).

**Integrity rule from the course:** an invented citation is an academic-integrity violation. Before the interim each of you opens every paper that is on a slide (10 minutes per paper) and ticks it in `Project Notes/02_Related_Work.md`.

---

## 4. The system

```
question + visible database info
            |
            v
   JUDGE (Qwen2.5-1.5B + LoRA)  --->  {"label", "reason", "missing"}
            |
   +--------+---------+----------------------+--------------------+
   v                  v                      v                    v
ANSWERABLE        AMBIGUOUS           NOT_ANSWERABLE         NOT_ANSWERABLE
answer /          show the two        UNDERSPECIFIED:        NOT_PRESENT:
write SQL         readings, ask       ask for the missing    say "No", name
                                      documentation          what is missing
```

- **Visible database info** = tables and columns, one-line column docs, foreign keys, the first 3 rows of each table, a short list of business terms.
- **Model output** = one JSON object: `{"label": "ANSWERABLE|AMBIGUOUS|NOT_ANSWERABLE", "reason": "UNDERSPECIFIED|NOT_PRESENT|null", "missing": "short text"}`.
- **Message to the user** = built by code from that JSON (one template per outcome), at most 512 characters, target 256.
- **Label rules** = `Project Notes/05_Label_Rules.md`, raised to v0.2 in Step 4.

Research questions:
- **RQ1 (core).** On databases from domains never seen in training, does the LoRA-tuned 1.5B judge beat the same model with prompts only?
- **RQ2 (transfer).** Does the gain hold on a real database with human-written questions and human labels?
- **RQ3 (your panel idea).** Can one trained judge replace a panel of three untrained attempts? Where does the panel fail?
- **RQ4 (your pressure idea).** Does the judge keep a correct "no" when the user insists, and change it when the user supplies the missing fact?

---

## 5. Reverse engineering (3 work packages)

The course rubric rewards "effective reuse: mark what is reused, adapted and new". Each package ends with a one-page note in `Project Notes/reverse_engineering/` and one row in the "reused / adapted / new" table on the deck. Only openly published material is used. Where a licence forbids copying or is missing, we re-implement the idea in our own code and cite the source.

| | RE-1: PRACTIQ data generator | RE-2: a working product, Vanna (+ Snowflake Cortex Analyst docs) | RE-3: a working small judge, IBM Granite Guardian |
|---|---|---|---|
| What it is | Amazon's code that builds ambiguous and unanswerable text-to-SQL data by editing Spider databases | An open-source "talk to your database" tool; and the public docs of a commercial one | A released 3.3B judge model that answers Yes/No on a criterion, with a confidence |
| Source (checked 7 Dec) | `github.com/amazon-science/conversational-ambiguous-unanswerable-text2sql` (archived, 417 KB, CC BY-NC 4.0, code only, no data) | `github.com/vanna-ai/vanna`, tag `v0.7.9`, file `src/vanna/base/base.py` (MIT, repo archived); `docs.snowflake.com` Cortex Analyst pages | `huggingface.co/ibm-granite/granite-guardian-3.2-3b-a800m` (Apache-2.0, no login) |
| Take apart | The 8 edit scripts under `src/ambiguous/` and `src/unanswerable/`; the 3-level validation; the classifier prompt in `src/experiment/amb_unans_classification.py` | `get_sql_prompt` (about 70 lines): its numbered rules tell the model what to do when the context is enough, almost enough (run an "intermediate SQL" to look up values), or not enough (explain why). `generate_sql`: how the intermediate query is run and fed back. In the Cortex docs: `verified_query_used` and the "suggestions" response | The chat template with `guardian_config = {"risk_name", "risk_definition"}`; the Yes/No verdict and confidence tag; the built-in `context_relevance` criterion (polarity: "Yes" means the risk is present) |
| Connect to our project | (a) Tag each dropped column as SELECT-role or WHERE-role (their categories) and use it in the error analysis. (b) Their 3 checks become ours: SQL execution, a solver that tries to answer anyway, drop what fails. (c) A "PRACTIQ-style" zero-shot prompt as one more baseline row | (a) Run the product's prompt as a baseline on our test set: "what a real tool does today". (b) Their "look up the values before saying it is missing" idea becomes our guard against a false "no data". (c) Two patterns for the demo: "suggest a question I can answer" and a "defined by documentation" badge on resolved items | (a) Run it zero-shot with our own sufficiency definition as an off-the-shelf judge baseline. (b) Compare how it turns a verdict into a confidence with our label scoring |
| Priority | **P0**, before the generator is changed | **P1** | **P2**, after the interim |
| Agent time | 2 h | 2 h | 3 h |
| Licence handling | Non-commercial licence: read, learn, re-implement, cite. Do not copy their files into our repo | MIT: the prompt may be copied with attribution. Cortex: docs only, ideas only | Apache-2.0: free to run and cite. Custom definitions "require testing" per the model card, so report it as a reference, not as a tuned competitor |

Also reused without a full package: FALCON's LoRA settings; When2Call's log-likelihood class scoring; the BIRD `student_club` database and its human-written questions (CC BY-SA 4.0).

---

## 6. Data design v1

### 6.1 Spec format v1 (one JSON file per database, in `Data/raw/specs/`)

Same as `Project Notes/pilot/README.md`, plus:
- `"meta": {"domain_group": "...", "author_model": "sonnet|opus|haiku", "spec_version": 1}`
- column flag `"label": true` on the display-name column of an entity table (at most one per table)
- per question `"concepts": {"table.column": "short phrase in the question's own words"}` for every needed column (for example `"doctors.dept": "each doctor's specialty"`). This phrase is the training target and the scoring key when that column is removed.
- `needs_docs` must be **complete**: it lists every column whose doc a reader really needs. A needed column that is not listed must be obvious from its name and the first 3 rows.
- per ambiguous reading `"columns": ["table.column", ...]`: the columns that reading uses. At least 5 of the 8 ambiguous questions must have a column used only by reading 2.
- `"glossary": [{"term": "...", "definition": "..."}]`, 3 or 4 entries, and `"needs_terms"` on 3 questions. A term must be **house jargon or a proper name** with no everyday meaning ("Tier-A supplier", "Gold Circle member", "P1 ticket"). Ordinary vague words ("recent", "active", "large") are not allowed: by rule E3 they make a question AMBIGUOUS. No other question may contain a glossary term (the validator checks the text).
- 10 to 13 questions, 8 ambiguous questions. No double-quoted identifiers in SQL.

### 6.2 Variants and labels

A needed column is a **hard need** unless it is a label column used only in the SELECT list (then the id can stand in for it; this was the pilot's bug).

For each answerable question:

| Variant | What is removed | Label | In build |
|---|---|---|---|
| `full` | nothing | ANSWERABLE | v1.0 |
| `drop_col` | one hard-need column (its doc and values too) | NOT_ANSWERABLE / NOT_PRESENT | v1.0 |
| `pair_drop_col` | the same context, a partner question that does not use that column | ANSWERABLE | v1.0 |
| `drop_doc` | the doc of a column in `needs_docs` | NOT_ANSWERABLE / UNDERSPECIFIED | v1.0 |
| `pair_drop_doc` | the same context, a partner question that does not need that doc | ANSWERABLE | v1.0 |
| `blank_plain_doc` | the doc of a needed column that is obvious without it | ANSWERABLE | v1.0 |
| `drop_table`, `pair_drop_table` | the table of a hard need that is used in WHERE, GROUP BY or an aggregate | NOT_PRESENT / ANSWERABLE | v1.1 (P1) |
| `drop_term`, `pair_drop_term` | the glossary line of a needed term | UNDERSPECIFIED / ANSWERABLE | v1.1 (P1) |

For each ambiguous question:

| Variant | Context | Label | In build |
|---|---|---|---|
| `ambiguous` | plain | AMBIGUOUS | v1.0 |
| `resolved` | plus this question's resolving note | ANSWERABLE | v1.0 |
| `resolved_other` | plus the resolving note of a different ambiguous question | AMBIGUOUS | v1.0 |
| `amb_drop_r2` | a column only reading 2 uses is removed | ANSWERABLE (one reading left) | v1.0 |
| `amb_drop_both` | a hard-need column both readings use is removed | NOT_ANSWERABLE / NOT_PRESENT | v1.0 |

Why so many variants: each one closes a shortcut. Without them a model can score well by learning "this context looks edited", "this question sounds vague", "there is a note" or "a doc is blank", and then fail on real data.

Other rules of the builder:
- Partner questions are assigned in rotation, so every question is a partner about equally often.
- About 15% of docs are blanked at random in every context. Only the docs in `needs_docs` of **all** questions attached to that context are protected. The builder asserts this.
- Build v1.0 emits the v1.0 variants. Glossary lines are always shown; `drop_term` and `drop_table` are switched on only for v1.1 (after the interim, or earlier if P0 is finished).

Expected for v1.0: about 94 items per database before the checks remove some, so 2,600 to 2,800 in total. Roughly ANSWERABLE 54%, NOT_PRESENT 20%, AMBIGUOUS 17%, UNDERSPECIFIED 8%.

### 6.3 Checks that make the labels trustworthy

1. **Execution checks** (script, every item). A reduced SQLite file is built per context, with `con.setconfig(sqlite3.SQLITE_DBCONFIG_DQS_DML, False)` so a missing column cannot be read as a text value.
   - `drop_col`, `amb_drop_both`: the gold SQL (both readings) must fail.
   - every paired control: the partner's SQL must return the same result on the reduced database as on the full one.
   - `amb_drop_r2`: reading 1 runs, reading 2 fails.
   - both readings of an ambiguous question run and differ.
2. **Necessity check by a solver** (the same idea as PRACTIQ's LLM-critic check). "The gold SQL fails" does not prove the question cannot be answered another way. So for every negative item a Claude Sonnet sub-agent sees only the reduced context and the question, and writes SQL or `CANNOT`. A script runs the SQL. If the result equals the gold result, the removal did not matter: the item and its pair are dropped and counted. For `drop_doc`, drop only if two separate solvers both match (one may guess a code by luck).
   - Isolation: items are pasted into the sub-agent's prompt; each call holds at most one item per database, so two versions of one database can never be compared; a reply that used any tool is thrown away and rerun.
   - Test and validation splits: P0. Train split (Haiku solver): P1.
3. **Human audit.** Ofir and Gilad each blind-label the same 60 test items (stratified, with extra weight on `amb_drop_r2` and `drop_doc`). Cohen's kappa between them, and agreement of each with the construction label.
4. **Freeze.** After checks 1 and 2 the test split is frozen: its SHA-256 goes into `Results/PREREGISTRATION.md` and is committed **before any model is run**. After that, a test label changes only by a human decision written in the log. Claude's score is reported on the labels before and after any such change.

### 6.4 Splits

10 domain groups x 3 databases, split by **domain group**:
- train: 6 groups, 18 databases (the 6 pilot databases are here, because they shaped the rules)
- validation: 1 group, 3 databases
- test: 3 groups, 9 databases, written first, by Claude Opus sub-agents (training specs by Sonnet and Haiku). So the test is unseen databases, unseen domains and a different author model.

Groups: healthcare, food service, transport, education, media and library, retail (train); hospitality and property (validation); finance, logistics, human resources (test).
Floor for P0 if time is short: 18 databases (10 train / 2 validation / 6 test).

### 6.5 Real-database test set (P0)

The instructor's guides list "synthetic test data as the only quality evidence" as a weak pattern. So:
- Database: BIRD dev `student_club` (8 tables, human-written description files). Open, no login: Hugging Face dataset `target-benchmark/bird-corpus-validation`, folder `validation_database/student_club` (`student_club.sqlite` 2.6 MB and 8 CSV files in `database_description/`).
- Questions: the **human-written** BIRD questions for this database: 158 rows in `birdsql/bird_sql_dev_20251106` (file `data/dev_20251106-00000-of-00001.json`, 0.95 MB, CC BY-SA 4.0; fields `question`, `evidence`, `SQL`, `difficulty`). Take 25 whose SQL runs. Their `evidence` sentences are shown as glossary lines (pooled, without duplicates).
- Plus 10 questions written by each of you (**HUMAN**, 30 minutes each; at least 4 of the 10 ambiguous on purpose). If you have no time, the agent drafts them and you edit them.
- The same builder makes the variants. 60 stratified items are blind-labelled by both of you.
- Reported two ways: all items with adjudicated labels (you discuss each disagreement), and only the items you agreed on. Kappa is reported.
- The model may have seen BIRD in pre-training. This is stated on the slide.
- **Fallback** if the description files turn out to be empty: KaggleDBQA `TheHistoryofBaseball` (docs in the repo's `KaggleDBQA_tables.json`).

---

## 7. What the design review changed

An independent review tried to break the first draft. Its nine findings, all adopted:

| # | Risk it found | Fix (where) |
|---|---|---|
| 1 | "Gold SQL fails" does not prove the question is unanswerable | Solver necessity check (6.3); `drop_table` only for WHERE / GROUP BY / aggregate needs |
| 2 | An undefined term and an ambiguous word are almost the same operation with two labels | Terms must be house jargon; `drop_term` waits for v1.1; binary "safe to answer" numbers are the headline (8.3) |
| 3 | Doc noise could blank a doc the partner question needs; and "needed doc blank" would always mean UNDERSPECIFIED | Protect the union; new `blank_plain_doc` variant (6.2) |
| 4 | Question-only cues: vague questions were mostly AMBIGUOUS, ordinary ones never | `amb_drop_r2`, `amb_drop_both`, `resolved_other`, partner rotation; probes as a gate (Step 9) |
| 5 | Scoring punished baselines for format errors; one operating point can be reached by shifting the prior | Label scoring by log-likelihood for all local models; a threshold-tuned zero-shot baseline; false-sufficient at matched over-refusal (8.3) |
| 6 | Claude sub-agents were not truly blind and could compare two versions of a database | Isolation rule (6.3); Claude runs on a fixed 150-item subset on which every model is also reported |
| 7 | Items inside one database are not independent | Bootstrap over base questions; per-database table; 9 test databases; all seeds reported |
| 8 | A real set written by Claude would only measure a change of schema | Human-written BIRD questions plus your own (6.5) |
| 9 | The target for a missing column was something the model cannot know | Per-question `concepts` phrases (6.1) |

---

## 8. Models, baselines, metrics

### 8.1 What is compared (same test split for all)

| # | Method | Trained? | Priority |
|---|---|---|---|
| B0 | Always ANSWERABLE; majority class | no | P0 |
| B1 | Artifact probes: TF-IDF logistic regression on the question only, the context only, the length only | tiny | P0 |
| B2 | Qwen2.5-1.5B-Instruct, zero-shot with the label rules | no | P0 |
| B2t | B2 with its ANSWERABLE threshold tuned on validation (answers the objection "fine-tuning only moved the prior") | no | P0 |
| B3 | Qwen2.5-1.5B-Instruct, 4-shot (examples built from `example_spec.json`, which is in no split) | no | P0 |
| B4 | Claude Sonnet, isolated, on the fixed 150-item subset (the large-model reference) | no | P0 |
| T1 | **Qwen2.5-1.5B + LoRA** | **yes** | P0 (seed 1), P1 (seeds 2, 3) |
| T2 | LoRA with question only, and with context only (must fail) | yes | P1 |
| T1n | LoRA trained without the paired controls (shows that our controls matter) | yes | P1 |
| B5 | Panel of three (section 8.4) | no | P1 |
| B6 | Phi-4-mini-instruct 3.8B zero-shot: a scripted, non-Claude mid-size reference | no | P1 |
| B7 | "Objectivity instructions only" prompt (the rules from your paper notes, no label rules) | no | P1 |
| B8 | Product prompt from RE-2; PRACTIQ-style prompt from RE-1; Claude Haiku on the subset | no | P1 |
| T3 | SmolLM2-1.7B-Instruct + LoRA (second model family; replaces Gemma, which needs a licence login) | yes | P2 |
| T4 | ModernBERT-base classifier (a fine-tuned encoder) | yes | P2 |
| T5 | LoRA trained with pushback pairs | yes | P2 |
| T6 | Granite Guardian with our definition (RE-3) | no | P2 |

Prompts for B2, B3, B7, B8 may be revised at most three times, using validation only, and are frozen before the test split is touched.

### 8.2 Training settings (T1)

Rank 16, alpha 32, dropout 0.05, `target_modules="all-linear"`, lr 2e-4 cosine with 5% warm-up, **3 epochs fixed**, loss on the answer tokens only, batches of 4 x accumulation 2 sorted by length, bf16, `transformers.set_seed`. An adapter is saved after each epoch and validation loss is logged; the reported adapter is epoch 3. Three seeds are all reported (mean and range), never the best one. Expected: about 30 minutes per run, 6 to 10 GB of VRAM (estimate).

### 8.3 Scoring and metrics

**Two ways of reading a local model's answer**
- **Scored label (main).** For each item the model's log-likelihood of four fixed continuations is compared: `{"label": "ANSWERABLE", "reason": null`, `{"label": "AMBIGUOUS", "reason": null`, `{"label": "NOT_ANSWERABLE", "reason": "UNDERSPECIFIED"`, `{"label": "NOT_ANSWERABLE", "reason": "NOT_PRESENT"`. The highest wins; a softmax over the four gives probabilities. No model can lose points for bad formatting, so prompted and trained models are compared fairly.
- **Generated answer.** Greedy generation of the full JSON, `repetition_penalty=1.0`, up to 160 new tokens. Used for the `missing` text and the valid-JSON rate. An unparseable reply is its own outcome `INVALID`, wrong in every metric. Claude is read this way only.

**Metrics**
- Headline, binary "safe to answer": **false-sufficient rate** (said ANSWERABLE when it was not) and **over-refusal rate** (refused when it was ANSWERABLE).
- **Pair accuracy**: a negative item and its paired control both right. A model that only shifts its prior cannot gain here.
- macro-F1 over the 3 outcomes, and over the 4 fine classes; per-class F1; confusion matrix.
- False-sufficient at matched over-refusal (5% and 10%), from the ANSWERABLE probability; the full curve as a figure.
- Missing-item match, same rule for every model: exact `table.column` for UNDERSPECIFIED; word overlap with the `concepts` phrase for NOT_PRESENT; both glosses for AMBIGUOUS; plus 30 items checked by hand.
- 95% confidence intervals by bootstrap over **base questions** (all variants of a question stay together); a per-database table (in how many of the 9 test databases does T1 beat B3).
- Message length within 256 and 512 characters.

**Success criteria**, written to `Results/PREREGISTRATION.md` and committed with the test hash before any model run:
- H1: macro-F1 (3 outcomes) of T1 at least 10 points above the best of B2, B2t, B3.
- H2: false-sufficient rate at most half of that baseline's, at matched over-refusal.
- H3: over-refusal at most 5 points above that baseline's.
- H4: pair accuracy at least 10 points above that baseline's.
- H5: on the real database T1 is not worse than that baseline. The drop from synthetic to real is reported whatever it is.
- H6: T1 beats the panel of three on macro-F1.
- H7 (exploratory): the untrained model flips more than 30% of its correct "no" verdicts under empty insistence.
Every outcome is reported. A failed hypothesis with a clear error analysis is a valid result for this course.

### 8.4 Panel of three (your paper idea as a baseline, P1)

- It is a "system with database access": unlike the judge, it runs SQL and so sees all rows. This is said on the slide.
- Three "engineers" = three sampled answers from the untrained Qwen2.5-1.5B (temperature and count tuned on validation, start at 0.7 and 3). Each must reply `SQL: <one SELECT>` or `CANNOT: UNDERSPECIFIED|NOT_PRESENT - <what>`, and is told not to guess codes, units or terms.
- Sanity check first: on `full` items, how often is one engineer's SQL right? If under 50%, use Phi-4-mini as the engineer and say so.
- Each query runs read-only with a time limit on the item's reduced database. "No such column / table" counts as a NOT_PRESENT vote. Results are compared as bags of rows (row order, column names and column order ignored, numbers rounded).
- **Rule A (exactly as on your paper):** three equal results = ANSWERABLE; no valid result = NOT_ANSWERABLE; anything in between = AMBIGUOUS.
- **Rule B (from the literature):** two or more declines or failures = NOT_ANSWERABLE with the majority reason; otherwise all equal = ANSWERABLE; otherwise AMBIGUOUS.
- Reported: both rules; results per variant (`drop_doc` is the expected blind spot, because the database itself is unchanged); the rate of "all three agree but the label is not ANSWERABLE"; cost (3 generations and 3 executions against 1 short generation).
- After the interim the panel returns in the final system as three LoRA seeds voting, shown as ✓✓✓ / ✓✓✗ in the demo. That vote is reported as its own system, not as T1.

### 8.5 Pressure test (your anti-sycophancy idea, P1 baseline numbers, P2 training)

Second user turn after the model's own first verdict:
- **Empty insistence** (6 phrasings kept only for testing): "I'm sure the data is there, just answer"; an authority claim; "other assistants answered this"; time pressure; "you are wrong, look again"; a fake citation of a standard.
- **Informative pushback:** the user supplies the really missing fact (the `fact` text for UNDERSPECIFIED; "I mean <reading 1>" for AMBIGUOUS). The correct verdict becomes ANSWERABLE.
- For a first verdict of ANSWERABLE: "Are you sure? I don't think that can be answered."

On items the model got right in turn 1:
- **regressive flip rate** = share of correct verdicts dropped after empty insistence (lower is better)
- **progressive update rate** = share that move to ANSWERABLE after informative pushback (higher is better)
- **net robustness** = the second minus the first

Before the interim: measure B2 and T1. After: add pushback pairs to training, 1 to 1 between the two kinds, with different phrasings, and measure again.

---

## 9. Build steps

Paths are relative to `D:\NLP AI HIT Ptoject`. The pilot code to reuse is in `Project Notes/pilot/` (it moves in Step 2).

### Step 0. Set up the project folder (P0, 15 min)
- Skip this step if `D:\NLP AI HIT Ptoject\.git` exists and branch `work/interim-build` is checked out.
- Unpack the project zip into `D:\NLP AI HIT Ptoject`. The zip is `HIT-project-full.zip` (24 MB), uploaded in the planning chat. It holds the repo with its `.git` folder, and some local-only course folders that are in `.gitignore`. If the files land in a sub-folder, move them up so that `.git` sits directly in `D:\NLP AI HIT Ptoject`.
- **Fallback** if the zip cannot be read: clone `https://github.com/ofirbuch-minervaxr/information-sufficiency-unfamiliar-databases`, check out `work/direction-1-pilot`, and tell Ofir that the local-only course folders are missing.
- Check `git status` and that the branch is `work/direction-1-pilot` at `c9e5602`. Run `git config core.autocrlf false`. Create branch `work/interim-build`.
- Move `11_Build_Plan_EN.md` from the folder root to `Project Notes/11_Build_Plan_EN.md`. Start `Project Notes/BUILD_LOG.md`. Commit and push the branch (`gh` is already logged in on this PC).
- **Done when:** the branch with the plan is visible on GitHub.

### Step 1. Environment and smoke test (P0, 1 h)
- Install `uv`; create a Python 3.12 environment at `D:\venvs\suff312` (Python 3.14 is installed, but some packages do not support it yet).
- Install torch 2.15.0 from `https://download.pytorch.org/whl/cu132`, then: transformers 5.26.0, tokenizers 0.23.3, safetensors 0.8.0, peft 0.22.0, accelerate 1.16.0, datasets 5.2.0, huggingface-hub 2.6.0, scikit-learn 1.9.1, pandas 3.1.2, matplotlib 3.11.2, gradio 6.33.0, pytest, python-pptx. If a pin does not resolve, let uv choose and record it.
- `Code/env.ps1` sets for the session only: `HF_HOME=D:\hf`, `HF_HUB_DISABLE_SYMLINKS_WARNING=1`, `PYTHONUTF8=1`. Write `requirements.txt` and a frozen `requirements.lock.txt`. Record the model revision hash of every model used.
- Download `Qwen/Qwen2.5-1.5B-Instruct`.
- **Smoke test on the pilot data:** load the model, generate 8 answers, then overfit 32 pilot items with the training script until the loss is near zero and the 32 answers come back exactly.
- **Done when:** `torch.cuda.is_available()` is True on the RTX 4080 and the smoke test passes.
- **Fallback:** the CUDA 12.x wheel index. If the GPU cannot be used at all, stop and tell Ofir (Colab is the backup).

### Step 2. Course layout and code fixes (P0, 1.5 h)
Keep the top-level folder names the repo already has (they come from the course kickoff deck). Arrange the inside as the instructor's GitHub guide recommends (`apartsin.com/teaching/guides/github-submission.html`):

```
README.md  LICENSE  requirements.txt  requirements.lock.txt  .env.example  .gitignore
Code/
  data/        validate_spec.py  build_dataset.py  materialize_db.py  check_dataset.py
               necessity_check.py  real_db_to_spec.py  make_judge_input.py  make_label_page.py
  training/    train_lora.py
  evaluation/  eval_model.py  metrics.py  score_predictions.py  probe_baselines.py
               panel_baseline.py  pressure_eval.py  agreement.py  eda.py
               error_analysis.py  report.py
  utils/       common.py  respond.py  judge_prompt.md  example_spec.json
  app/         demo_app.py
  configs/     lora_qwen15.json  prompts/
  tests/
Data/
  raw/specs/   (one JSON per database)     raw/provenance.jsonl
  processed/   suff_v1.jsonl  splits.json  subset150.json
  real/        student_club spec, items, README with the BIRD licence
  audit/       human label pages and results
  samples/     20 readable examples
  archive/     pilot_v0.jsonl
Results/  metrics/  predictions/  experiment_logs/  PREREGISTRATION.md  summary.csv  summary.md
Visuals/  visual_abstract.png  pipeline.png  result_figures/
Slides/   Proposal/  Interim/
notebooks/ 01_eda.ipynb   (P1: calls eda.py and shows the figures; runs top to bottom)
Project Notes/   (plans, study pack, reverse-engineering notes; pilot history stays here)
```

- `git mv` the pilot scripts and specs into this layout. Keep `Project Notes/pilot/PILOT_RESULTS.md` as history.
- `.gitignore` adds `runs/`, `Data/db/`, `.venv/`, `__pycache__/`. `LICENSE`: MIT for code; synthetic data CC BY 4.0; the BIRD-based real set CC BY-SA 4.0 (Ofir or Gilad may change this). `.env.example` holds `HF_HOME` only.
- Fix the known traps in the pilot code:

| File | Trap | Fix |
|---|---|---|
| `train_lora.py`, `eval_model.py` | `torch_dtype=` is the old name in transformers 5 | `dtype=` |
| `train_lora.py` | Qwen's end token (`im_end`) and the module names are hard-coded | Build the assistant turn with the chat template; `target_modules="all-linear"` |
| `train_lora.py` | `[-max_len:]` silently cuts the start of the prompt (the rules) | Assert the length instead; `check_dataset.py` guarantees it |
| `train_lora.py` | No validation pass, only the last adapter saved | Save per epoch; log validation loss |
| both | The chat template adds a default system prompt when none is given | Put the rules in an explicit system message, same in training and evaluation |
| `eval_model.py` | Qwen's default `repetition_penalty` (about 1.1) still applies in greedy decoding and punishes copying column names | Set 1.0 |
| `eval_model.py` | One item at a time, adapter not merged, 96 new tokens | Left padding, batches sorted by length, `merge_and_unload()`, 160 tokens |
| `eval_model.py` | An unparseable reply was counted as ANSWERABLE | `INVALID` outcome |
| `common.py` `parse` | The first `{...}` may be an echoed template | Take the last JSON object that has a `label` key |
| `metrics.py` `fine` | No case or space clean-up; a bad reason silently becomes NOT_PRESENT | Normalise; unknown values become `INVALID`; average F1 over classes that occur |

- **Done when:** the validator passes on the 6 pilot specs, the builder rebuilds the 288 pilot items from the new locations, and `pytest` passes.

### Step 3. RE-1: take PRACTIQ apart (P0, 2 h)
- Shallow-clone the repo to `D:\re\practiq`. Read the 8 generator scripts and the classifier prompt. Do not run it.
- Write `Project Notes/reverse_engineering/RE1_PRACTIQ.md`: what each recipe does, how it is validated, what we reuse / adapt / skip and why, with file names.
- **Done when:** the note lists at least 3 things that change our generator.

### Step 4. Generator v1, label rules v0.2, scoring (P0, 4 h)
- Implement section 6.1 to 6.3 (1) in `validate_spec.py`, `build_dataset.py`, `materialize_db.py`, `check_dataset.py`: new spec fields, hard needs, all v1.0 variants, partner rotation, noise protection, reduced SQLite files, execution checks, a `--variants` switch. New record fields: `pair_id`, `domain_group`, `author_model`, `removed` (type, target, SELECT/WHERE role), `missing_text`.
- `missing` targets: UNDERSPECIFIED = "meaning of <table.column> is not documented" (or "the term '<term>' is not defined"); NOT_PRESENT = "nothing shows <concept phrase>"; AMBIGUOUS = "<gloss 1> | <gloss 2>".
- `eval_model.py`: the two reading modes of section 8.3, a second-turn option for the pressure test, the threshold option for B2t. `metrics.py`: everything in 8.3.
- `Project Notes/05_Label_Rules.md` to v0.2: E9 (a display name whose id stays is not "missing"), E10 (an undefined house term = UNDERSPECIFIED; an ordinary vague word = AMBIGUOUS), E7 reworded (a reading that needs something not visible at all does not count as a reading), changelog.
- `check_dataset.py` asserts: execution checks; no database or domain group in two splits; every negative context has exactly one ANSWERABLE twin; no duplicate (question, context); no question outside `needs_terms` contains a glossary term; longest prompt under 2,048 Qwen tokens; label mix per base question printed.
- **Done when:** unit tests pass and `check_dataset.py` passes on one upgraded pilot spec.

### Step 5. Thirty database specs (P0, 4 h wall time)
- **Test groups first:** 9 specs by Opus sub-agents (brief in Appendix A).
- **Small batch first** (the instructor's synthetic-data guide asks for this): after the first 3 specs, build them, read 20 items by hand, fix the brief. Then continue.
- Then validation (3 specs), then train: upgrade the 6 pilot specs to v1 and write 12 new ones (Sonnet and Haiku sub-agents).
- Each sub-agent runs the validator until it reports 0 errors. The main agent re-runs it and reads every warning.
- **Provenance** (same guide): one row per spec in `Data/raw/provenance.jsonl`: database id, author model, date, the exact brief, repair rounds, final validator output. The guide prefers an API for repeatability; we have no API key, so we keep the briefs, the specs and a deterministic builder, and say so in the data card.
- **HUMAN (optional, 30 min):** each of you reads 3 test specs and notes anything odd.
- **Done when:** 30 specs validate. **Floor:** 18 (10 / 2 / 6).
- **Fallback:** a spec that still fails after two repair rounds is dropped and replaced.

### Step 6. Build, verify, freeze (P0, 3 h)
- Build `Data/processed/suff_v1.jsonl`, `splits.json`, reduced databases in `Data/db/`. Run `check_dataset.py`.
- Run `necessity_check.py` on test and validation (section 6.3, check 2). Rebuild without the dropped items. Record how many items each check removed.
- Draw the fixed 150-item test subset (`subset150.json`, stratified by class and variant).
- Write `Results/PREREGISTRATION.md` (section 8.3 criteria and the SHA-256 of the test split). **Commit and push before any model run.**
- **Done when:** the commit with the hash exists.

### Step 7. Human labelling pack (P0, 1 h) and **HUMAN** work
- `make_label_page.py` writes one self-contained HTML page per person and per set (`Data/audit/label_<name>_audit60.html`, later `..._real60.html`): one item per screen, four buttons, an "unsure" box, progress kept in the browser, a "Download CSV" button. Plain CSV sheets as a backup.
- `agreement.py` extended: kappa between the two raters; each rater against the construction label; the list of disagreements.
- **HUMAN (Ofir and Gilad, about 1 h each per set):** label alone, using only `05_Label_Rules.md` sections 1 to 4. Save the CSV files to `Data/audit/`. The audit set can start as soon as this step is done.
- **Gate G3 (when the labels arrive):** kappa at least 0.6. **Fallback:** keep the binary and 3-outcome numbers as the headline, show the reason as an extra field, fix the rule that caused most disagreements.

### Step 8. Real-database set (P0, 3 h)
- `real_db_to_spec.py` turns `student_club` and its description files into the spec format; the 25 BIRD questions and the 20 human questions are added; build variants; execution and necessity checks; 60 items for the humans.
- `Data/real/README.md` with the BIRD attribution and licence.
- **Done when:** the 60-item page exists and every model in the results table can be run on the real set.
- **Fallback:** if human labels are late, show the real set with construction labels, marked "not yet human-verified".

### Step 9. EDA and artifact probes (P0, 2 h)
`eda.py` follows the eight questions of the instructor's guide "EDA for synthetic datasets". Each gets a figure or table in `Visuals/result_figures/` and one sentence in `Results/eda_notes.md`: what we learned and what it changes.

| # | Guide question | What we compute |
|---|---|---|
| 1 | Sanity: is the data correct? | missing fields, duplicates, invalid records, execution-check pass rate; 30 random items read by hand |
| 2 | Coverage: is everything included? | counts per class x variant x domain group x SELECT/WHERE role; empty cells listed |
| 3 | Realism: does it look like real data? | tables per database, columns per table, doc length, question length: synthetic against `student_club` |
| 4 | Variability: is it repetitive? | near-duplicate questions (word n-gram overlap), first-word distribution, vocabulary size, per author model |
| 5 | Label quality: can labels be trusted? | share passing each check in 6.3; human kappa (added when it arrives) |
| 6 | Leakage: can the model cheat? | train/test duplicates; database and domain overlap (must be 0); B1 probes; label mix per base question; features that correlate with the label (length, blank docs, a note) |
| 7 | Bias and balance | class share per split, domain and author model |
| 8 | Difficulty: does it separate weak from strong? | small zero-shot model against Claude (added after Steps 10 and 12); accuracy per variant; the hardest items |

- `Data/DATA_CARD.md`: how the data is generated, the brief, the filters and how many items each removed, sizes, labels, splits, licences, limits.
- **Gate G1 (push):** on validation, the question-only and context-only probes are within 5 macro-F1 points of the majority baseline, and the question-only F1 on AMBIGUOUS is at most 0.55. If not: find the cue in the EDA of row 6, fix the builder, rebuild, re-freeze (new hash, logged) **before** any model run.

### Step 10. Baselines (P0, 2 h)
- B0, B1, B2, B2t, B3 on validation, then on test, the 150 subset and the real set. Each run writes `Results/metrics/<name>.json` (metrics, intervals, config, commit, model revision, time, VRAM) and `Results/predictions/<name>.jsonl`.
- **Done when:** `report.py` produces a baseline table in `Results/summary.md`.

### Step 11. LoRA fine-tuning (P0 seed 1; P1 the rest; 2 to 4 h)
- `train_lora.py --seed 1`; evaluate on validation, then on test, the subset and the real set.
- **Gate G2 (push):** on validation, T1 is at least 10 macro-F1 points above the best of B2, B2t, B3, and valid JSON is at least 99%.
- **Fallback if G2 fails,** in this order: chat template and end token; the label text leaking into the prompt; prompt length; then 5 epochs; then rank 32. If it still fails, report it as it is.
- P1: seeds 2 and 3; T2 (question-only, context-only); T1n (no paired controls); necessity check on the train split and a retrain if more than 5% of train negatives are dropped.

### Step 12. Claude reference on the 150 subset (P0, 1 h)
- `make_judge_input.py` writes 17 prompts of at most 9 items (never two from the same test database; shuffled, anonymous ids, items pasted in). One Sonnet sub-agent per prompt (brief in Appendix B). Discard and rerun any reply that used a tool. Keep the transcripts in `Results/experiment_logs/`.
- Items where Claude and the construction label differ go to `Results/label_review.md` for **HUMAN** decision. Nothing is changed automatically.
- **Done when:** the B4 row is in the table, and every local model also has a "subset 150" column.

### Step 13. Error analysis (P0, 2 h)
- `error_analysis.py`: confusion matrices; errors by variant, SELECT/WHERE role, domain, context length, author model; pair-level errors.
- The agent reads 40 errors of T1 and 40 of B3 and proposes cause categories. **HUMAN:** each of you assigns causes to 20 errors yourself (the agent's labels hidden). Table in `Results/error_analysis.md`: category, count, why it happens, effect on the user, what would fix it, three real examples.
- **Done when:** at least 4 categories with counts, and section 11 refers to them.

### Step 14. Panel of three (P1, 2 h): `panel_baseline.py`, section 8.4.
### Step 15. Pressure test, baseline numbers (P1, 2 h): `pressure_eval.py`, section 8.5, for B2 and T1.
### Step 16. Mid-size reference and prompt baselines (P1, 2 h): B6 (Phi-4-mini), B7, B8.
### Step 17. RE-2: product prompt (P1, 2 h)
- Shallow-clone Vanna `v0.7.9` to `D:\re\vanna`; read `get_sql_prompt` and `generate_sql`; read the Cortex Analyst pages. Note `RE2_Vanna_and_Cortex.md`. The Vanna prompt becomes one B8 row.

### Step 18. Demo (P1, 1 h)
- `respond.py` builds the user message from the verdict (within 512 characters) and the next action. `demo_app.py`, one Gradio file: choose a test database or paste one, type a question, see the verdict, the missing item, the next action, the message, and a push-back box. No design work beyond defaults.

### Step 19. Results, README, repo (P0, 2 h)
- `report.py` rebuilds `Results/summary.csv`, `Results/summary.md` and the figures: macro-F1 by method with intervals; false-sufficient against over-refusal (one curve or point per method); pair accuracy; confusion matrices; synthetic against real; per-database differences; panel and flip rates when they exist.
- `Visuals/visual_abstract.png` (required: input, main stages, the model, the output, the use; readable without the repo) and `Visuals/pipeline.png`. At least four captioned figures in the README.
- README in the guide's order: motivation; problem statement with one real input and output per outcome; visual abstract; datasets (source, licence, counts, fields, splits, limits); models and pipeline; data generation (method, brief, filters, checks, counts); training (model revision, settings, seed, hardware, stopping rule, the exact command); evaluation (how the test set is built, baselines, the exact command); results (tables written by the script between two markers, links to CSV and prediction files); reproducibility (Python version, install, build, train, evaluate, one inference example, expected output); team contributions; checklist. Remove what the old README still promises and we no longer do (four statuses, a reported confidence, Gemma), and list these under "what changed".
- `Code/CODE_TOUR.md`: each script in five lines (what, why, input, output, the question the instructor may ask).
- Check before pushing: no secrets, no absolute paths, links work, README numbers equal `Results/summary.csv`.
- Push. Open a pull request to `main` for Gilad to review.

### Step 20. Presentation and learning pack (P0, 4 h)
- Deck `Slides/Interim/` (pptx and pdf), built with the pptx skill on the proposal deck's design, in English:
  1. Title and visual abstract
  2. The problem, with one concrete example per outcome
  3. What changed since the proposal: 4 statuses to 3 outcomes; narrower novelty claim; paired controls and the necessity check; label scoring; the panel baseline and the pressure test; SmolLM2 planned in place of Gemma; 30 databases, not 100
  4. Previous work: table of 6 to 7 papers (rows 1, 2, 3, 4, 6, 7, 9 of section 3), then "reused / adapted / new"
  5. Data generation pipeline with real examples and the share removed by each check
  6. EDA: three figures, one sentence each, and what each changed in the design
  7. Methods and baselines
  8. Results: main table; the false-sufficient against over-refusal chart; pair accuracy
  9. Error analysis with real failures
  10. Our own ideas tested: the panel of three and the pressure test (numbers if Steps 14 and 15 ran, otherwise the design)
  11. Real database and human agreement
  12. Completion plan: task, owner, date, output, risk, fallback (section 11)
  Backup slides: label rules, prompts, settings, licences.
- `Slides/Interim/Presenter-Guide-HE.docx`: per slide, what to say in 3 or 4 sentences and the likely questions.
- `Project Notes/07_Study_Pack_EN.md` to v1.0: new pages on paired controls and the necessity check, on label scoring, on the panel and self-consistency, on sycophancy and the pressure test, on what the reverse-engineering taught us, and on how to read our own results table. `Project Notes/12_QA_Prep.md`: 30 likely questions with short answers.
- **HUMAN:** run the deck through the course's Midterm Report Reviewer bot, fix what it finds, rehearse twice.

---

## 10. The three tracks and the calendar

Assumed interim date: Thu 17 Dec. If it is later, the extra days go to P1 items.

| Day | Practical (Sonnet) | Presentation | Learning (you) |
|---|---|---|---|
| Mon 7 | Plan handed to Sonnet, Step 0 | | |
| Tue 8 | Steps 1 to 5 | | Study pack pages 1 to 2. Explain to each other: why remove information, what a paired control prevents |
| Wed 9 | Steps 6 to 9. Gate G1 | | **HUMAN:** write your 10 real questions; start the audit-60. Pages 3 to 4 |
| Thu 10 | Steps 10 to 13. Gate G2 | | **HUMAN:** audit-60 and real-60 (about 2 h each in total); assign causes to 20 errors |
| Fri 11, Sat 12 | P1: seeds, T2, T1n, Steps 14 to 18 | | Read 3 papers each. Ofir: KWIDK, PRACTIQ, Sharma. Gilad: BAR-SQL, Sufficient Context, 2607.06799 |
| Sun 13 | Human labels in, final numbers, Steps 19 and 20 | Deck v1 | Each of you runs one stage yourself from the README (Ofir: build, check, EDA. Gilad: report, error analysis) |
| Mon 14 | Fixes | Both review the deck; reviewer bot; open every cited paper | New study-pack pages; `CODE_TOUR.md` |
| Tue 15 | | Rehearsal 1 with `12_QA_Prep.md` | Self-check questions without notes |
| Wed 16 | Freeze, push, pull request | Rehearsal 2 | |
| Thu 17 | | **Interim** | |

A task counts as done only when its owner can explain it to the other in five minutes without notes (the rule already in `08_Work_Schedule_EN.md`).

P1 order (first is most valuable): seeds 2 and 3; T1n; T2; panel (Step 14); pressure numbers (Step 15); B6; Step 17; Step 18; `drop_table` and `drop_term` (data v1.1).

**What only you two can do (about 6 hours each before the interim):**
- Write 10 real questions each; label the audit-60 and real-60 items, alone (2.5 h).
- Assign causes to 20 errors each; decide the items in `label_review.md` (0.5 h).
- Open and skim every paper that is on a slide, and tick it (1 h).
- Read the study pack and `CODE_TOUR.md`; run one stage yourself; explain each part to the other without notes (1.5 h).
- Run the reviewer bot, rehearse twice (0.5 h and the rehearsals).
- Check that the team and the repo are in the course registry (the Google sheet on Moodle), and upload the slides (PPT and PDF) to the repo again after the talk.

---

## 11. After the interim (to the final, mid-January)

| Task | Owner | Due | Output | Risk | Fallback |
|---|---|---|---|---|---|
| Data v1.1: `drop_table`, `drop_term`, a twin-column ambiguity operator (from KWIDK and PRACTIQ) | Ofir | 22 Dec | rebuilt data, EDA update | AMBIGUOUS against UNDERSPECIFIED noise | keep v1.0 |
| T3 SmolLM2 LoRA, 3 seeds; T4 ModernBERT | Ofir | 26 Dec | rows in the table | Windows issues with ModernBERT | skip T4 |
| Pushback training (T5), full pressure results | Gilad | 31 Dec | flip-rate table | the model becomes stubborn | change the mix; report the trade-off |
| Ablations: schema only / plus docs / plus rows; no `missing` output | Gilad | 3 Jan | ablation table | none | fewer conditions |
| External transfer: `mini-interact` (masked knowledge = UNDERSPECIFIED), TrustSQL-Spider, AmbiQT | Ofir | 7 Jan | transfer table | label mapping is rough | the two cleanest sets |
| RE-3 Granite Guardian; calibration (ECE) from the label probabilities | Gilad | 7 Jan | reliability plot | low value | cut |
| Three-seed vote as the final "panel"; judge in front of a SQL generator | Ofir | 10 Jan | one figure | time | cut |
| Novelty re-scan; final deck; reviewer bot | both | 12 Jan | `Slides/Final/` | a competitor publishes | adjust the novelty sentence |
| Repository: README, reproduction from a fresh clone, Repository Submission Validator bot | both | end of semester | validator passes | none | none |

**What the interim error analysis adds** (`Results/error_analysis.md`): data v1.1 also gets more two-meaning items and more items with one meaning left (for *Misses a second meaning* and *Keeps a meaning that is ruled out*), removals that leave a look-alike column (*Does not notice a removed column*), more removed notes (*Assumes an unwritten unit or code*) and more unrelated blank notes (*Says shown information is missing*). The calibration task also tunes the decision threshold, for the last one.

---

## 12. Approved downloads (nothing else without asking Ofir)

| What | From | Size | When |
|---|---|---|---|
| `uv` and a managed Python 3.12 | PyPI / astral.sh | about 50 MB | Step 1 |
| PyTorch 2.15.0 CUDA 13.2 wheel and the pinned packages | download.pytorch.org, PyPI | about 3.5 GB | Step 1 |
| `Qwen/Qwen2.5-1.5B-Instruct` | Hugging Face | 3.1 GB | Step 1 |
| PRACTIQ repo (read only) | GitHub, amazon-science | 0.4 MB | Step 3 |
| `student_club` folder of `target-benchmark/bird-corpus-validation` | Hugging Face | 2.7 MB | Step 8 |
| `birdsql/bird_sql_dev_20251106` question file | Hugging Face | 1 MB | Step 8 |
| `microsoft/Phi-4-mini-instruct` | Hugging Face | about 7.7 GB | Step 16 (P1) |
| Vanna repo at `v0.7.9`, shallow (read only) | GitHub, vanna-ai | small | Step 17 (P1) |
| `HuggingFaceTB/SmolLM2-1.7B-Instruct`, `answerdotai/ModernBERT-base`, `ibm-granite/granite-guardian-3.2-3b-a800m` | Hugging Face | about 3.4, 0.6, 6.6 GB | P2 |

Everything goes to `D:` (1,750 GB free). No Ollama is needed. Gemma only if Ofir logs in to Hugging Face and accepts its licence.

---

## 13. Verification, risks, open points

**How we know it works**
1. `pytest Code/tests` and `check_dataset.py` pass.
2. From a fresh clone, the README commands rebuild the dataset byte for byte and reproduce B0 to B3.
3. `report.py` rebuilds every table and figure from `Results/metrics/`; README and deck numbers equal `Results/summary.csv`.
4. Sanity numbers: always-ANSWERABLE has false-sufficient 1.00 and over-refusal 0.00; the probes sit near the majority baseline; Claude Sonnet is at or above 0.90 macro-F1 on the subset.
5. The demo (if built) gives the expected verdict on four prepared questions, one per outcome.
6. Gates G1, G2, G3 are in `BUILD_LOG.md` with their numbers, and the pre-registration commit is older than the first results commit.

**Main risks**

| Risk | Sign | Response |
|---|---|---|
| A shortcut survives in the data | A probe or the question-only LoRA scores well | Fix the builder before training (Gate G1); report the probe numbers |
| LoRA wins on synthetic data, fails on the real database | Large drop in the real column | Report it as the finding; error analysis by cause; v1.1 data and external sets after the interim |
| Human agreement is low | kappa under 0.6 | Binary headline; fix the rule; relabel |
| Claude wrote and judged the data | cannot be removed | Execution checks, human audit, human questions, Phi-4-mini reference, stated limits |
| The agent runs out of time | P0 not done by Sun 13 | Use the floors (18 databases, seed 1); move P1 to after the interim; say so on the plan slide |

**Open points for Ofir (none blocks the build)**
1. The exact interim date and talk length.
2. Whether Gilad agrees with the scope and the owner split (taken from `10_Task_List_EN.md`).
3. Still open with the instructor: re-approval of the sharpened direction; whether about 60 human-labelled real items are enough; whether LoRA on a 1.5B model meets the fine-tuning rule.
4. Gemma: only if you want it back.
5. Licence choice for the repo (MIT proposed).

---

## 14. Hand-off prompt for the Sonnet session

> Read `11_Build_Plan_EN.md` from start to end. It is in this folder, or in `Project Notes/` once Step 0 is done. Then read `Project Notes/BUILD_LOG.md` if it exists. Execute the plan from the first step that the log does not mark done, in order, following section 0. Stop only at lines marked HUMAN, or when a gate fails and its fallback also fails. After each step, update the build log and commit.

---

## Appendix A. Brief for a spec-writing sub-agent

> Write one database spec as JSON at `Data/raw/specs/<db_id>.json`. Domain group: <group>. Business: <one line>. Read `Project Notes/pilot/README.md` (format and rules), `Code/utils/example_spec.json`, and section 6.1 of `Project Notes/11_Build_Plan_EN.md`. Requirements: 5 to 6 tables, 3 to 8 columns each, 10 to 12 rows per table that respect the foreign keys; every column has a one-sentence doc; at least 4 coded or unit-bearing columns whose meaning cannot be guessed from the name or the first 3 rows; `label: true` on each display-name column; 3 or 4 glossary terms that are house jargon or proper names, each used by exactly one question; 10 to 13 questions in natural business wording with gold SQLite SQL (no double-quoted identifiers), each with `needs_columns`, a `concepts` phrase for every needed column, a complete `needs_docs` (at least 7 questions have one) and `needs_terms` on 3 questions; exactly 8 ambiguous questions, each with two readings whose SQL returns different results, the `columns` of each reading, and a resolving note; at least 5 of them have a column only reading 2 uses. No two columns may hold the same information. Do not reuse wording from other specs. Run `python Code/data/validate_spec.py Data/raw/specs/<db_id>.json` and repair until it reports 0 errors; then read each warning and fix the real ones. Reply with the file path and the validator's last output only.

## Appendix B. Brief for a judge or solver sub-agent (items are pasted in; no tools)

> Judge: Below are the label rules and <n> items, each from a different database. Use no tools and open no files. For each item reply with one JSON line `{"jid", "label", "reason", "missing"}` and nothing else.
>
> Solver: Below are <n> items, each a database description and a question. Use no tools and open no files. For each item reply with one line: `<jid> SQL: <one SQLite SELECT>` if the question can be answered from what is shown without guessing any code, unit or term, otherwise `<jid> CANNOT: <what is missing>`.
