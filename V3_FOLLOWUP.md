# V3 on later recordings

**The original 79.2% result still does not generalize.** In this retrospective check V3 matched 54 of 120 controlled answers. On four other sets of game recordings it scored below always choosing true. More agreement between channels did not give consistently reliable labels.

**Ελληνικά** — Το V3 πέτυχε 54/120 σε ελεγχόμενες απαντήσεις. Σε τέσσερα επιπλέον δείγματα παιχνιδιών η επιλογή «αληθής» για όλες τις δηλώσεις έδωσε περισσότερες σωστές απαντήσεις. Η αυστηρότερη επιλογή με συμφωνία τουλάχιστον τριών ενδείξεων δεν έδωσε σταθερά αξιόπιστα αποτελέσματα. Οι βαθμολογίες δεν εκτιμούν την ειλικρίνεια ενός προσώπου.

## What the model actually predicted

The [unchanged V3 model](GREEK_TEST.md) classifies each eligible statement separately. The training set contains 92 answers from 16 controlled speakers. We used all reference measurements without the answer key. The scoring code reproduced 19/24 in the original Greek comparison and 9/16 on the later Greek speakers. Those were checks on the implementation. The data below come from separate recordings.

The main table uses the eligible controlled answers and the original tracking flags for later game answers. Correct true and false calls use the number of predictions of that label as denominator. A false alarm means a designated true answer classified as false. A miss is the opposite error. Forced V3 classified every eligible answer at 0.5.

| Source | Speakers | Correct | Always true | Correct true calls | Correct false calls | False alarms | Misses |
|---|---:|---:|---:|---:|---:|---:|---:|
| Controlled, Indonesian | 20 | 54/120 | 60/120 | 32/70 | 22/50 | 28 | 38 |
| Transfer, English | 6 | 10/19 | 11/19 | 9/16 | 1/3 | 2 | 7 |
| Transfer, French | 4 | 6/12 | 7/12 | 5/9 | 1/3 | 2 | 4 |
| Later games, English | 14 | 38/74 | 52/74 | 18/20 | 20/54 | 34 | 2 |
| Later games, Portuguese | 7 | 19/38 | 24/38 | 14/23 | 5/15 | 10 | 9 |

The 0.5 constant has a Brier score of 0.25. V3 had greater squared error on all five main sets. Including all later game statements before tracking exclusions yielded 28/48, 14/27, 57/120 and 35/63 respectively. These rows overlap their tracked subsets. The game has two designated truths per trio, so class balance favors always choosing true. Filtering changes that balance.

## Does a stricter decision rule help?

We specified one additional test before scoring. Require three of the four component scores to agree with the combined direction and at least 60% model weight in that direction. Each fraction below counts correct calls among the decisions actually made. All other eligible statements are abstentions.

| Source | Correct true calls | Correct false calls | Correct overall | Abstained |
|---|---:|---:|---:|---:|
| Controlled, Indonesian | 4/9 | 4/10 | 8/19 | 101/120 |
| Transfer, English | 4/6 | No calls | 4/6 | 13/19 |
| Transfer, French | 1/2 | 1/1 | 2/3 | 9/12 |
| Later games, English | 5/6 | 5/17 | 10/23 | 51/74 |
| Later games, Portuguese | 6/9 | 2/4 | 8/13 | 25/38 |

The rule missed the [planned minimum](V3_FOLLOWUP_PLAN.md) for both accuracy by label and coverage. At the original 90% cutoff with unanimous agreement, four main sets had no decisions. Both decisions on the remaining Portuguese set were wrong. These results do not support interpreting a high model score as confidence in someone's honesty.

## Limits and verification

The [controlled](V6.md), [transfer](TRANSFER.md) and [later game](V7.md) recordings had already been used to evaluate other models. Speakers were held out from this V3 four-channel fit. Reuse of recordings, shared productions and the limits of speaker screening prevent treating this as a new prospective study. The later Greek games lacked eligible repeated trios. The newest speech-only tables lack visual channels. We did not add either to the comparison. These tests use recorded feature tables with manually chosen windows. They do not measure performance on automatic captions, mixed speakers or ordinary interviews.

Run `python -m unittest` and `python v3_followup.py TABLE_ROOT` with the private feature tables. The [evaluation](v3_followup.py) uses the original [feature definitions](METHODS.md), compares all logits and combined scores against the original implementation within 1e-10, and outputs [aggregates](v3_followup.json). No recording, transcript, participant-level output or fitted model is distributed.
