# What each of you labels by hand

Do each task alone, before talking to each other and before opening any `*_map.json` file or `Results/error_*`.

## 1. Sixty test items and sixty real-database items

1. Open `label_<you>_audit60.html` in a browser. Label each item (keys 1 to 4), then **Download CSV**.
2. Save the file as `answers_<you>_audit60.csv` in this folder.
3. Do the same with `label_<you>_real60.html`.
4. When both of you are done:

```bash
python Code/evaluation/agreement.py pages --set audit60
python Code/evaluation/agreement.py pages --set real60
```

Then fill the `final` column of the two `*_adjudication.csv` files together and run the two commands again. In `final`
write one of `ANSWERABLE`, `AMBIGUOUS`, `UNDERSPECIFIED` (a fact is missing) or `NOT_PRESENT` (the information is not
there). `NOT_ANSWERABLE` alone is refused.

## 2. Why our model failed (20 errors each)

In `errors_<you>.csv`, write one cause per row in the `cause` column. Use one of these words, or your own if none fits:

| Word | Meaning |
|---|---|
| `second_reading` | the question had two meanings and the model saw one |
| `refuses_shown` | the model said something is missing although it is shown |
| `removed_column` | a needed column is gone and the model did not notice |
| `ruled_out_reading` | the model kept a meaning the description rules out |
| `unwritten_unit` | a unit or code list is not written down and the model did not ask |

Then run:

```bash
python Code/evaluation/error_analysis.py table
```
