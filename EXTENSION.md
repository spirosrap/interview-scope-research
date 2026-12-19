# V4 on additional controlled recordings

**V4 got 29 of 60 individual labels right (48.3%)** on ten speakers whose movement data were entirely new. It ranked the assigned false answer higher in **15 of 30 pairs (50%)**. Both results are consistent with chance. Using just duration and word count got 35 labels right. There is no evidence here to support a truth or lying percentage for a person.

**Ελληνικά** — Σε δέκα ομιλητές με νέα δεδομένα κίνησης, το V4 ταξινόμησε σωστά 29 από τις 60 απαντήσεις (48,3%). Σε 15 από τα 30 ζεύγη ξεχώρισε σωστά την απάντηση που είχε οριστεί ως ψευδής. Από τις 41 απαντήσεις που χαρακτήρισε ψευδείς, οι 21 είχαν δοθεί ως αληθείς στο πείραμα. Η μελέτη έγινε στα ινδονησιακά. Τα αποτελέσματα δεν τεκμηριώνουν ποσοστό πιθανότητας ότι κάποιος λέει ψέματα.

## What was tested

The original four-channel fit used 92 answers from 16 speakers. None entered either test. The primary sample contains ten people with no previous visual measurements. The expanded sample adds five people with some earlier visual data who had never entered the fit. All came from the **same Indonesian experiment**, and their speech had been used in earlier speech-only work. This is a within-study extension. It cannot validate the original Greek result. [Greek sources and other studies considered](RECORDINGS.md).

We obtained 114 additional complete visual records. Four recordings cut by the byte boundaries were excluded. All complete records passed the timing rule and none duplicated a complete original record. Eighteen people outside training had some visual data, of whom 15 had a complete reference pair. Each of these 15 contributed two reserved item 1 answers and six scored answers, three per condition. Only the privileged comparison used the two reference labels.

## Main test

Ranking asks which of two answers by the same speaker for the same numbered item was assigned false. An individual decision is harder to interpret because even correctly ordered scores can fall on the same side of the decision threshold.

| Method | Pairs ranked correctly | Individual labels correct | Correct among true calls | Correct among false calls |
|---|---:|---:|---:|---:|
| V4 paired, primary | 15/30 | 29/60 | 9/19 | 20/41 |
| V3 | 12/30 | 25/60 | 10/25 | 15/35 |
| Known reference labels | 20/30 | 34/60 | 22/40 | 12/20 |
| Duration and word count | 15/30 | 35/60 | 18/31 | 17/29 |
| Always choose true | — | 30/60 | 30/60 | No calls |

V4 incorrectly flagged **21 of 30 assigned truths** and missed **10 of 30 assigned false answers**. It gave four speakers the same label for all six answers. The 95% speaker bootstrap interval was 40.0–56.7% for label accuracy and 30–70% for ranking. Relative to the length control, the accuracy difference was −10 percentage points (−20 to 0), and the ranking difference was zero (−26.7 to +26.7 points). These intervals describe sampling uncertainty across just ten speakers.

### Does agreement improve the reliability of a label?

| Require all four channels to agree | Correct among true calls | Correct among false calls | Accuracy on calls | Abstained |
|---|---:|---:|---:|---:|
| V4 paired | 2/5 | 5/8 | 7/13 | 47/60 |
| V3 | 3/5 | 2/2 | 5/7 | 53/60 |
| Known reference labels | 9/12 | 2/3 | 11/15 | 45/60 |

With agreement, V4 covered only **21.7%** of answers. Three of eight false calls were false alarms. Even the known-reference method's three false calls came from a single speaker. None of these results establishes 90% precision for both labels.

## Checks on overlapping samples

| V4 sample | Speakers | Pairs ranked correctly | Individual labels correct | Correct with agreement | Abstained |
|---|---:|---:|---:|---:|---:|
| Primary | 10 | 15/30 | 29/60 | 7/13 | 47/60 |
| Primary, similar duration | 6 | 3/7 | 8/14 | 2/3 | 11/14 |
| Expanded | 15 | 25/45 | 47/90 | 10/16 | 74/90 |
| Expanded, similar duration | 9 | 6/11 | 13/22 | 3/4 | 18/22 |

The expanded sample includes the primary sample. A duration match means the longer recording lasted at most 1.2 times the shorter. In the expanded sample the length control got 51/90 labels right. V4 got 17/32 true calls and 30/58 false calls right. Its 95% interval for individual accuracy was 43.3–61.1%. The duration-matched subsets are small and cannot establish an improvement.

## Reproduction and data quality

The [plan](EXTENSION_PLAN.md) and [evaluation code](extension.py) preceded scoring. See the [recording sources and access limits](RECORDINGS.md) and [published aggregate tables](extension_results.json). We transformed the first release of [Rahayu et al.](https://zenodo.org/records/17421590) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We excluded demographic and personality information.

The two Indonesian text tables agree on all 1,568 conditions and item numbers. Their speaker partitions match the 196 groups in the original analysis. The original audio metadata differed from measured WAV length by over 150 ms for 244 recordings, by up to 8.53 s. The [revised table](https://zenodo.org/records/24387696) was within 37.5 ms throughout. The analysis uses the WAV lengths. All recomputed voice summaries and durations matched the original V4 table. This checks file linkage and extraction. It does not verify that each participant followed instructions, that prompts were identical within item numbers or that the conditions were counterbalanced.

The public tests run on synthetic inputs. Reproducing the empirical analysis requires the [original private summaries](METHODS.md) and the extra visual summaries. Keep all input tables outside this repository.

* For each release, use its Indonesian text table and audio feature table for the metadata check. Keep the original row order for the first release. The second table is joined by filename.
* Read the two specified byte windows of the first release's landmark file. Exclude incomplete records at the edges. Use the original extraction with coordinate triples in index order, horizontal scale 16/9, face samples every second frame, pose samples every tenth frame and time normalized to actual WAV length. Align the speech mask to 20 ms bins. These alignments are approximate.
* Each additional row is keyed by `group`, `item` and `y`. The `x` object contains only the four existing blocks `face`, `eyes`, `head` and `posture`. The `q` object contains `duration`, `face`, `pose`, `samples` and `pose_samples`. Repeated measurements must match. The scorer receives only group and feature fields for each test answer.
* Refit the original four-channel model on its original training speakers only. The separate optimizer and counting routines in [verify_within.py](verify_within.py) check V4 and both controls. Resample whole test speakers, keeping training fixed, for the descriptive intervals. No model or cutoff was selected from these results.

```sh
python -m unittest
python check_conditions.py "$V1/TextDataset_Indonesian.csv" "$V2/TextDataset_Indonesian.csv" "$PRIVATE/ctl.json" \
    --audio "$V1/AudioDataset_Features.csv" "$V2/AudioDataset_Features.csv"
python extension.py "$PRIVATE/ctl.json" "$PRIVATE/additional.json" > rerun.json
cmp rerun.json extension_results.json
```

SHA-256 for the two additional byte windows in [plan order](EXTENSION_PLAN.md)

```text
751cdbf9b090eba285402c14f7e7607f27e68d26f1841ce4efc9b9ad40bcb987
149e969194e2248a9e68e1e336455866391c344e5e83cab12c654c6766bee7a4
```
