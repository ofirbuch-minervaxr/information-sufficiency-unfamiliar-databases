# Error analysis

Causes assigned to a random sample of test errors (3-outcome decision). Written by `Code/evaluation/error_analysis.py table` from `Results/error_categories.json`.

| Category | t1-seed1 (of 40) | b3-fewshot-qwen15 (of 40) | Why it happens | Effect on the user | What would fix it |
|---|---|---|---|---|---|
| Says yes without checking | 0 | 40 | The 4-shot untrained model calls every test question ANSWERABLE, whatever the description shows, so none of its errors is more specific than this. | Every question it should stop would get SQL written for it. | Training: our model says no to most of these. |
| Misses a second meaning | 13 | 0 | Two columns or two definitions fit the question; the model takes one and does not look for the other. | The user gets one confident answer and never learns there was another way to read the question. | More two-meaning items in training, built from look-alike columns; have the judge name each reading before it decides. |
| Says shown information is missing | 10 | 0 | The needed columns are in the description, yet the model reports something as absent. No single cause found; missing column notes do not explain it. | A question the database can answer is refused, so people stop trusting the refusals. | More training items with unrelated blank or extra notes; tune the decision threshold on validation. |
| Does not notice a removed column | 7 | 0 | The column the question needs is gone, the rest of the table still looks relevant and the model says answerable. Missed more often when the column is what is asked for or summed than when it is a filter. | The worst failure: SQL would be written anyway and return a number that looks right and is not. | More removal items where a similar column stays (units picked in place of units ordered). |
| Keeps a meaning that is ruled out | 7 | 0 | Only one meaning is still possible (the other lost its column, or a note settles it), but a vague word in the question such as 'largest' still makes the model call it ambiguous. | The user is asked to clarify something the database already settles. | More items where a removal or a note leaves one meaning; require each reading to name the columns it uses. |
| Assumes an unwritten unit or code | 3 | 0 | The note that fixes a unit or a code list is gone; the column name looks enough and the model does not ask. | Results off by a factor (cents for dollars) or filtered on the wrong code, with no warning. | More removed-note items; they are a small share of the training set. |

## Three examples of each

### Says yes without checking
- `recruiting:a05:amb_drop_both` (amb_drop_both): "Which recruiting channel has brought us the most people?" True NOT_PRESENT, b3-fewshot-qwen15 said ANSWERABLE.
- `fulfilment_warehouse:a04:amb_drop_both` (amb_drop_both): "Which bin is the fullest right now?" True NOT_PRESENT, b3-fewshot-qwen15 said ANSWERABLE.
- `recruiting:a08:amb_drop_both` (amb_drop_both): "Which interview format do we use the most?" True NOT_PRESENT, b3-fewshot-qwen15 said ANSWERABLE.

### Misses a second meaning
- `fulfilment_warehouse:a03:ambiguous` (ambiguous): "Which client used our shipping service the most in 2026?" True AMBIGUOUS, t1-seed1 said ANSWERABLE.
- `recruiting:a06:ambiguous` (ambiguous): "What is the typical salary for our lead roles?" True AMBIGUOUS, t1-seed1 said ANSWERABLE.
- `staff_training:a05:resolved_other` (resolved_other): "How many online sessions have we run?" True AMBIGUOUS, t1-seed1 said ANSWERABLE.

### Says shown information is missing
- `fulfilment_warehouse:q10:blank_plain_doc` (blank_plain_doc): "When did the earliest batch of Glow Serum reach our dock?" True ANSWERABLE, t1-seed1 said NOT_PRESENT.
- `freight_forwarder:q04:pair_drop_col:q02` (pair_drop_col): "Count the shippers we have based in Turkey." True ANSWERABLE, t1-seed1 said NOT_PRESENT.
- `staff_training:q09:blank_plain_doc` (blank_plain_doc): "Which employees hired before 2020 have never been booked onto a session?" True ANSWERABLE, t1-seed1 said NOT_PRESENT.

### Does not notice a removed column
- `freight_forwarder:q13:drop_col` (drop_col): "List the vessels leaving Ashdod in April 2026." True NOT_PRESENT, t1-seed1 said ANSWERABLE.
- `parcel_courier:q12:drop_col` (drop_col): "Name the drivers who had a parcel refused at the door." True NOT_PRESENT, t1-seed1 said ANSWERABLE.
- `recruiting:q05:drop_col` (drop_col): "In total, how many hours did we spend on technical interviews?" True NOT_PRESENT, t1-seed1 said ANSWERABLE.

### Keeps a meaning that is ruled out
- `freight_forwarder:a08:amb_drop_r2` (amb_drop_r2): "Which shipper has been with us the longest?" True ANSWERABLE, t1-seed1 said AMBIGUOUS.
- `staff_training:a03:amb_drop_r2` (amb_drop_r2): "Which department spends the most on training?" True ANSWERABLE, t1-seed1 said AMBIGUOUS.
- `credit_union:a06:amb_drop_r2` (amb_drop_r2): "Which savings product is our largest?" True ANSWERABLE, t1-seed1 said AMBIGUOUS.

### Assumes an unwritten unit or code
- `recruiting:q12:drop_doc` (drop_doc): "Who asked us for more than $120,000 a year?" True UNDERSPECIFIED, t1-seed1 said ANSWERABLE.
- `motor_insurance:q02:drop_doc` (drop_doc): "What do our taxi and rental cars bring in each year in premiums, in shekels?" True UNDERSPECIFIED, t1-seed1 said ANSWERABLE.
- `leave_payroll:q07:drop_doc` (drop_doc): "How much gross pay, in shekels, went to senior-grade staff for the June 2026 pay period?" True UNDERSPECIFIED, t1-seed1 said ANSWERABLE.
