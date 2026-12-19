# V5 · Do known answers improve personalized scores?

**Giving the model an answer key for each speaker’s first pair did not improve its probability estimates.** On 60 controlled answers, the model got 28 right both with and without the key. With the key it flagged 44 answers as false, including 23 assigned truths. On the 16 eligible Greek game answers, accuracy fell from 8 correct to 6. No model issued a single decision at the 90% cutoff.

**Ελληνικά** — Στις 60 απαντήσεις του ελεγχόμενου πειράματος, το μοντέλο έδωσε 28 σωστές εκτιμήσεις είτε γνώριζε ποιες από τις δύο αρχικές απαντήσεις κάθε ομιλητή ήταν αληθείς είτε όχι. Στο ελληνικό παιχνίδι, οι σωστές εκτιμήσεις μειώθηκαν από 8 στις 16 σε 6 στις 16. Καμία εκτίμηση δεν έφτασε το όριο του 90%. Τα αποτελέσματα δεν δικαιολογούν την απόδοση πιθανότητας ψεύδους σε ένα πρόσωπο.

[Plan recorded before V5 scoring](CALIBRATION_PLAN.md) · [Code](calibrate.py) · [All aggregate results](calibration_results.json) · [Recording sources](RECORDINGS.md)

## What changed

Both versions see the same two reserved answers per person. The first uses their average as a reference. The personalized version also learns whether the difference between the speaker’s known false and true examples helps interpret a later answer. We fitted the probability mappings on predictions for speakers excluded from each inner training fold. The original V4 raw scores remain unchanged. Fitting a probability mapping can change which side of 0.5 a score falls on.

The **Brier score** is the average squared difference between the score for the false condition and its assigned outcome, 0 or 1. Lower is better. It measures overall probability error, which depends on both calibration and discrimination. On balanced pairs, always predicting 0.5 scores 0.2500.

## Primary comparison

We reused the [controlled extension](EXTENSION.md) with ten speakers and 30 balanced answer pairs. The 16 training speakers were separate. This is exploratory reuse of Indonesian recordings. No independent MDPE evaluation has taken place.

| Inputs | Brier score | Correct decisions | Correct among true calls | Correct among false calls | Pairs ordered correctly |
|---|---:|---:|---:|---:|---:|
| Same references, labels hidden | 0.2632 | 28/60 | 10/22 | 18/38 | 15/30 |
| Personalized, both labels known | 0.2635 | 28/60 | 7/16 | 21/44 | 17/30 |
| Personal direction alone | 0.2529 | 34/60 | 11/18 | 23/42 | 20/30 |
| One truthful warm-up only | 0.2605 | 27/60 | 11/25 | 16/35 | 15/30 |
| Duration and word count | 0.2438 | 35/60 | 18/31 | 17/29 | 15/30 |
| Constant 0.5, ties called true | 0.2500 | 30/60 | 30/60 | No calls | 15/30 with ties |

The primary Brier difference was **+0.00028**. The descriptive 95% interval from resampling whole speakers was **−0.0260 to +0.0311**. Both meaningful improvement and deterioration remain plausible with just ten people. The personalized method missed nine of 30 assigned false answers and falsely flagged 23 of 30 assigned truths. Its six lowest scores averaged 15.5% for the false condition, yet three of those six answers were assigned false.

## Additional references

We kept the same 20 answers to item 4 and reserved progressively more earlier items for each speaker. The probability mappings were fitted separately at each depth, using only the remaining items of the training speakers.

| Known reference pairs | Personalized | Labels hidden | Truthful warm-ups only | Duration and word count |
|---|---:|---:|---:|---:|
| One | 9/20 | 11/20 | 12/20 | 18/20 |
| Two | 12/20 | 11/20 | 12/20 | 19/20 |
| Three | 12/20 | 12/20 | 10/20 | 19/20 |

With three pairs, the personalized Brier score was 0.2314 versus 0.2318 with labels hidden. The difference was −0.00049 with a descriptive interval of −0.00385 to +0.00269. The length control’s strong performance on one item suggests a possible task-specific shortcut. It warrants a check with prompts of comparable length before treating a gain as behavioral evidence.

## Transfer and sensitivity checks

| Sample | People | Labels hidden | Personalized | Always true | Brier, hidden → personalized |
|---|---:|---:|---:|---:|---:|
| Greek paired games, eligible | 4 | 8/16 | 6/16 | 10/16 | 0.2698 → 0.2802 |
| Same games, all later answers | 4 | 17/30 | 15/30 | 20/30 | 0.2487 → 0.2600 |
| Expanded controlled sample | 15 | 46/90 | 44/90 | 45/90 | 0.2535 → 0.2530 |
| Primary pairs within 20% duration | 6 | 7/14 | 8/14 | 7/14 | 0.2615 → 0.2701 |
| Voice and language only, grouped cross-validation | 196 | 677/1,176 | 686/1,176 | 588/1,176 | 0.2438 → 0.2442 |

The Greek test used the first round’s reveal as its reference key. The personalized model made ten false calls, seven of them wrong. The game’s fixed one-in-three baseline scored 0.2361 on the eligible answers. Greek recordings were never used in model fitting. The samples above overlap. The speech-only model gained nine correct decisions while its probability error rose slightly. No confidence cutoff was chosen after testing. For every model in every sample, coverage at 90% was zero, so precision at that threshold is unknown.

## MDPE readiness and reproduction

The [MDPE interview design](https://arxiv.org/html/2407.12274v1) starts with three designated truthful responses. The separate three-warm-up routine accepts only speaker, prompt and feature fields. It rejects input labels, duplicate prompts and missing warm-ups. It reproduced 10/20 and a Brier score of 0.2376 on the controlled item 4 comparison without receiving the test key or any false reference. That is a technical rehearsal. MDPE has a different population, prompts and answer balance. [Access requires a signed agreement](https://github.com/cai-cong/MDPE).

The public [tests](test_calibrate.py) use synthetic data. An empirical rerun requires the private tables from the [extension](EXTENSION.md) and [Greek replication](GREEK_TEST.md). The implementation checks the V4 margins with a separate optimizer and checks the calibration against a directly optimized logistic likelihood. Whole-speaker resampling keeps fitted models fixed. The intervals omit training uncertainty.

```sh
python -m unittest
python calibrate.py "$PRIVATE/ctl.json" "$PRIVATE/additional.json" "$PRIVATE/new.json" > rerun.json
cmp rerun.json calibration_results.json
```
