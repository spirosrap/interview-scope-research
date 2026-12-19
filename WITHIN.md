# V4 · Can two answers from the same player be distinguished?

**Pairwise training helped the ranking on one Greek sample, but individual labels became less reliable.** Even when given the first round's answer key, V4 correctly labelled only 8 of 16 later statements and got five of its eight false calls wrong. The evidence does not support an individual probability of lying.

[Plan recorded before fitting](WITHIN_PLAN.md) · [Interactive report in English and Greek](report.html) · [Full aggregate results](within_results.json) · [Earlier replication](GREEK_TEST.md)

## Same players, two different questions

The later Greek paired games provided 16 eligible statements from four people. Three players had examples of both conditions. Pairing every designated false statement with each designated truth by the same player produced 17 comparisons. The 17 comparisons share statements and come from only three players. These data have already been examined in V3.

A **correct ranking** means the false statement scored higher in that pair. A **correct label** means a single answer landed on the right side of a fixed decision threshold. A model can order two statements correctly while labelling both the same way.

| Method | Correct rankings | Correct labels | Correct true calls | Correct false calls | False alarms |
| --- | ---: | ---: | ---: | ---: | ---: |
| V3 with unlabelled reference | 7/17 | 9/16 | 6/9 | 3/7 | 4 |
| V4 paired training | **9/17** | **7/16** | 4/7 | 3/9 | 6 |
| V4 using known first answers | 10/17 | 8/16 | 5/8 | 3/8 | 5 |
| Duration and word count alone | 6/17 | 11/16 | 7/9 | 4/7 | 3 |
| Always true | — | 10/16 | 10/16 | — | 0 |

All three behavioral methods identified three of the six designated false answers. The new methods flagged more truths in the process. Requiring agreement across all four channels, V4 paired training abstained on all 16 statements. The method with the first answer key made two true calls, one correct. Neither method made a false call under agreement, so false-call precision was undefined.

**Did the predictions change within a player?** V3 assigned the same label to every eligible statement for each of the three players with both conditions. That happened for two of three with paired training and zero of three with known first answers. Changing the decision more often did not improve label accuracy.

**How much does each player matter?** Giving each contributing player equal weight, correct ranking rates were 50.0% for V3, 40.3% for the paired model and 54.2% with known first answers. For the paired model, dropping a single player gave pooled results ranging from 22.2% to 64.3%. A gain of two comparisons is weak evidence. Among the three fully tracked rounds both V4 approaches picked the designated false statement twice, compared with zero for V3. This uses the game rule that exactly one of the three is false.

## Did the gains repeat?

Each cell shows correct rankings over comparisons. Greek rows compare answers within the same player. Controlled rows compare the same person on the same item. Ties earn half credit. Samples overlap and should not be added.

| Sample | V3 | V4 paired | Known first answers | Length only |
| --- | ---: | ---: | ---: | ---: |
| Later Greek games, eligible | 7/17 | 9/17 | 10/17 | 6/17 |
| Later Greek games, before tracking filter | 24/52 | 32/52 | 25/52 | 21.5/52 |
| Earlier Greek games, eligible | 24/30 | 17/30 | 22/30 | 16/30 |
| Expanded later Greek formats, eligible | 12/23 | 15/23 | 14/23 | 6/23 |
| Controlled, four channels | 31/46 | 29/46 | 29/46 | 24/46 |
| Controlled, four channels, similar duration | 9/12 | 6/12 | 10/12 | 4/12 |
| Controlled, voice and language | 350.5/588 | 358.5/588 | 289.5/588 | 337.5/588 |
| Controlled, voice and language, similar duration | 59.5/115 | 61.5/115 | 64.5/115 | 67.5/115 |

The paired model got 14 of the earlier 24 Greek labels right, compared with 19 for V3 and 17 for always choosing true. V4 did not consistently improve rankings across samples. In the larger controlled speech comparison, three paired items had exactly the same voice, language and size measurements across conditions. Both rows in every such pair remained in the same fold. Identical measurements alone do not establish whether the recordings were identical.

## Method and limits

V3 already subtracted each person's unlabelled reference mean. V4 changes what the model learns. It fits on differences between matched answers from the same training person. Each pair appears in both orders at half weight. The response score is relative to that test speaker's reserved reference mean. The secondary method uses the first-round answer key to compare each later response with the same person's earlier true and false centers. It needs a known example of each condition. The length control uses paired training with only log duration and log word count. Its single vote does not test agreement between channels.

The same four-channel source model design uses 92 controlled responses from 16 participants. The speech comparison uses 1,176 responses from 196 participants. Training folds exclude test speakers, and no Greek speaker contributed to fitting the shared model or scales. All first-round answers were excluded from scoring. The prior tracking filter and unfiltered comparisons are unchanged. See the [sources and limitations](METHODS.md) and [Greek sample selection](GREEK_TEST.md). Game reveals and assigned conditions cannot establish honesty or belief.

The [primary implementation](within.py) checks the stored V3 results. The [second implementation](verify_within.py) fits a one-direction loss using a separate optimizer, computes distances to reference centers directly and recounts rankings, complete rounds and decisions. The [synthetic tests](test_within.py) cover label leakage, shifts in personal baselines, ordering, incomplete pairs, missing features and ties.

To reproduce the numerical checks with the [private tables](GREEK_TEST.md#reproduction), run the following from the repository root. The verifier checks the published aggregates. Raw input tables remain private.

```sh
python -m unittest
python within.py "$PRIVATE_TABLES" "$NEW_GREEK_TABLE" > candidate.json
python verify_within.py "$PRIVATE_TABLES" "$NEW_GREEK_TABLE"
python report.py --html > preview.html
```

The next useful evidence would be a fresh sample with multiple independently verified answers of both kinds per participant. The [bilingual recording protocol](STUDY.md) can test that narrower question in a scripted task. It cannot establish reliability for spontaneous interviews.
