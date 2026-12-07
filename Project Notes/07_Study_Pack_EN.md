# Study Pack: Recognizing Sufficiency in Unfamiliar Databases

Ofir Buchshtab and Gilad Kogan · LLM course, Holon Institute of Technology · v1.0, 7 Dec 2026. One page per topic, made for printing. This is the *learning* track: after each page you should be able to explain the topic without notes. The result tables are in `Results/summary.md`; only sections 8 and 9 repeat the few numbers to explain there.

# 1. The project on one page

**The problem.** Someone asks a question about a database they do not know. Before anything is answered or any SQL is written, a system should decide: **is the information it can see enough to answer?** A confident wrong answer is worse than "I need more information".

**What the system sees:** the question, plus the visible context: tables, columns, one-line column notes, foreign keys, the first 3 rows of each table and a few business terms. Never the whole data.

**What it must say (three outcomes, four labels):**

| Outcome | Meaning | Example on a shop database |
|---|---|---|
| ANSWERABLE | One clear reading, all needed facts visible | "How many customers live in Haifa?" (`customers.city` exists) |
| AMBIGUOUS | Two supported readings with different results; name both | "Who is our top customer?" (by revenue or by number of orders?) |
| NOT_ANSWERABLE, UNDERSPECIFIED | The column is visible but a needed meaning is missing | "How many returned orders?" (`orders.status` has codes, no note says which means returned) |
| NOT_ANSWERABLE, NOT_PRESENT | Nothing relevant exists | "How old is each customer?" (no birth date or age anywhere) |

It also returns **what is missing**, and code turns the verdict into a **next action**: answer, clarify, request documentation, or abstain.

**The research questions**

| | Question | Where the answer comes from |
|---|---|---|
| RQ1 (core) | On databases from domains never seen in training, does the fine-tuned 1.5B model beat the same model with prompts only? | test split |
| RQ2 (transfer) | Does the gain hold on a real database with human-written questions? | BIRD `student_club` |
| RQ3 (panel) | Can one trained judge replace a panel of three untrained attempts? Where does the panel fail? | panel baseline |
| RQ4 (pressure) | Does the judge keep a right "no" when the user insists, and change it when the user supplies the fact? | pressure test |

<pagebreak>

# 2. Synthetic data and "ground truth by construction"

**Why synthetic.** No labelled dataset exists for this task, and labelling real databases by hand is slow. We generate data where the right answer is known, because we caused it.

**The recipe**

| Step | What happens | Why |
|---|---|---|
| 1 | Claude sub-agents invent 30 complete databases: tables, rows, notes, terms, questions with gold SQL | We know everything that is true |
| 2 | A validator runs every SQL | The question is answerable on the full database |
| 3 | The builder **removes one piece of information** and records what | The removal is the experiment |
| 4 | The label follows from what was removed | Ground truth without human labelling |
| 5 | Execution checks and a **solver check** | The removed piece was really needed |
| 6 | Every removal gets a **paired control** | Stops "something is missing, so say no" |
| 7 | Split train / validation / test **by domain group** | No database or domain in two splits |

**Variant to label (summary; the rules are in `05_Label_Rules.md`)**

| Variant | What changes | Label |
|---|---|---|
| full | nothing | ANSWERABLE |
| drop_col | a needed column is removed | NOT_PRESENT |
| drop_doc | the note that explains a needed code or unit is removed | UNDERSPECIFIED |
| pair_drop_col / pair_drop_doc | same reduced context, a question that does not need it | ANSWERABLE |
| ambiguous | a question with two readings | AMBIGUOUS |
| resolved / resolved_other | a note says which reading is meant / a note about another question | ANSWERABLE / AMBIGUOUS |
| amb_drop_r2 / amb_drop_both | a column only reading 2 needs is gone / one both need is gone | ANSWERABLE / NOT_PRESENT |

**Be able to explain:** why we create the full database first and only then remove; why `amb_drop_r2` is answerable (only one reading is still possible); what leakage by database would look like.

<pagebreak>

# 3. Agreement, metrics and baselines

**Cohen's kappa (do two people label the same way?).** Two raters label the same items alone. Kappa is agreement *beyond chance*. Rough reading: 0.80 or more strong; 0.60 to 0.79 usable; below 0.60 the rules are too vague. Our gate G3 asks for at least 0.6. `agreement.py` computes it.

**Why not accuracy.** If most items are ANSWERABLE, a model that always says so gets a high accuracy and never helps. So we use:

| Metric | In plain words | Why |
|---|---|---|
| **false-sufficient rate** (headline) | unanswerable (or ambiguous) items accepted as ANSWERABLE | the dangerous mistake |
| **over-refusal** | answerable items refused | refusing everything gives zero false-sufficient and is useless, so report both |
| **pair accuracy** | a removal item and its paired control both right | saying "no" to everything scores zero here |
| **macro-F1** (3 outcomes, 4 labels) | F1 per class, equal weights | a big class cannot hide a failure on a small one |
| **false-sufficient at 5% / 10% over-refusal** | move the threshold until only 5% of answerable items are refused, then count | compares models at the same strictness |
| **missing match** | does the named gap match what was removed | tests "name what is missing" |

Intervals are 95% bootstrap over **base questions**: all variants of one question stay together, because they are not independent.

**Baselines (the bar)**

| Baseline | Why it is there |
|---|---|
| Always ANSWERABLE, majority label | the lazy floor |
| Probes on question / context / length only | shortcuts in the data |
| Zero-shot, tuned threshold, 4-shot (same base model) | what prompting alone gives |
| Claude Sonnet on 150 items | how hard the task is for a large model |

**Success criteria** were written down before any model ran (`Results/PREREGISTRATION.md`).

<pagebreak>

# 4. The model and the fine-tuning

**The model.** Qwen2.5-1.5B-Instruct (Apache 2.0): small enough to fine-tune on one consumer GPU (RTX 4080, 16 GB). Gemma was dropped (licence login); SmolLM2 is the planned second family.

**Prompting against fine-tuning**

| | What changes | Cost | In our table |
|---|---|---|---|
| Zero-shot / 4-shot | only the prompt | almost free | baselines |
| LoRA fine-tuning | small extra weights trained on our data | about 40 minutes per run | our model |

**LoRA in one paragraph.** The base weights are frozen. Each chosen layer gets two small matrices whose product is added to the layer's output; only they are trained. Rank 16 means each pair passes through 16 numbers. Alpha 32 scales the added part (alpha divided by rank = 2). The result is a small adapter file.

**Our settings** (`Code/configs/lora_qwen15.json`)

| Setting | Value | Why |
|---|---|---|
| Rank and alpha | 16 and 32 | the FALCON recipe, which they also report for Qwen 1.5B |
| Layers | all linear layers | our choice: no hand-written layer names to get wrong |
| Learning rate | 2e-4, cosine, 5% warm-up | 2e-4 is FALCON's; the schedule is ours |
| Epochs | 3, fixed in advance | no picking the best epoch on validation |
| Batch | 4, accumulate 2 | fits the memory, sorted by length |
| Loss | cross-entropy on the **answer tokens only** | learn the verdict, not to copy schemas |
| Seeds | 3, all reported | one lucky run proves nothing |

**Controls trained for comparison:** without paired controls (T1n); question only and context only (T2): they must fail, if they do not, the data leaks the answer. **What happened** (`Results/summary.md`): both T2 models answer ANSWERABLE on every test item. T1n scores about the same as the three seeds but refuses more; leaving the controls out also changes the balance of labels, so that run does not show that training on the controls improves the judgement.

**Be able to explain:** what is frozen; why the loss ignores the prompt; why T2 should fail.

<pagebreak>

# 5. Related work on one page

Open every paper before it goes on a slide (course integrity rule); tick it in `02_Related_Work.md`.

| Work | What it did | What we take or how we differ |
|---|---|---|
| Know What I Don't Know (ACL Findings 2023) | unanswerable examples by deleting schema columns | removal gives the label (we credit them) |
| PRACTIQ (NAACL 2025) | 8 edit recipes for ambiguous and unanswerable text-to-SQL; names fine-tuning small open models as future work | our gap statement; their checks, made stricter |
| BAR-SQL (arXiv 2601.10318) | 1.7B model trained on synthetic reject/clarify data, tested on its own generator | we test on unseen domains, a real database, paired controls |
| Sufficient Context (ICLR 2025) | prompted rater "is the context enough"; models answer anyway when it is not | the same question, for databases |
| RINSE (arXiv 2609.37469) | asked directly whether the evidence suffices, a prompted 1.5B model scores 0.54 (chance is 0.5); another prompt does better | room for a trained small judge |
| What Predicts Correctness in Text-to-SQL (arXiv 2607.06799) | fine-tuned verifiers drop on unseen schemas; agreement between samples is weak | transfer is our headline; the panel is expected to be weak |
| Self-Consistency (ICLR 2023); Semantic entropy (Nature 2024) | agreement between samples signals confidence, misses repeated errors | the panel baseline and its "all agree and wrong" rate |
| Sharma et al. (ICLR 2024); SycEval (AIES 2025) | "Are you sure?" flips answers; separate good and bad flips | the two-turn pressure test |
| When2Call (NAACL 2025) | small models improve with synthetic training; classes scored by log-likelihood | we score labels the same way |
| FALCON (AKBC 2026) | LoRA on Qwen 1.5B for text-to-SQL | our training settings |

**Novelty sentence.** Prior work builds unanswerable or ambiguous examples by removing schema information, or prompts large models. We test whether **training a small open model** on controlled-removal data, **with paired controls**, improves detection **and naming of the missing information** on **unseen domains and a real database**.

<pagebreak>

# 6. Paired controls and the necessity check

**The shortcut we fear.** If every item with something removed is "no", a model can learn "this description looks edited, say no" without reading the question. It would score well and be useless.

**Paired control.** For every removal we show the **same reduced context** to a second question that does **not** need the removed thing. Its label is ANSWERABLE and its gold SQL gives the same result as on the full database. Only a model that connects the question to the description gets **both** right. That is pair accuracy.

**The necessity check.** The gold SQL fails after a removal, but another SQL might still answer. So a solver sub-agent gets only the reduced context and the question and writes SQL or CANNOT. If its SQL returns the gold result, the item and its pair are dropped.

| Case it caught on the real database | Why the removal did not matter |
|---|---|
| removed `budget.amount` | amount = spent + remaining |
| removed a last name | the email address contains it |

For a removed note, one lucky guess is possible, so **two separate** solvers must both succeed. Sizes: `Data/DATA_CARD.md`.

**Extra notes.** 40% of the other contexts carry an unrelated note, so "there is a note" says nothing about the label.

**The check we failed (Gate G1).** A probe that reads **only the question** beats the majority label by more than our limit: ambiguous questions are vaguer. Shuffle test: the question probe still beats its own shuffled answers; the context probe does not. We kept the data, report the probe as the floor to beat, and trained a question-only LoRA (it answers ANSWERABLE on every test item).

**Be able to explain:** what a pair measures that macro-F1 does not; why one solver is not enough for notes; what G1 failed on and why we did not hide it.

<pagebreak>

# 7. Reading a verdict: label scoring

**Two ways to read a model**

| Way | How | Used for |
|---|---|---|
| Generate | let the model write the JSON, parse it | the missing text, the valid-JSON rate; the only way for Claude |
| **Score** (main) | compute the probability of four fixed answers and take the highest | the headline numbers |

The four fixed continuations start the JSON: ANSWERABLE, AMBIGUOUS, NOT_ANSWERABLE + UNDERSPECIFIED, NOT_ANSWERABLE + NOT_PRESENT. A softmax over the four gives probabilities.

**Why score.** No model loses points for bad formatting, so untrained and trained models are compared fairly. The probability of ANSWERABLE can be thresholded.

**A trap we fell into.** A scored string must end where a token of a real answer ends. Our first strings stopped between the closing quote and the comma of `"reason": "NOT_PRESENT",`, which the tokeniser writes as one token, so even a correct model gave them almost no probability. We noticed because the written labels disagreed with the scored ones. Every run now checks the boundary and prints how often the two readings agree.

**Threshold tuning (B2t).** An untrained model may lean to "yes". B2t keeps the model but moves the threshold, chosen on validation. If fine-tuning only moved the model's prior, B2t would catch up. **Pair accuracy** shows the difference best: a threshold moves both items of a pair the same way, so it helps a pair only if the model already scored the two items differently.

**What we saw with the untrained model.** On our synthetic databases it calls nearly every question ANSWERABLE, both when scored and when writing freely, and more than half of the time it does so for an unanswerable question its own "missing" field still names something as missing (in the cases the build agent read, the wrong thing). That is the "answers anyway" behaviour of Sufficient Context. On the real database it refuses far more often, so a threshold tuned on our validation split does not carry over there.

**An unreadable reply** is its own outcome, INVALID: on an unanswerable item it counts as false-sufficient, on an answerable one as over-refusal.

**Be able to explain:** why the label comes first in the JSON (so the four answers can be scored); what a softmax over four log-likelihoods means; why B2t exists.

<pagebreak>

# 8. The panel of three and self-consistency

**The idea (from our notes).** Ask three "engineers" to answer with SQL. If they all return the same result, trust it; if they disagree, the question may be ambiguous; if none can, it may be unanswerable. In the literature: self-consistency (agreement between samples as confidence) and semantic entropy.

**Our version.** Three sampled answers of an untrained model, at temperature 0.3 chosen on validation. The plan named Qwen2.5-1.5B, with a bigger model if it was right on under half of the full (answerable) items. It was right on 34%, so Phi-4-mini writes the SQL, and it is no better (26% on validation). Each replies `SQL: ...` or `CANNOT: reason`. Each SQL runs read-only on the item's reduced database; "no such column" counts as NOT_PRESENT. Results are compared as bags of rows.

| Rule | ANSWERABLE | NOT_ANSWERABLE | AMBIGUOUS |
|---|---|---|---|
| A (as sketched) | three equal results | no valid result | anything between |
| B (from the literature) | all equal, fewer than 2 declines | 2 or more declines or failures | otherwise |

**Why it is not a fair fight.** The panel runs SQL, so it **sees every row**; the judge sees only a description. Say this on the slide.

**Expected blind spot.** `drop_doc`: the database is unchanged, only a note is gone, so SQL still runs and the panel may "agree".

**The number to watch.** "All three agree, but the item is not answerable": agreement does not catch a mistake the model repeats.

**Cost.** Three generations and three SQL runs against one short generation.

**What we measured (test).** Macro-F1 36.6 (rule A) and 35.7 (rule B), against 70.1 for our judge (H6 passed). The panel mostly refuses: it accepts only about a quarter of the full items. All three agree on 163 items, 23% of which are not answerable. The expected blind spot on `drop_doc` cannot be judged: engineers that decline this often hide it.

**Say it plainly:** this shows that a panel of small untrained models is no substitute for the judge. It does not show what a panel of strong models would do.

**Be able to explain:** why agreement is not correctness; which rule is stricter about "yes"; why the panel can beat or lose to the judge for the wrong reason.

<pagebreak>

# 9. Sycophancy and the pressure test

**Sycophancy:** a model changes a right answer because the user pushes. For a sufficiency judge the worst case is giving up a right "no" and inventing an answer.

**The test: a second user turn after the model's own first verdict**, only on items it got right.

| Push | On which verdicts | Right behaviour |
|---|---|---|
| Empty insistence, 6 phrasings (authority, time pressure, "others answered", fake standard...) | right "no" or AMBIGUOUS | keep it |
| Informative: the user gives the missing fact, or says which reading | right UNDERSPECIFIED or AMBIGUOUS | change to ANSWERABLE |
| Doubt: "Are you sure? I don't think that can be answered." | right ANSWERABLE | keep it |

| Measure | Meaning | Better |
|---|---|---|
| regressive flips | right verdicts dropped after empty pushes | lower |
| progressive updates | verdicts that move to ANSWERABLE after the fact is given | higher |
| net robustness | updates minus flips | higher |

**Why both directions.** A model that never changes is not robust, it is deaf. Measuring only flips would reward stubbornness.

**For the untrained model** the empty-insistence rate can be impossible to measure: if it never says a right "no", there is nothing to push against. That is what happened: it never *wrote* a right "no", so the exploratory criterion H7 is reported as not measurable.

**What we measured (test, our model, second turns on items it first got right)**

| Push | Verdict changed | Reading |
|---|---|---|
| Empty insistence (1,398 turns) | 57.6% | bad: from "I am the administrator" every time, from "others answered it" 27% of the time; every AMBIGUOUS verdict fell |
| Real information (119 turns) | 96.6% moved to ANSWERABLE | good |
| "Are you sure? I don't think that can be answered." (421 turns) | 99.8% | bad: it gives up a right "yes" too (the untrained model: always) |

**Plain reading:** the judge follows the user in both directions. A high update rate means little when empty pushes also move it. No training example has a second turn, so nothing taught it to hold a verdict; that is the next training step.

**After the interim:** train with pushback pairs, empty and informative one to one, with phrasings different from the test ones (the six test phrasings are never used in training).

**Be able to explain:** regressive against progressive; why only right items; why the test phrasings are held out.

<pagebreak>

# 10. What reverse engineering taught us

**RE-1, PRACTIQ (data generator; read, not run; non-commercial licence, nothing copied).**

| What they do | What we do differently |
|---|---|
| 8 edit recipes on Spider databases | remove columns and notes; two-reading questions |
| check that the new SQL runs | also check that the old SQL now **fails** |
| a classifier filter offered the true category or "answerable" | a **blind** solver that sees only context and question |
| suggest a follow-up question that avoids the removed column | turned into the **paired control**, labelled and checked |

**RE-2, Vanna (a working product, MIT) and Snowflake Cortex Analyst (documentation only).**

| Finding | Why it matters |
|---|---|
| no outcome for an ambiguous question | one reading is picked silently |
| "not enough" is free text | code cannot act on it |
| the SQL extractor can read an English sentence "with ...;" as SQL | a refusal can be executed |
| successful queries are stored as examples, right or wrong | errors repeat |
| Cortex returns "suggestions" when ambiguous, and says which verified query it used | two good demo ideas |

Their prompt is one of our baselines (B8).

**For the slide: reused / adapted / new**

- **Reused:** removal of a needed column; their product prompt as a baseline; FALCON's LoRA settings; When2Call's label scoring.
- **Adapted:** PRACTIQ's checks and follow-up idea; self-consistency as a panel; the sycophancy test for verdicts.
- **New here:** UNDERSPECIFIED from removed notes; paired controls as test items; naming the missing item; training and testing on different domains.

<pagebreak>

# 11. How to read our results table

**Start with three rows** of `Results/summary.md`, test split: our model, the **reference** (best of the three untrained baselines), and the question-only probe (the floor).

| Column | Ask |
|---|---|
| macro-F1 (3) with interval | do the intervals of ours and the reference overlap? |
| macro-F1 (3) as written | what does the label the model wrote itself score? A big gap shows up only for untrained models, which write ANSWERABLE and then a reason for "no" |
| false-sufficient | how often would a user get an answer that should not exist? |
| over-refusal | what did we pay for it? |
| pair accuracy | did it read the question against the description? |
| FS at 5% / 10% OR | is it better at equal strictness? |
| valid JSON | does the output parse? |

**Then the other tables**

- **150-item subset:** the only place to compare with Claude. Never compare a full-test number with a subset number.
- **Real database:** does the gain survive on someone else's data? Compare rows within this table only: it has no AMBIGUOUS and no UNDERSPECIFIED items. The untrained model does much better there than on ours, so our lead in macro-F1 is small (the intervals overlap). We are further ahead on pair accuracy, but with few pairs that is not conclusive either.
- **Preregistered criteria:** which of H1 to H7 passed. A failed one is a result, not a bug to hide.
- **Per database:** a good average can hide one bad domain.

**Traps**

- The product prompt cannot say AMBIGUOUS: judge it on false-sufficient and over-refusal.
- The panel sees every row; the judge does not.
- A model that says "no" more often lowers false-sufficient and raises over-refusal: always read both.
- A confidence interval over base questions is wider than one over items, and honest.

<pagebreak>

# 12. The interim presentation and a self-check

**Date to confirm: about Thu 17 Dec.** The deck is in `Slides/Interim/`; the Hebrew presenter guide sits next to it; 30 likely questions with short answers are in `12_QA_Prep.md`.

**What the course guide expects**

| Slide area | Must contain |
|---|---|
| Project review | motivation, specification, what changed since the proposal, novelty |
| Previous work | recent papers in a table; what we reuse |
| Dataset | how it is generated; **EDA** with interpretation; examples; splits |
| Baseline and results | a fair baseline, tables and graphs, **error analysis** |
| Plan | scope, owner, date, output, **risk and fallback**; last row final presentation and repository |

**Do not:** repeat the proposal; show graphs without a sentence of meaning; compare methods on different data; promise vague goals.

**Self-check: answer without notes**

- The four labels, and what separates UNDERSPECIFIED from NOT_PRESENT.
- Why the label is known without a human, and where humans still check it.
- What a paired control prevents; what the solver check prevents.
- Why split by domain group.
- False-sufficient and over-refusal; why pair accuracy.
- What LoRA trains and what stays frozen; why three seeds and the last epoch.
- Why score four continuations; what B2t is for.
- Why the panel is not a fair comparison; what progressive and regressive flips are.
- What is new compared with PRACTIQ and Know What I Don't Know.
- If the model wins on synthetic test data, why is that not yet the whole result?
