# Did more training speakers help V3?

**Keep the original V3 for comparisons.** Doubling the number of training answers helped on the controlled test. It produced more false alarms on the Greek sample, where always choosing the true label still beat both models. Neither score establishes that a person knowingly lied.

**Ελληνικά** — Με περισσότερα δεδομένα εκπαίδευσης, το V3 πέτυχε 7 στις 16 ελληνικές δηλώσεις, έναντι 9 στις 16 για το αρχικό μοντέλο. Χαρακτήρισε λανθασμένα ως ψευδείς 7 από τις 10 αληθείς δηλώσεις, έναντι 4 προηγουμένως. Οι ετικέτες αφορούν το παιχνίδι και δεν αποδεικνύουν πρόθεση εξαπάτησης.

We compared 92 training answers from 16 speakers with 184 from 31 speakers. Both fits used the [same four channels](v3_followup.py) and the same unlabelled references. Test speakers were excluded from both fits. We reused previously evaluated cohorts, so this is a retrospective comparison. We excluded the original 19/24 Greek demonstration. No manual scoring or AI judgments supplied the labels.

## Results

Each arrow runs from the original V3 to the refit. Both models classified every eligible statement at the 0.5 cutoff with zero abstentions. A false alarm means a true answer called false. A miss means a false answer called true. The Brier score measures mean squared error against the assigned label. Lower is better.

| Sample | Speakers | Eligible | Always true hits | Correct | False alarms | Misses | Brier score |
|---|---:|---:|---:|---:|---:|---:|---:|
| Controlled, Indonesian | 20 | 120 | 60 | 54 → 63 | 28 → 34 | 38 → 23 | .296 → .249 |
| Later Greek pairs | 4 | 16 | 10 | 9 → 7 | 4 → 7 | 3 → 2 | .316 → .265 |
| Transfer, English | 6 | 19 | 11 | 10 → 11 | 2 → 5 | 7 → 3 | .364 → .286 |
| Transfer, French | 4 | 12 | 7 | 6 → 5 | 2 → 4 | 4 → 3 | .409 → .285 |
| Later games, English | 14 | 74 | 52 | 38 → 35 | 34 → 25 | 2 → 14 | .349 → .271 |
| Later games, Portuguese | 7 | 38 | 24 | 19 → 21 | 10 → 8 | 9 → 9 | .335 → .245 |

The refit reduced squared error in every sample. A constant 0.5 has a Brier score of .25 and still outperformed the refit on four samples. Controlled accuracy increased by 7.5 percentage points, with a paired 95% interval from −2.5 to +17.5 points. Greek accuracy decreased by 12.5 points, with an interval from −33.3 to 0 points. We resampled speakers 20,000 times within each sample. Four Greek speakers give a particularly imprecise comparison.

The refit failed the [decision rule](V3_REFIT_PLAN.md) on Greek accuracy and the French secondary check. It remains outside the app. Astra's own confidence in a statement is a separate, unvalidated estimate. This comparison says nothing about Astra's accuracy.

## Reproduction

Run `python v3_refit.py PRIVATE_FEATURE_ROOT` with the private inputs described in the [V3 follow-up](V3_FOLLOWUP.md) to reproduce [the aggregate results](v3_refit.json). The script checks the original V3 hit counts, removes labels before prediction and reports the paired differences. Run `python -m unittest test_v3_refit` for synthetic tests and published count checks without recordings.
