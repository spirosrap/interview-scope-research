# New Greek speakers · The 79.2% result did not repeat

The unchanged four-channel model matched **9 of 16** game reveals on new players in comparable two-person games. Always choosing true matched **10 of 16**. Of the seven false calls, **three** matched the reveal and **four** were false alarms. In this small sample the score offered little help in deciding which statement to doubt.

[Plan](GREEK_PLAN.md) · [Scoring and cross-check](replication.py) · [Aggregate results](replication.json) · [Bilingual report](report.html)

## Which result was tested?

The earlier **19/24** came from a comparison selected after examining several versions. It used the first complete round from each player as context, ignored the answers to that round, and made a choice on every later eligible answer. It never required a score of 90%. Here the same 92 controlled training rows, feature definitions, reference calculation, fitted procedure and threshold of 0.5 produced the original counts and Brier score before any new result was calculated. No Greek statements trained the model. The model code in [the original commit](https://github.com/spirosrap/interview-scope-research/blob/1bf1392/evaluate.py) is unchanged.

## New videos and evidence

Four additional Greek-language YouTube videos supplied 19 complete three-statement rounds from six presenters. In each round the game designates two statements as true and one as false. The scores measure agreement with those designations. They cannot establish what actually happened, or what the speaker believed. Creator credits, descriptions and player roles showed no known overlap with the earlier sample. Identity across channels could not be independently guaranteed.

The primary comparison uses two paired games with four returning players. Both videos have alternating personal stories and explicit confirmations or corrections. The two other videos introduce different tasks. One is an edited street game with a repeated host, where a correction referring to one statement appears in a later exchange. The other uses prepared science trivia. The expanded comparison adds both videos to the primary sample. It is a sensitivity check, with no claim that reading a quiz item is comparable to describing a personal event.

We reviewed the Greek audio, visible speakers and answer cues. We excluded unclear rounds, repeated sets of claims, one-off guests, heavily distorted face filters and other game formats. We fixed the private answer keys and speaking windows before extracting predictors. Only speech before the reveal was used, cropped to the speaker's side. The first three statements of each person provided context. The existing tracker required eight joint observations of voice and face on each later statement. We scored all later candidates separately to check the impact of this rule.

## Counts

| Sample | Speakers scored | Model correct | Always true | Correct true calls | Correct false calls |
| --- | ---: | ---: | ---: | ---: | ---: |
| Earlier eligible players | 4 | 19/24 (79.2%) | 17/24 | 13/14 | 6/10 |
| **New paired games, eligible** | **4** | **9/16 (56.25%)** | **10/16** | **6/9** | **3/7** |
| New paired games, before filtering | 4 | 13/30 (43.3%) | 20/30 | 9/15 | 4/15 |
| New paired games, complete eligible rounds | 2 | 4/9 (44.4%) | 6/9 | 2/3 | 2/6 |
| Expanded sample, eligible | 5 | 13/21 (61.9%) | 13/21 | 9/13 | 4/8 |
| Expanded sample, before filtering | 6 | 18/39 (46.2%) | 26/39 | 13/21 | 5/18 |
| Expanded sample, complete eligible rounds | 3 | 7/12 (58.3%) | 8/12 | 4/5 | 3/7 |

Rows overlap. Each pair of call columns gives correct decisions over all decisions of that type. The always-true comparison uses the same rows as the model. Of the 57 statements, 18 provided context and 39 were candidates. In the primary games 12 provided context and 30 were candidates. Tracking excluded 14 of those 30, leaving only three fully eligible rounds. One of the six presenters in the expanded sample had no eligible later statements.

On the primary 16, false-label recall was 3/6 and true-label recall was 6/10. Balanced accuracy was 55%. Averaging player accuracies equally gave 67.1%, but one player had just one eligible answer. The Brier score worsened from 0.181 to 0.316. A constant estimate of 0.5 would score 0.250. Requiring agreement alone produced one correct call and 15 abstentions. At both the 80% and 90% agreement cutoffs the model issued **zero** calls. Precision at those cutoffs is undefined.

## Additional diagnostics

These checks help interpret a small sample. They were not used to change the model.

* **Within the same person.** Three players had both game labels among their eligible statements. For each of the three the model gave the same decision on every eligible statement. Among all 17 within-player pairings of one false and one true statement, the false statement received the higher score just 7 times. In the original sample the count was 24/30. The pairs share statements and are not independent trials.
* **Tracking.** The median eligible clip lasted 2.72 seconds, versus 1.56 seconds for excluded clips. The 16 eligible answers are a selected subset of the game. The result remained below always choosing true when all 30 were included.
* **Review uncertainty.** One exchange contained an initially confusing response followed by an explicit correction. Leaving the entire round out reduced the primary comparison to 8/15 versus 9/15 for always choosing true. Varying which one of the four players was omitted gave accuracy from 50% to 70%.

The data do not establish a stable accuracy for new Greek speakers. A useful follow-up would require more independent players with multiple usable examples of both outcomes, longer uninterrupted speech and verified responses. Keep model selection separate from that evaluation.

## Reproduction

The [private input schema](METHODS.md) applies to the new table with two additions. Use a fresh group code for each new speaker, with no overlap with the older Greek codes. Set `format` to `pair` for the two-person games or `other` for the added formats. Include first rounds and ineligible statements. The original and new input files stay private. The script checks the original result, reproduces the new results with a second scikit-learn pipeline, and outputs only aggregates.

```sh
python -m unittest
python replication.py "$PRIVATE_TABLES" "$NEW_GREEK_TABLE" > candidate.json
python report.py --html > preview.html
```

The interactive report reads the reviewed aggregate files. The raw recordings, transcripts, speaker codes, answer keys and row-level scores are omitted from the public repository.
