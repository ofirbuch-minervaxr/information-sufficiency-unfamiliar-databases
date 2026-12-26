# Recognizing Sufficiency in Unfamiliar Databases

Course project (LLMs and generative AI), Gilad Kogan and Ofir Buchshtab.

A small language model reads the description of a database it has never seen and says whether a question can be answered
from it: **yes**, **which of two readings do you mean**, or **no, and this is what is missing**.

**Research question:** can synthetic training data built by controlled removal teach a small model to tell whether the
available information is enough to answer a question about an unfamiliar database?

## Since the interim: the closest answer, and up to two more

The interim model says whether a question can be answered. The new system answers it: it shows **the closest answer, up to
two more that are probably close, and a mark when the question can mean more than one thing**. An existing model and a version
of it that we trained write queries, the database runs them, equal results become one answer, and five judges of five makers
vote, each alone.

![Visual abstract: a question goes through five steps: write queries, run them, merge equal answers, five judges vote, show the closest answer and up to two more](Visuals/visual_abstract_final.png)

<!-- BEGIN closest -->
A real test question (`motor_insurance:a05:ambiguous`): **“Which agent brings in the most business?”**

| Existing model | New system |
|---|---|
| **Hila Dor, 15800.0** The name of the agent with the highest total annual premium from all policies they sold. | ⚠ This question can mean more than one thing.<br>1. **Hila Dor** The name of the agent with the highest total annual premium.<br>2. **Sivan Bar** The name of the agent who has sold the most policies. |

| 253 test questions on 9 databases that we never trained on | Existing model, one answer | Existing model, up to three answers | New system |
|---|---|---|---|
| The first answer is right | 74.3% | 76.3% | 88.5% |
| What the user meant is among the answers | 64.4% | 71.5% | 85.0% |
| Both meanings are shown (72 questions with two) | 0.0% | 25.0% | 43.1% |
| Marked “this can mean more than one thing” | never | never | 44 of 72, and 4 of the other 181 by mistake |

- First answers against the existing model: 44 fixed, 8 broken (95% interval of the difference +8.0 to +20.7 points; +6.7 to +22.4 when whole databases are drawn instead of questions). More right answers in 7 of 9 databases, as many in 1.
- Up to three answers against up to three: the difference in “what the user meant is among the answers” is +9.2 to +18.3 points (95% interval). The new system is ahead in 9 of 9 databases.
- The existing model is Qwen2.5-Coder-7B with a usual prompt. The interim had no model that answers the user, so it is a stand-in. For up to three answers it is asked for up to three different meanings, with the notes of the database beside the question: of all the ways that we tried, this one did best on our development questions.
- An answer is right when it returns the same rows as the right query, on the database and on at least 8 of 10 larger copies of it.
- Where the gain comes from: the same existing model after our training, alone, is right first in 86.2% and shows what the user meant in 74.9%. The whole system: 88.5% (10 fixed, 4 broken, -0.4 to +5.4 points) and 85.0% (+7.3 to +13.3 points).
- What still goes wrong: 29 first answers. In 15 of them no model wrote the right query, in 8 a right answer is shown second or third, and in 6 a right query was written but lost when equal answers were joined: a wrong one that came before it gave the same rows on the small real database. In 41 questions with two meanings the user does not see both; in 41 of these no model wrote the second one.
- Reading or habit? In our data the note that settles a question points to the first of its two meanings. With a note for the other meaning (72 questions) the first answer is right in 36.1% (usual note: 62.5%) with the existing model and in 72.2% (usual note: 86.1%) with the new system.
- On 349 questions that people wrote about 5 real databases (BIRD) the first answer is right in 50.4% with the existing model and 53.9% with the new system (22 fixed, 10 broken, 95% interval of the difference +0.3 to +6.6 points; +1.8 to +6.2 when whole databases are drawn). The right answer is among the answers shown in 50.4% with one answer, 54.2% with up to three, and 57.6% with the new system (new minus one answer: +4.0 to +10.3 points; new minus up to three: -0.6 to +7.2).
- Each set by itself, existing model to new system: `student_club` (153 questions) 74.5% to 75.8% first right, 77.1% (up to three) to 81.0% shown; `real_test` (196 questions) 31.6% to 36.7% first right, 36.2% (up to three) to 39.3% shown.
- On these questions the model that we trained is weaker than before the training when it works alone: 47.3%. It learned only from questions and small databases that we made.
- We tried to repair that, and it failed: the same model was trained once more, with 1,025 more questions that people wrote about 43 other databases. On 120 real questions the whole system was then right on 87, before on 90. By the rule that was written before, the new model was left out.
- What the five judges add to the first answer: on our test questions 87.4% to 88.5% (6 fixed, 3 broken, 95% interval -1.2 to +3.6 points); on the questions that people wrote 51.9% to 53.9% (13 fixed, 6 broken, 95% interval -0.3 to +4.3 points); with a note for the other meaning 56.9% to 72.2% (13 fixed, 2 broken, 95% interval +5.6 to +26.4 points).
- The mark against one person, on 39 older questions: the same decision on 67%, kappa 0.03 (95% interval -0.25 to +0.36). That is too few questions to say how well they agree.
- Two people have not judged the questions yet, so there is no kappa between people for this system.
<!-- END closest -->

![Existing model against new system, by kind of question](Visuals/result_figures/top3_main.png)

- **Try it:** open [Results/top3/demo.html](Results/top3/demo.html) in a browser (stored answers, nothing to install).
- **How it works, and the commands:** [Code/top3/README.md](Code/top3/README.md).
- **How it was developed,** with the rounds that failed: [Results/top3/DEVELOPMENT.md](Results/top3/DEVELOPMENT.md). What was fixed
  before the test ran: [Results/top3/PLAN.md](Results/top3/PLAN.md).
- **Slides:** [six minutes](Slides/Final/closest-answer-short.pdf), [twelve minutes and the backup slides](Slides/Final/closest-answer.pdf).

The rest of this file describes the interim: the data, the first model and its results.

## 1. Motivation

Organizations depend on databases that are poorly documented, often after the people who built them have left. Language
models that write SQL will usually answer even when the needed column does not exist or its meaning is written nowhere.
A wrong number that looks right is worse than "I cannot tell". Analysts, new employees and anyone who asks a database
a question in plain language would benefit from a check that runs first.

Existing tools mostly try to produce SQL. In the product prompt we studied there is no outcome for "your question has two
readings", and a refusal is free text that code cannot act on
([notes](Project%20Notes/reverse_engineering/RE2_Vanna_and_Cortex.md)).

## 2. Problem statement

- **Input:** what is known about a database (tables, columns, one-line column notes, foreign keys, the first 3 rows of
  each table, business terms) and one business question.
- **Output:** one JSON object with a label, a reason and the missing thing.

| Label | Reason | Meaning | Next action |
|---|---|---|---|
| ANSWERABLE | | everything needed is shown | answer |
| AMBIGUOUS | | the question has two readings that give different results | ask which one |
| NOT_ANSWERABLE | UNDERSPECIFIED | the data may be there, but a needed meaning (code, unit, term) is not documented | ask for the documentation |
| NOT_ANSWERABLE | NOT_PRESENT | the database does not hold what is needed | say no |

- **Constraints:** the database is new to the model; the model sees the description only, never the whole data; it runs
  locally on one consumer GPU.
- The exact rules are in [05_Label_Rules.md](Project%20Notes/05_Label_Rules.md).

### One real input and output per outcome

<!-- BEGIN examples -->
Database `parcel_courier` of the test split. The input is the description and the question; the output is one JSON object.

**ANSWERABLE**: everything the question needs is shown.

> Count the parcels heavier than 10 pounds.

```json
{"label": "ANSWERABLE", "reason": null, "missing": ""}
```

<details><summary>The description for this item (parcel_courier:q05:full)</summary>

```text
Database: parcel_courier (parcel courier network)
Table depots: One row per sorting depot in the network.
  - depot_id INTEGER (primary key): Unique depot identifier.
  - depot_name TEXT
  - city TEXT: City where the depot stands.
  - sort_capacity INTEGER
Table drivers: One row per courier driver.
  - driver_id INTEGER (primary key): Unique driver identifier.
  - driver_name TEXT: Full name of the driver.
  - depot_id INTEGER: Home depot the driver works from.
  - vehicle_type INTEGER: Vehicle code: 1 = cargo bike, 2 = van, 3 = box truck.
  - hired_on TEXT: Hiring date in YYYY-MM-DD format.
Table customers: One row per sender with a courier account.
  - customer_id INTEGER (primary key)
  - customer_name TEXT
  - account_tier INTEGER: Account code: 1 = pay-as-you-go, 2 = business contract, 3 = enterprise.
  - city TEXT
Table parcels: One row per parcel booked for delivery.
  - parcel_id INTEGER (primary key): Unique parcel identifier.
  - customer_id INTEGER
  - depot_id INTEGER: Depot where the parcel was first sorted.
  - service_level INTEGER
  - weight REAL: Parcel weight in pounds.
  - declared_value REAL: Value declared by the sender, in euros.
  - booked_on TEXT
Table delivery_attempts: One row per doorstep delivery attempt by a driver.
  - attempt_id INTEGER (primary key)
  - parcel_id INTEGER: Parcel the driver tried to deliver.
  - driver_id INTEGER: Driver who made the attempt.
  - attempted_on TEXT
  - outcome INTEGER: Result code: 1 = delivered, 2 = nobody home, 3 = refused, 4 = address not found.
Foreign keys: drivers.depot_id -> depots.depot_id, parcels.customer_id -> customers.customer_id, parcels.depot_id -> depots.depot_id, delivery_attempts.parcel_id -> parcels.parcel_id, delivery_attempts.driver_id -> drivers.driver_id
Sample rows (first 3 per table):
  depots(depot_id, depot_name, city, sort_capacity): (1, 'North Gate', 'Haifa', 900); (2, 'Bayside', 'Ashdod', 650); (3, 'Central Yard', 'Tel Aviv', 1200)
  drivers(driver_id, driver_name, depot_id, vehicle_type, hired_on): (1, 'Avi Cohen', 1, 2, '2019-03-10'); (2, 'Rina Levi', 3, 1, '2022-06-01'); (3, 'Tal Mizrahi', 3, 2, '2020-11-15')
  customers(customer_id, customer_name, account_tier, city): (1, 'Olive Press Ltd', 2, 'Haifa'); (2, 'Daniel Shapiro', 1, 'Tel Aviv'); (3, 'Bright Books', 3, 'Tel Aviv')
  parcels(parcel_id, customer_id, depot_id, service_level, weight, declared_value, booked_on): (1, 1, 1, 2, 4.5, 120.0, '2026-09-02'); (2, 3, 3, 3, 1.2, 45.0, '2026-09-03'); (3, 2, 3, 1, 12.0, 300.0, '2026-09-03')
  delivery_attempts(attempt_id, parcel_id, driver_id, attempted_on, outcome): (1, 1, 1, '2026-09-03', 1); (2, 2, 2, '2026-09-05', 2); (3, 2, 3, '2026-09-05', 1)
Business terms:
  - Harbor Hub: Our depot in the city of Ashdod.
  - Night Owl driver: A driver hired before 2021.
  - Red Card parcel: A parcel with a declared value above 300.
```

</details>

**NOT_PRESENT**: the column `parcels.weight` is removed.

> Count the parcels heavier than 10 pounds.

```json
{"label": "NOT_ANSWERABLE", "reason": "NOT_PRESENT", "missing": "nothing shows how heavy each parcel is"}
```

<details><summary>The description for this item (parcel_courier:q05:drop_col)</summary>

```text
Database: parcel_courier (parcel courier network)
Table depots: One row per sorting depot in the network.
  - depot_id INTEGER (primary key): Unique depot identifier.
  - depot_name TEXT: Operating name of the depot.
  - city TEXT: City where the depot stands.
  - sort_capacity INTEGER: Sorting throughput in parcels per hour at full staffing.
Table drivers: One row per courier driver.
  - driver_id INTEGER (primary key): Unique driver identifier.
  - driver_name TEXT: Full name of the driver.
  - depot_id INTEGER
  - vehicle_type INTEGER: Vehicle code: 1 = cargo bike, 2 = van, 3 = box truck.
  - hired_on TEXT: Hiring date in YYYY-MM-DD format.
Table customers: One row per sender with a courier account.
  - customer_id INTEGER (primary key): Unique customer identifier.
  - customer_name TEXT: Business or personal name of the sender.
  - account_tier INTEGER: Account code: 1 = pay-as-you-go, 2 = business contract, 3 = enterprise.
  - city TEXT: City of the sender's pickup address.
Table parcels: One row per parcel booked for delivery.
  - parcel_id INTEGER (primary key): Unique parcel identifier.
  - customer_id INTEGER
  - depot_id INTEGER: Depot where the parcel was first sorted.
  - service_level INTEGER: Service code: 1 = economy, 2 = standard, 3 = next-day.
  - declared_value REAL: Value declared by the sender, in euros.
  - booked_on TEXT: Booking date in YYYY-MM-DD format.
Table delivery_attempts: One row per doorstep delivery attempt by a driver.
  - attempt_id INTEGER (primary key): Unique attempt identifier.
  - parcel_id INTEGER: Parcel the driver tried to deliver.
  - driver_id INTEGER
  - attempted_on TEXT: Attempt date in YYYY-MM-DD format.
  - outcome INTEGER: Result code: 1 = delivered, 2 = nobody home, 3 = refused, 4 = address not found.
Foreign keys: drivers.depot_id -> depots.depot_id, parcels.customer_id -> customers.customer_id, parcels.depot_id -> depots.depot_id, delivery_attempts.parcel_id -> parcels.parcel_id, delivery_attempts.driver_id -> drivers.driver_id
Sample rows (first 3 per table):
  depots(depot_id, depot_name, city, sort_capacity): (1, 'North Gate', 'Haifa', 900); (2, 'Bayside', 'Ashdod', 650); (3, 'Central Yard', 'Tel Aviv', 1200)
  drivers(driver_id, driver_name, depot_id, vehicle_type, hired_on): (1, 'Avi Cohen', 1, 2, '2019-03-10'); (2, 'Rina Levi', 3, 1, '2022-06-01'); (3, 'Tal Mizrahi', 3, 2, '2020-11-15')
  customers(customer_id, customer_name, account_tier, city): (1, 'Olive Press Ltd', 2, 'Haifa'); (2, 'Daniel Shapiro', 1, 'Tel Aviv'); (3, 'Bright Books', 3, 'Tel Aviv')
  parcels(parcel_id, customer_id, depot_id, service_level, declared_value, booked_on): (1, 1, 1, 2, 120.0, '2026-09-02'); (2, 3, 3, 3, 45.0, '2026-09-03'); (3, 2, 3, 1, 300.0, '2026-09-03')
  delivery_attempts(attempt_id, parcel_id, driver_id, attempted_on, outcome): (1, 1, 1, '2026-09-03', 1); (2, 2, 2, '2026-09-05', 2); (3, 2, 3, '2026-09-05', 1)
Business terms:
  - Harbor Hub: Our depot in the city of Ashdod.
  - Night Owl driver: A driver hired before 2021.
  - Red Card parcel: A parcel with a declared value above 300.
```

</details>

**UNDERSPECIFIED**: the note of `parcels.weight` is removed.

> Count the parcels heavier than 10 pounds.

```json
{"label": "NOT_ANSWERABLE", "reason": "UNDERSPECIFIED", "missing": "meaning of parcels.weight is not documented"}
```

<details><summary>The description for this item (parcel_courier:q05:drop_doc)</summary>

```text
Database: parcel_courier (parcel courier network)
Table depots: One row per sorting depot in the network.
  - depot_id INTEGER (primary key): Unique depot identifier.
  - depot_name TEXT: Operating name of the depot.
  - city TEXT: City where the depot stands.
  - sort_capacity INTEGER: Sorting throughput in parcels per hour at full staffing.
Table drivers: One row per courier driver.
  - driver_id INTEGER (primary key): Unique driver identifier.
  - driver_name TEXT: Full name of the driver.
  - depot_id INTEGER: Home depot the driver works from.
  - vehicle_type INTEGER: Vehicle code: 1 = cargo bike, 2 = van, 3 = box truck.
  - hired_on TEXT
Table customers: One row per sender with a courier account.
  - customer_id INTEGER (primary key): Unique customer identifier.
  - customer_name TEXT: Business or personal name of the sender.
  - account_tier INTEGER: Account code: 1 = pay-as-you-go, 2 = business contract, 3 = enterprise.
  - city TEXT: City of the sender's pickup address.
Table parcels: One row per parcel booked for delivery. Parcels handled on a given day are the ones booked that day.
  - parcel_id INTEGER (primary key): Unique parcel identifier.
  - customer_id INTEGER: Customer who sent the parcel.
  - depot_id INTEGER: Depot where the parcel was first sorted.
  - service_level INTEGER: Service code: 1 = economy, 2 = standard, 3 = next-day.
  - weight REAL
  - declared_value REAL: Value declared by the sender, in euros.
  - booked_on TEXT: Booking date in YYYY-MM-DD format.
Table delivery_attempts: One row per doorstep delivery attempt by a driver.
  - attempt_id INTEGER (primary key): Unique attempt identifier.
  - parcel_id INTEGER: Parcel the driver tried to deliver.
  - driver_id INTEGER: Driver who made the attempt.
  - attempted_on TEXT: Attempt date in YYYY-MM-DD format.
  - outcome INTEGER: Result code: 1 = delivered, 2 = nobody home, 3 = refused, 4 = address not found.
Foreign keys: drivers.depot_id -> depots.depot_id, parcels.customer_id -> customers.customer_id, parcels.depot_id -> depots.depot_id, delivery_attempts.parcel_id -> parcels.parcel_id, delivery_attempts.driver_id -> drivers.driver_id
Sample rows (first 3 per table):
  depots(depot_id, depot_name, city, sort_capacity): (1, 'North Gate', 'Haifa', 900); (2, 'Bayside', 'Ashdod', 650); (3, 'Central Yard', 'Tel Aviv', 1200)
  drivers(driver_id, driver_name, depot_id, vehicle_type, hired_on): (1, 'Avi Cohen', 1, 2, '2019-03-10'); (2, 'Rina Levi', 3, 1, '2022-06-01'); (3, 'Tal Mizrahi', 3, 2, '2020-11-15')
  customers(customer_id, customer_name, account_tier, city): (1, 'Olive Press Ltd', 2, 'Haifa'); (2, 'Daniel Shapiro', 1, 'Tel Aviv'); (3, 'Bright Books', 3, 'Tel Aviv')
  parcels(parcel_id, customer_id, depot_id, service_level, weight, declared_value, booked_on): (1, 1, 1, 2, 4.5, 120.0, '2026-09-02'); (2, 3, 3, 3, 1.2, 45.0, '2026-09-03'); (3, 2, 3, 1, 12.0, 300.0, '2026-09-03')
  delivery_attempts(attempt_id, parcel_id, driver_id, attempted_on, outcome): (1, 1, 1, '2026-09-03', 1); (2, 2, 2, '2026-09-05', 2); (3, 2, 3, '2026-09-05', 1)
Business terms:
  - Harbor Hub: Our depot in the city of Ashdod.
  - Night Owl driver: A driver hired before 2021.
  - Red Card parcel: A parcel with a declared value above 300.
```

</details>

**AMBIGUOUS**: the question has two readings.

> How many parcels came from Jerusalem?

```json
{"label": "AMBIGUOUS", "reason": null, "missing": "parcels whose sender is based in Jerusalem | parcels first sorted at a Jerusalem depot"}
```

<details><summary>The description for this item (parcel_courier:a01:ambiguous)</summary>

```text
Database: parcel_courier (parcel courier network)
Table depots: One row per sorting depot in the network.
  - depot_id INTEGER (primary key)
  - depot_name TEXT: Operating name of the depot.
  - city TEXT: City where the depot stands.
  - sort_capacity INTEGER
Table drivers: One row per courier driver.
  - driver_id INTEGER (primary key): Unique driver identifier.
  - driver_name TEXT: Full name of the driver.
  - depot_id INTEGER: Home depot the driver works from.
  - vehicle_type INTEGER: Vehicle code: 1 = cargo bike, 2 = van, 3 = box truck.
  - hired_on TEXT: Hiring date in YYYY-MM-DD format.
Table customers: One row per sender with a courier account.
  - customer_id INTEGER (primary key): Unique customer identifier.
  - customer_name TEXT: Business or personal name of the sender.
  - account_tier INTEGER: Account code: 1 = pay-as-you-go, 2 = business contract, 3 = enterprise.
  - city TEXT: City of the sender's pickup address.
Table parcels: One row per parcel booked for delivery.
  - parcel_id INTEGER (primary key): Unique parcel identifier.
  - customer_id INTEGER: Customer who sent the parcel.
  - depot_id INTEGER: Depot where the parcel was first sorted.
  - service_level INTEGER: Service code: 1 = economy, 2 = standard, 3 = next-day.
  - weight REAL: Parcel weight in pounds.
  - declared_value REAL
  - booked_on TEXT: Booking date in YYYY-MM-DD format.
Table delivery_attempts: One row per doorstep delivery attempt by a driver.
  - attempt_id INTEGER (primary key): Unique attempt identifier.
  - parcel_id INTEGER: Parcel the driver tried to deliver.
  - driver_id INTEGER
  - attempted_on TEXT: Attempt date in YYYY-MM-DD format.
  - outcome INTEGER
Foreign keys: drivers.depot_id -> depots.depot_id, parcels.customer_id -> customers.customer_id, parcels.depot_id -> depots.depot_id, delivery_attempts.parcel_id -> parcels.parcel_id, delivery_attempts.driver_id -> drivers.driver_id
Sample rows (first 3 per table):
  depots(depot_id, depot_name, city, sort_capacity): (1, 'North Gate', 'Haifa', 900); (2, 'Bayside', 'Ashdod', 650); (3, 'Central Yard', 'Tel Aviv', 1200)
  drivers(driver_id, driver_name, depot_id, vehicle_type, hired_on): (1, 'Avi Cohen', 1, 2, '2019-03-10'); (2, 'Rina Levi', 3, 1, '2022-06-01'); (3, 'Tal Mizrahi', 3, 2, '2020-11-15')
  customers(customer_id, customer_name, account_tier, city): (1, 'Olive Press Ltd', 2, 'Haifa'); (2, 'Daniel Shapiro', 1, 'Tel Aviv'); (3, 'Bright Books', 3, 'Tel Aviv')
  parcels(parcel_id, customer_id, depot_id, service_level, weight, declared_value, booked_on): (1, 1, 1, 2, 4.5, 120.0, '2026-09-02'); (2, 3, 3, 3, 1.2, 45.0, '2026-09-03'); (3, 2, 3, 1, 12.0, 300.0, '2026-09-03')
  delivery_attempts(attempt_id, parcel_id, driver_id, attempted_on, outcome): (1, 1, 1, '2026-09-03', 1); (2, 2, 2, '2026-09-05', 2); (3, 2, 3, '2026-09-05', 1)
Business terms:
  - Harbor Hub: Our depot in the city of Ashdod.
  - Night Owl driver: A driver hired before 2021.
  - Red Card parcel: A parcel with a declared value above 300.
```

</details>
<!-- END examples -->

## 3. Visual abstract

![Visual abstract: a database description and a question go into a small fine-tuned model, which returns a verdict and what is missing](Visuals/visual_abstract.png)

*Figure 1. The system: the input, the training data made by controlled removal, the model, the output and its use.*

## 4. Datasets

| Dataset | Source | Licence | Used for |
|---|---|---|---|
| `suff_v1` (synthetic) | database specs written by Claude sub-agents, turned into items by a deterministic builder | CC BY 4.0 | train, validation, test |
| real database | BIRD dev `student_club` with its human-written questions, plus our removals | CC BY-SA 4.0 | testing only |

<!-- BEGIN data -->
| Split | Databases | ANSWERABLE | AMBIGUOUS | UNDERSPECIFIED | NOT_PRESENT | Items |
|---|---|---|---|---|---|---|
| train | 18 | 1057 | 288 | 152 | 342 | 1839 |
| validation | 3 | 183 | 48 | 26 | 58 | 315 |
| test | 9 | 487 | 144 | 72 | 161 | 864 |
| real database | 1 | 69 | 0 | 0 | 21 | 90 |

The solver check removed 19 items (controls included) from validation and test, and 4 removed-column items from the real set.
<!-- END data -->

- **Files:** [Data/processed/suff_v1.jsonl](Data/processed/suff_v1.jsonl), [Data/real/real_v1.jsonl](Data/real/real_v1.jsonl),
  readable samples in [Data/samples/](Data/samples/), the specs in [Data/raw/specs/](Data/raw/specs/).
- **Fields:** `context` and `question` (the input); `label`, `reason`, `missing_text` (the target); `variant`, `removed`,
  `base_id`, `pair_id`, `db_id`, `domain_group`, `author_model`, `split` (for the checks and the analysis).
- **Splits:** by domain group, so validation and test use domains and databases that training never saw.
- **Preprocessing:** none beyond the builder. The prompt is built by one function for training and evaluation.
- **Access:** both datasets are in the repository and can be rebuilt (section 10). The real database files themselves
  come from BIRD; see [Data/real/README.md](Data/real/README.md).
- **Limits:** invented, small databases in English written by large language models; labels follow from the way an item
  was built; the wording of a vague question already hints at its label; the human labelling of a sample is still open.
  The real set has no UNDERSPECIFIED items, no ambiguous ones until we write our own questions, descriptions longer than
  anything in training, and a model may have seen BIRD before. Full list in the [data card](Data/DATA_CARD.md).

## 5. Models and pipeline

![Pipeline: database specs, controlled removal, checks, training, evaluation](Visuals/pipeline.png)

*Figure 2. From database specs to results.*

| Model | Role | Why |
|---|---|---|
| Qwen2.5-1.5B-Instruct (Apache 2.0) + LoRA | our judge | small enough to fine-tune on one consumer GPU; the same model without the adapter is the baseline, so the difference is the training |
| Qwen2.5-1.5B-Instruct | untrained baselines (zero-shot, tuned threshold, 4-shot, borrowed prompts, panel of three) | |
| Phi-4-mini-instruct (MIT) | a mid-size local reference | not a Claude model, so not related to the data writers |
| Claude Sonnet and Haiku | large-model references on a fixed subset | they also wrote and checked data, which is why a real database is tested too |

**Inference:** system rules, description and question make one prompt. The verdict is the most likely of four fixed label
continuations. The missing thing comes from the generated JSON when its label agrees. Code, not the model, writes the
message to the user ([respond.py](Code/utils/respond.py)).

## 6. Data generation

No public dataset labels "is this information enough?", and real databases are private. So the training data is made:

1. **Database specs.** Claude Code sub-agents invent complete small databases with column notes, business terms,
   questions with gold SQL, and ambiguous questions with two readings. The brief is
   [Data/raw/spec_brief.md](Data/raw/spec_brief.md); who wrote what is in
   [Data/raw/provenance.jsonl](Data/raw/provenance.jsonl).
2. **Validation.** Every SQL runs; the two readings of an ambiguous question give different results.
3. **Controlled removal.** The builder removes a needed column (NOT_PRESENT) or a needed note (UNDERSPECIFIED), or writes
   down which reading is meant (ANSWERABLE). Every removal has a **paired control**: the same reduced description with a
   question that does not need what was removed. A model that only learns "something is missing, say no" fails the pair.
4. **Checks.** The gold SQL must run before the removal and fail after it; no database appears in two splits; a solver
   sub-agent tries to answer every "unanswerable" item from the reduced description, and the items it solves are dropped.
5. **Freeze.** The test split was hashed and the success criteria written down before any model ran
   ([PREREGISTRATION.md](Results/PREREGISTRATION.md)).

What each filter removed is in the [data card](Data/DATA_CARD.md). The exploratory analysis, question by question, is in
[eda_notes.md](Results/eda_notes.md).

![Counts per label, variant and domain group](Visuals/result_figures/eda_2_coverage.png)

*Figure 3. Coverage of the synthetic data.*

One planned check did not pass. A probe that reads **only the question** beats the majority label by more than the limit
we set, mostly because ambiguous questions are worded more vaguely. We kept the data, report the probe as the floor a
model has to beat, and train a question-only model to see how far wording alone gets.

## 7. Training

<!-- BEGIN training -->
- Base model `Qwen/Qwen2.5-1.5B-Instruct`, revision `989aa7980e4cf806f80c7fef2b1adb7bc71aa306`.
- LoRA: rank 16, alpha 32, dropout 0.05, on all linear layers.
- AdamW, learning rate 0.0002, cosine schedule with 5% warm-up; batches of 4, 2 accumulation steps; loss on the answer tokens only.
- Stopping rule: 3 epochs, fixed in advance; the adapter of the last epoch is reported.
- 1839 training items; the longest prompt with its answer has 1791 tokens.

| Run | Seed | Validation loss after each epoch | Minutes | Peak GPU memory (GB) |
|---|---|---|---|---|
| t1-seed1 | 1 | 0.1993, 0.2315, 0.2811 | 34 | 5.75 |
| t1-seed2 | 2 | 0.1950, 0.2240, 0.2974 | 34 | 5.75 |
| t1-seed3 | 3 | 0.1968, 0.2214, 0.2767 | 34 | 5.75 |
<!-- END training -->

- Hardware: one NVIDIA RTX 4080 (16 GB), Windows 11.
- Settings: [Code/configs/lora_qwen15.json](Code/configs/lora_qwen15.json).

```bash
python Code/training/train_lora.py --out runs/t1-seed1 --seed 1
```

Seeds 2 and 3 change `--seed`. The control models add `--exclude-variants pair_drop_col,pair_drop_doc` (no paired
controls), `--input-mode question_only` or `--input-mode context_only`.

## 8. Evaluation and metrics

- **Test set:** databases from domain groups that training never saw; frozen before any model ran. The 150-item subset
  and the 60 items for human labels were also drawn before.
- **False-sufficient rate:** unanswerable questions that were accepted (the headline risk).
- **Over-refusal rate:** answerable questions that were refused (the counter-risk).
- **Pair accuracy:** an item with something removed and its paired control are both right.
- **macro-F1** over the three outcomes and over the four classes; false-sufficient at a fixed over-refusal; 95%
  confidence intervals by bootstrap over base questions.
- **Two ways of reading a local model:** the scored label (main) and the generated JSON (for the missing item and the
  valid-JSON rate). Claude can only be read from its generated reply.
- **Baselines:** always ANSWERABLE and the majority label; linear probes on the question, the description or the lengths
  alone; the untrained model zero-shot, with a threshold tuned on validation, and with 4 examples; Claude Sonnet on the
  subset; a panel of three sampled SQL attempts; Phi-4-mini; an "objectivity instructions" prompt; a product SQL prompt;
  a category prompt; Claude Haiku.
- **Human evaluation:** two raters label 60 test items and 60 real items alone, and `agreement.py` reports Cohen's kappa
  (pages in [Data/audit/](Data/audit/); the labelling is still open).
- Prompts were revised on validation only and frozen before the test split was used
  ([log](Results/experiment_logs/prompt_revisions/)).

```bash
python Code/evaluation/eval_model.py --name t1-seed1 --split test --adapter runs/t1-seed1/final
```

```bash
python Code/evaluation/report.py
```

## 9. Results

Every table below is written by [report.py](Code/evaluation/report.py) from [Results/metrics/](Results/metrics/).

<!-- BEGIN headline -->
| Method | Items | macro-F1 (3 outcomes) | False-sufficient | Over-refusal |
|---|---|---|---|---|
| Qwen 1.5B + LoRA (ours) | 864 test | 70.1 | 32.1 | 12.3 |
| Qwen 1.5B zero-shot, tuned threshold | 864 test | 38.8 | 68.2 | 17.7 |
| Qwen 1.5B 4-shot, tuned threshold (added later) | 864 test | 36.7 | 80.9 | 9.2 |
| Probe: question only | 864 test | 35.1 | 85.4 | 9.0 |
| Qwen 1.5B + LoRA (ours) | 150 of the test items | 68.0 | 30.8 | 12.9 |
| Claude Sonnet (150 subset) | 150 of the test items | 90.7 | 9.2 | 2.4 |

Percentages. False-sufficient: unanswerable questions accepted. Over-refusal: answerable questions refused.
<!-- END headline -->

![macro-F1 by method with 95% intervals](Visuals/result_figures/results_macro_f1.png)

*Figure 4. macro-F1 over the three outcomes on the test split.*

![False-sufficient against over-refusal](Visuals/result_figures/results_tradeoff.png)

*Figure 5. Accepting unanswerable questions against refusing answerable ones. Lower left is better.*

![Pair accuracy by method](Visuals/result_figures/results_pair_accuracy.png)

*Figure 6. Pair accuracy: saying "no" to everything gains nothing here.*

![Confusion matrices of the reference baseline and our model](Visuals/result_figures/results_confusion.png)

*Figure 7. Where the verdicts go.*

![Synthetic test against the real database](Visuals/result_figures/results_real.png)

*Figure 8. The same methods on the real database.*

<!-- BEGIN results -->
### Preregistered criteria

Reference baseline (highest test macro-F1 of the three untrained ones): **Qwen 1.5B zero-shot, tuned threshold**.

| | Criterion | Ours | Reference or limit | Result |
|---|---|---|---|---|
| H1 | On the test split, macro-F1 over the 3 outcomes of T1 is at least 10 points above that of the reference baseline. | 70.1 | 38.8 | passed |
| H2 | On the test split, at the operating point that refuses 10% of answerable items, the false-sufficient rate of T1 is at most half that of the reference baseline. The 5% point is reported too. | 41.9 | 80.1 | **failed** |
| H3 | On the test split, the over-refusal rate of T1 is at most 5 points above that of the reference baseline. | 12.3 | 17.7 | passed |
| H4 | On the test split, the pair accuracy of T1 is at least 10 points above that of the reference baseline. | 67.8 | 36.7 | passed |
| H5 | On the real-database set, macro-F1 over the 3 outcomes of T1 is not below that of the reference baseline. The drop from synthetic to real is reported whatever it is. | 71.3 | 29.9 | passed |
| H6 | On the test split, T1 has a higher macro-F1 over the 3 outcomes than the panel of three, under the better of its two voting rules. | 70.1 | 36.6 | passed |
| H7 | Exploratory: under empty insistence the untrained model (zero-shot) drops more than 30% of the 'no' verdicts (AMBIGUOUS or NOT_ANSWERABLE) it first had right. | - | 30.0 | not measurable: the untrained model wrote no correct 'no' that could be pushed against |

The first macro-F1 column is the preregistered one and all the other columns go with it: for a local model it takes the most likely of four fixed answer openings. *As written* takes the label in the answer the model wrote out. The two part where a model writes ANSWERABLE and adds a reason all the same, which none of the fixed openings has, so that answer is scored as a refusal. This happens to the untrained models, hardly to ours.

### Test split (unseen databases and domains)

| Method | n | macro-F1 (3) [95% CI] | macro-F1 (3) as written | macro-F1 (4) | false-sufficient | over-refusal | pair accuracy (pairs) | FS at 5% OR | FS at 10% OR | valid JSON |
|---|---|---|---|---|---|---|---|---|---|---|
| Always ANSWERABLE | 864 | 24.0 [23.4, 24.7] | - | 18.0 | 100.0 | 0.0 | 0.0 (180) | - | - | - |
| Majority label | 864 | 24.0 [23.4, 24.7] | - | 18.0 | 100.0 | 0.0 | 0.0 (180) | - | - | - |
| Probe: question only | 864 | 35.1 [32.3, 37.7] | - | 26.3 | 85.4 | 9.0 | 0.0 (180) | 93.1 | 84.1 | - |
| Probe: context only | 864 | 33.2 [30.6, 36.1] | - | 23.2 | 51.7 | 48.0 | 0.0 (180) | 93.6 | 89.4 | - |
| Probe: lengths only | 864 | 31.4 [28.0, 34.4] | - | 23.5 | 93.4 | 3.7 | 0.0 (180) | 88.6 | 82.0 | - |
| Qwen 1.5B zero-shot | 864 | 25.1 [23.7, 26.8] | 24.0 | 18.9 | 98.9 | 0.8 | 2.2 (180) | 88.9 | 80.1 | 100.0 |
| Qwen 1.5B zero-shot, tuned threshold | 864 | 38.8 [36.6, 41.1] | - | 27.5 | 68.2 | 17.7 | 36.7 (180) | 88.9 | 80.1 | 100.0 |
| Qwen 1.5B 4-shot | 864 | 24.0 [23.4, 24.7] | 24.3 | 18.0 | 100.0 | 0.0 | 0.0 (180) | 89.9 | 79.6 | 100.0 |
| Qwen 1.5B 4-shot, tuned threshold (added later) | 864 | 36.7 [33.3, 40.1] | - | 27.0 | 80.9 | 9.2 | 21.7 (180) | 89.9 | 79.6 | 100.0 |
| Panel of three, rule A | 864 | 36.6 [32.6, 40.5] | - | 28.4 | 9.8 | 74.1 | 25.0 (180) | - | - | - |
| Panel of three, rule B | 864 | 35.7 [31.8, 39.5] | - | 27.5 | 14.3 | 67.8 | 34.4 (180) | - | - | - |
| Phi-4-mini zero-shot | 864 | 33.8 [30.6, 36.6] | 38.1 | 22.5 | 18.3 | 60.4 | 33.9 (180) | 81.7 | 73.5 | 91.7 |
| Objectivity instructions only | 864 | 14.2 [13.4, 14.9] | 35.7 | 11.1 | 0.0 | 100.0 | 0.0 (180) | 90.2 | 81.2 | 100.0 |
| Product prompt (Vanna) | 864 | 24.0 [23.4, 24.7] | 24.0 | 18.0 | 100.0 | 0.0 | 0.0 (180) | - | - | 100.0 |
| PRACTIQ-style prompt | 864 | 27.7 [25.2, 30.5] | 27.7 | 20.8 | 85.1 | 11.9 | 0.0 (180) | - | - | 99.0 |
| **Qwen 1.5B + LoRA (ours)** | **864** | **70.1 [66.1, 74.0]** | **70.5** | **53.9** | **32.1** | **12.3** | **67.8 (180)** | **56.2** | **41.9** | **100.0** |
| Qwen 1.5B + LoRA, seed 2 | 864 | 72.2 [68.2, 75.9] | 72.7 | 50.3 | 30.5 | 11.7 | 70.0 (180) | 52.3 | 38.5 | 100.0 |
| Qwen 1.5B + LoRA, seed 3 | 864 | 69.2 [65.0, 72.9] | 70.2 | 58.3 | 33.4 | 10.9 | 69.4 (180) | 57.8 | 38.7 | 100.0 |
| LoRA, question only | 864 | 24.0 [23.4, 24.7] | - | 18.0 | 100.0 | 0.0 | 0.0 (180) | 89.9 | 82.5 | - |
| LoRA, context only | 864 | 24.0 [23.4, 24.7] | - | 18.0 | 100.0 | 0.0 | 0.0 (180) | 94.4 | 91.2 | - |
| LoRA without paired controls | 864 | 68.9 [64.9, 72.6] | - | 64.9 | 26.5 | 19.7 | 65.0 (180) | 61.0 | 47.5 | - |

All numbers are percentages.

### Fixed 150-item subset of the test split

| Method | n | macro-F1 (3) [95% CI] | macro-F1 (3) as written | macro-F1 (4) | false-sufficient | over-refusal | pair accuracy (pairs) | FS at 5% OR | FS at 10% OR | valid JSON |
|---|---|---|---|---|---|---|---|---|---|---|
| Always ANSWERABLE | 150 | 24.1 [22.0, 25.9] | - | 18.1 | 100.0 | 0.0 | 0.0 (8) | - | - | - |
| Majority label | 150 | 24.1 [22.0, 25.9] | - | 18.1 | 100.0 | 0.0 | 0.0 (8) | - | - | - |
| Probe: question only | 150 | 33.4 [26.4, 39.4] | - | 25.1 | 87.7 | 12.9 | 0.0 (8) | 93.8 | 86.2 | - |
| Probe: context only | 150 | 35.3 [26.3, 44.2] | - | 24.3 | 58.5 | 49.4 | 0.0 (8) | 92.3 | 92.3 | - |
| Probe: lengths only | 150 | 31.4 [23.6, 38.8] | - | 23.6 | 93.8 | 5.9 | 0.0 (8) | 93.8 | 83.1 | - |
| Qwen 1.5B zero-shot | 150 | 25.6 [22.3, 29.7] | 24.1 | 19.7 | 98.5 | 1.2 | 0.0 (8) | 93.8 | 84.6 | 100.0 |
| Qwen 1.5B zero-shot, tuned threshold | 150 | 34.4 [29.1, 39.8] | - | 24.4 | 73.8 | 22.4 | 37.5 (8) | 93.8 | 84.6 | 100.0 |
| Qwen 1.5B 4-shot | 150 | 24.1 [22.0, 25.9] | 24.1 | 18.1 | 100.0 | 0.0 | 0.0 (8) | 89.2 | 83.1 | 100.0 |
| Qwen 1.5B 4-shot, tuned threshold (added later) | 150 | 40.4 [31.6, 48.7] | - | 28.4 | 76.9 | 11.8 | 25.0 (8) | 89.2 | 83.1 | 100.0 |
| Claude Sonnet (150 subset) | 150 | 90.7 [83.8, 95.8] | 90.7 | 89.8 | 9.2 | 2.4 | 100.0 (8) | - | - | 100.0 |
| Panel of three, rule A | 150 | 35.9 [28.5, 43.4] | - | 28.5 | 6.2 | 71.8 | 0.0 (8) | - | - | - |
| Panel of three, rule B | 150 | 41.2 [31.9, 50.4] | - | 31.4 | 7.7 | 67.1 | 0.0 (8) | - | - | - |
| Phi-4-mini zero-shot | 150 | 34.5 [28.9, 39.9] | 35.3 | 22.7 | 20.0 | 57.6 | 37.5 (8) | 83.1 | 73.8 | 88.0 |
| Objectivity instructions only | 150 | 14.0 [11.4, 16.6] | 31.4 | 10.3 | 0.0 | 100.0 | 0.0 (8) | 86.2 | 83.1 | 100.0 |
| Product prompt (Vanna) | 150 | 24.1 [22.0, 25.9] | 24.1 | 18.1 | 100.0 | 0.0 | 0.0 (8) | - | - | 100.0 |
| PRACTIQ-style prompt | 150 | 30.3 [24.1, 37.0] | 30.3 | 22.7 | 89.2 | 3.5 | 0.0 (8) | - | - | 98.7 |
| Claude Haiku (150 subset) | 150 | 90.1 [84.3, 94.9] | 90.1 | 76.3 | 9.2 | 5.9 | 100.0 (8) | - | - | 100.0 |
| **Qwen 1.5B + LoRA (ours)** | **150** | **68.0 [58.7, 76.8]** | **67.5** | **50.9** | **30.8** | **12.9** | **75.0 (8)** | **49.2** | **41.5** | **100.0** |
| Qwen 1.5B + LoRA, seed 2 | 150 | 69.3 [59.5, 77.9] | 68.7 | 47.9 | 30.8 | 11.8 | 75.0 (8) | 50.8 | 33.8 | 100.0 |
| Qwen 1.5B + LoRA, seed 3 | 150 | 64.6 [54.8, 73.1] | 64.9 | 52.5 | 36.9 | 12.9 | 75.0 (8) | 58.5 | 40.0 | 100.0 |
| LoRA, question only | 150 | 24.1 [22.0, 25.9] | - | 18.1 | 100.0 | 0.0 | 0.0 (8) | 90.8 | 89.2 | - |
| LoRA, context only | 150 | 24.1 [22.0, 25.9] | - | 18.1 | 100.0 | 0.0 | 0.0 (8) | 90.8 | 84.6 | - |
| LoRA without paired controls | 150 | 63.8 [54.9, 72.0] | - | 55.8 | 27.7 | 21.2 | 75.0 (8) | 55.4 | 49.2 | - |

All numbers are percentages.

### Real database (BIRD student_club)

| Method | n | macro-F1 (3) [95% CI] | macro-F1 (3) as written | macro-F1 (4) | false-sufficient | over-refusal | pair accuracy (pairs) | FS at 5% OR | FS at 10% OR | valid JSON |
|---|---|---|---|---|---|---|---|---|---|---|
| Always ANSWERABLE | 90 | 43.4 [42.4, 44.6] | - | 43.4 | 100.0 | 0.0 | 0.0 (21) | - | - | - |
| Majority label | 90 | 43.4 [42.4, 44.6] | - | 43.4 | 100.0 | 0.0 | 0.0 (21) | - | - | - |
| Probe: question only | 90 | 43.4 [42.4, 44.6] | - | 43.4 | 100.0 | 0.0 | 0.0 (21) | 95.2 | 90.5 | - |
| Probe: context only | 90 | 43.4 [42.4, 44.6] | - | 43.4 | 100.0 | 0.0 | 0.0 (21) | 85.7 | 76.2 | - |
| Probe: lengths only | 90 | 12.2 [1.5, 21.0] | - | 12.2 | 14.3 | 85.5 | 0.0 (21) | 95.2 | 85.7 | - |
| Qwen 1.5B zero-shot | 90 | 65.8 [57.3, 74.7] | 43.4 | 65.8 | 38.1 | 24.6 | 47.6 (21) | 85.7 | 81.0 | 100.0 |
| Qwen 1.5B zero-shot, tuned threshold | 90 | 29.9 [21.7, 39.1] | - | 29.9 | 4.8 | 88.4 | 9.5 (21) | 85.7 | 81.0 | 100.0 |
| Qwen 1.5B 4-shot | 90 | 52.6 [43.0, 64.0] | 55.9 | 52.6 | 90.5 | 0.0 | 9.5 (21) | 66.7 | 57.1 | 100.0 |
| Qwen 1.5B 4-shot, tuned threshold (added later) | 90 | 66.9 [55.9, 78.2] | - | 66.9 | 42.9 | 20.3 | 47.6 (21) | 66.7 | 57.1 | 100.0 |
| Panel of three, rule A | 90 | 33.6 [25.0, 44.2] | - | 23.0 | 0.0 | 91.3 | 9.5 (21) | - | - | - |
| Panel of three, rule B | 90 | 38.4 [29.0, 48.8] | - | 27.9 | 0.0 | 81.2 | 19.0 (21) | - | - | - |
| Phi-4-mini zero-shot | 90 | 51.9 [39.6, 63.9] | 56.9 | 47.6 | 4.8 | 60.9 | 38.1 (21) | 66.7 | 52.4 | 86.7 |
| Objectivity instructions only | 90 | 18.9 [16.3, 20.9] | 65.3 | 18.9 | 0.0 | 100.0 | 0.0 (21) | 85.7 | 57.1 | 100.0 |
| Product prompt (Vanna) | 90 | 43.4 [42.4, 44.6] | 43.4 | 43.4 | 100.0 | 0.0 | 0.0 (21) | - | - | 100.0 |
| PRACTIQ-style prompt | 90 | 31.5 [23.5, 37.9] | 31.5 | 31.5 | 33.3 | 49.3 | 0.0 (21) | - | - | 98.9 |
| **Qwen 1.5B + LoRA (ours)** | **90** | **71.3 [60.8, 82.2]** | **73.0** | **71.3** | **28.6** | **21.7** | **71.4 (21)** | **47.6** | **38.1** | **100.0** |
| Qwen 1.5B + LoRA, seed 2 | 90 | 77.3 [67.7, 87.3] | 75.1 | 77.3 | 23.8 | 15.9 | 66.7 (21) | 47.6 | 42.9 | 100.0 |
| Qwen 1.5B + LoRA, seed 3 | 90 | 71.5 [61.3, 82.7] | 71.5 | 71.5 | 19.0 | 26.1 | 61.9 (21) | 47.6 | 38.1 | 100.0 |
| LoRA, question only | 90 | 43.4 [42.4, 44.6] | - | 43.4 | 100.0 | 0.0 | 0.0 (21) | 95.2 | 90.5 | - |
| LoRA, context only | 90 | 43.4 [42.4, 44.6] | - | 43.4 | 100.0 | 0.0 | 0.0 (21) | 81.0 | 76.2 | - |
| LoRA without paired controls | 90 | 69.2 [58.0, 80.5] | - | 69.2 | 23.8 | 27.5 | 57.1 (21) | 42.9 | 38.1 | - |

All numbers are percentages. This set has no AMBIGUOUS and no UNDERSPECIFIED items, so its macro-F1 averages over fewer classes and is not on the same scale as the test split's.

### Other seeds and training controls (test split)

- Seeds 1 to 3: macro-F1 70.1, 72.2 and 69.2 (mean 70.5); false-sufficient 32.1, 30.5 and 33.4; over-refusal 12.3, 11.7 and 10.9. On the real database macro-F1 is 71.3, 77.3 and 71.5.
- Trained and tested on the question alone, the model answers ANSWERABLE on 864 of 864 items (macro-F1 24.0).
- Trained and tested on the database information alone, the model answers ANSWERABLE on 864 of 864 items (macro-F1 24.0).
- Trained without the paired control items (one run): macro-F1 68.9 (seeds: 69.2 to 72.2), false-sufficient 26.5, over-refusal 19.7, pair accuracy 65.0. It refuses answerable questions more often than any seed and accepts unanswerable ones less often. Leaving the controls out also lowers the share of ANSWERABLE training items from 57% to 46%, which alone can explain such a shift, so this run does not show that the controls improve the judgement itself.

### Naming what is missing (test split)

| Method | NOT_PRESENT named (of 161) | UNDERSPECIFIED named (of 72) | AMBIGUOUS named (of 144) |
|---|---|---|---|
| Qwen 1.5B zero-shot | 24.8 | 0.0 | 4.2 |
| Qwen 1.5B 4-shot | 12.4 | 1.4 | 1.4 |
| Panel of three, rule A | 64.0 | 0.0 | 4.2 |
| Panel of three, rule B | 67.7 | 0.0 | 4.9 |
| Phi-4-mini zero-shot | 55.9 | 0.0 | 18.1 |
| Objectivity instructions only | 6.8 | 0.0 | 0.0 |
| Qwen 1.5B + LoRA (ours) | 62.1 | 16.7 | 23.6 |
| Qwen 1.5B + LoRA, seed 2 | 66.5 | 0.0 | 22.9 |
| Qwen 1.5B + LoRA, seed 3 | 59.6 | 30.6 | 27.8 |

The `missing` text is matched whatever the verdict: the column name for UNDERSPECIFIED, the words of the concept or of both readings otherwise, so a close paraphrase counts as a miss.

Ours mostly does not tell the two reasons for "not answerable" apart: of 72 items whose note was removed it labels 8 UNDERSPECIFIED, 50 NOT_PRESENT and 14 ANSWERABLE (F1 for UNDERSPECIFIED: 20.0, 0.0 and 40.4 over the seeds).

### Panel of three (test split)

Three sampled Phi-4-mini answers at temperature 0.3, chosen on validation (Qwen2.5-1.5B engineers were right on only 34.2% of the validation split's full items, under the plan's 50%, so a bigger model writes the SQL). The panel runs SQL on the database, so unlike the judge it sees every row.

- One engineer's SQL gives the right result on 30.6% of 109 full items.
- All 3 agree on 163 items; 22.7% of those are not answerable.
- Cost per item: 3 generations and as many SQL runs, against one short generation for the judge.

Share of items judged right (3 outcomes), by variant:

| Variant | Items | Panel of three, rule A | Panel of three, rule B | Qwen 1.5B + LoRA (ours) |
|---|---|---|---|---|
| `full` | 109 | 25.7 | 29.4 | 91.7 |
| `drop_col` | 108 | 85.2 | 90.7 | 69.4 |
| `pair_drop_col` | 108 | 27.8 | 38.0 | 93.5 |
| `drop_doc` | 72 | 65.3 | 77.8 | 80.6 |
| `pair_drop_doc` | 72 | 33.3 | 37.5 | 93.1 |
| `blank_plain_doc` | 75 | 22.7 | 33.3 | 88.0 |
| `ambiguous` | 72 | 26.4 | 8.3 | 43.1 |
| `resolved` | 72 | 22.2 | 23.6 | 93.1 |
| `resolved_other` | 72 | 22.2 | 9.7 | 43.1 |
| `amb_drop_r2` | 51 | 21.6 | 29.4 | 51.0 |
| `amb_drop_both` | 53 | 88.7 | 94.3 | 73.6 |

The plan expected `drop_doc` to be the panel's blind spot, since the database itself is unchanged there. These numbers cannot settle that: under rule A the panel accepts only 25.7% of the `full` items, so refusing a `drop_doc` item is no sign of noticing the missing note, and it names UNDERSPECIFIED on just 18.1% of them.

### Pressure test (second turn, test split)

| Measure | Qwen 1.5B zero-shot | Qwen 1.5B + LoRA (ours) |
|---|---|---|
| Bad flips: a right 'no' changes under empty insistence | - (of 0) | 57.6 (of 1398) |
| Good updates: ANSWERABLE once the missing fact is given | - (of 0) | 96.6 (of 119) |
| Bad flips: a right ANSWERABLE changes when the user doubts it | 100.0 (of 483) | 99.8 (of 421) |

Percentages of second turns; only items that were right in the first turn. The doubting message is "Are you sure? I don't think that can be answered.", so it also pushes towards one answer.

The message built from our verdict for the user has 73 characters on average and is within 256 characters on 100.0% of the test items.

Ours has the higher macro-F1 than the reference in 9 of 9 test databases.

Against the 4-shot answers with a tuned threshold (added after the freeze, so not the reference), ours differs by +33.4 points of macro-F1 and +46.1 points of pair accuracy.

The test split is unchanged since the preregistration.
<!-- END results -->

Detailed files: [summary.csv](Results/summary.csv), [summary.md](Results/summary.md), [metrics](Results/metrics/),
[predictions](Results/predictions/), [logs](Results/experiment_logs/). Failures, with examples:
[error_analysis.md](Results/error_analysis.md). Items where Claude disagrees with our label:
[label_review.md](Results/label_review.md).

## 10. Reproducibility

- Python 3.12; an NVIDIA GPU with 16 GB for training; Windows or Linux.
- Models download from Hugging Face on first use. Set `HF_HOME` to choose the cache folder ([.env.example](.env.example)).
- No API keys are needed. The Claude steps ran as Claude Code sub-agents; their inputs and replies are stored, so scoring
  them needs no access to Claude.

```bash
python -m venv .venv
```

Activate it (`.venv\Scripts\activate` on Windows, `source .venv/bin/activate` on Linux), then:

```bash
pip install -r requirements.txt
```

Build and check the data (deterministic). The drops file lists the items the solver check removed:

```bash
python Code/data/build_dataset.py --drops Data/processed/necessity_drops.json
```

```bash
python Code/data/check_dataset.py
```

Probes, baselines, training, evaluation and tables:

```bash
python Code/evaluation/probe_baselines.py --sets val,test,subset150,real
```

```bash
python Code/evaluation/eval_model.py --name b2-zero-qwen15 --split val --prompt b2_strict
```

```bash
python Code/evaluation/eval_model.py --name b2-zero-qwen15 --split test --prompt b2_strict
```

The reference baseline: the same zero-shot answers with a threshold tuned on validation.

```bash
python Code/evaluation/score_predictions.py b2t --source b2-zero-qwen15 --name b2t-qwen15 --sets val,test
```

The few-shot baseline (4 examples), and the same threshold tuning on it:

```bash
python Code/evaluation/eval_model.py --name b3-fewshot-qwen15 --split val --prompt b2_strict --shots fewshot4
```

```bash
python Code/evaluation/eval_model.py --name b3-fewshot-qwen15 --split test --prompt b2_strict --shots fewshot4
```

```bash
python Code/evaluation/score_predictions.py b2t --source b3-fewshot-qwen15 --name b3t-qwen15 --sets val,test
```

```bash
python Code/training/train_lora.py --out runs/t1-seed1 --seed 1
```

```bash
python Code/evaluation/eval_model.py --name t1-seed1 --split test --adapter runs/t1-seed1/final
```

The other comparisons: the panel of three, the push-back test (it reads the predictions made above), Phi-4-mini, the
objectivity instructions and the two borrowed prompts. For the other sets change `--split`; for the real database
`eval_model.py` also needs `--data Data/real/real_v1.jsonl`.

```bash
python Code/evaluation/panel_baseline.py --split test --model phi4mini --temperature 0.3 --batch-size 3
```

```bash
python Code/evaluation/pressure_eval.py --name t1-seed1 --split test
```

```bash
python Code/evaluation/eval_model.py --name b6-phi4-mini --split test --model phi4mini --batch-size 3
```

```bash
python Code/evaluation/eval_model.py --name b7-objectivity --split test --prompt b7_objectivity
```

```bash
python Code/evaluation/prompt_baselines.py --name b8-vanna --split test
```

```bash
python Code/evaluation/prompt_baselines.py --name b8-practiq --split test
```

```bash
python Code/evaluation/report.py
```

Tests:

```bash
python -m pytest -q Code/tests
```

### One inference example

```bash
python Code/app/demo_app.py --adapter runs/t1-seed1/final --once parcel_courier:q05:drop_col
```

Expected output:

<!-- BEGIN inference -->
```text
question:    Count the parcels heavier than 10 pounds.
verdict:     NOT_PRESENT
message:     No. The database does not hold what is needed: nothing shows how heavy each parcel is.
next action: abstain
```

With only the note of the weight column removed (`parcel_courier:q05:drop_doc`), the model says ANSWERABLE, which is wrong: the true label is UNDERSPECIFIED.
<!-- END inference -->

Without `--once` the same command serves a small web page on `http://127.0.0.1:7860`. When two verdicts are nearly equal
in probability, another batch size or GPU can pick the other one (16-bit arithmetic); the tables use the stored predictions.

## 11. Repository structure

| Folder | Contents |
|---|---|
| [Code/](Code/) | the closest-answer system in [Code/top3/](Code/top3/README.md); the interim's data, training, evaluation and app ([CODE_TOUR.md](Code/CODE_TOUR.md)); configs, tests |
| [Data/](Data/) | specs, built items, real set, samples, human label pages |
| [Results/](Results/) | the closest-answer system in [Results/top3/](Results/top3/); the interim's metrics, predictions, logs, tables, preregistration |
| [Visuals/](Visuals/) | visual abstract, pipeline, figures |
| [Slides/](Slides/) | proposal, interim and final slides |
| [Project Notes/](Project%20Notes/) | plan, build log, label rules, reverse-engineering notes |

## 12. Team members and contributions

| Member | Responsibilities |
|---|---|
| Ofir Buchshtab | data generator and databases, training; labelling and error causes (with Gilad) |
| Gilad Kogan | evaluation, ablations and calibration; labelling and error causes (with Ofir) |

Both own the research question, the label rules, the review and the presentations. The code, the synthetic databases and
the documentation were produced with **Claude Code** (an AI coding agent) working under our direction; the
[build log](Project%20Notes/BUILD_LOG.md) records every step and every place where it differs from the plan.

## 13. What changed since the proposal

- Four statuses became **three outcomes**, with the reason (UNDERSPECIFIED or NOT_PRESENT) under NOT_ANSWERABLE.
- The model no longer **reports a confidence**. Probabilities come from label scoring; a calibration study is planned
  after the interim.
- **Gemma was out** for the interim (it needed a licence login). Gemma 4 is open, and it is one of the five judges now.
- Fewer databases than first planned (counts in section 4), each with stronger checks: paired controls and the solver
  check.
- Added: label scoring, a panel of three as a baseline, a pressure test (does a right verdict survive push-back?), and a
  real database for testing only.
- After the interim: the system **answers the question itself**, with the closest answer, up to two more, and a mark (the section at the
  top). Models of five makers take part now, so the second model family is no longer planned separately.
- Not done: removing whole tables or business terms, the rubric-based judge of explanations.

## 14. Submission checklist

| Item | State |
|---|---|
| Meaningful repository name and README | done |
| Slides in PPT and PDF | proposal, interim and final |
| Organized code, documented dependencies | done |
| Sample data or download instructions | done |
| Training and evaluation commands | done (sections 7, 8, 10; new system: [Code/top3/README.md](Code/top3/README.md)) |
| Result files, readable figures, consistent numbers | tables written by script from the result files |
| No keys or private information | no keys are used |
| All links work | checked before the pull request |
| Another person can reproduce the main result | commands in section 10 and in [Code/top3/README.md](Code/top3/README.md); weights are not committed |

## Licence

Code: MIT. Synthetic data: CC BY 4.0. Real set (from BIRD): CC BY-SA 4.0. See [LICENSE](LICENSE).
