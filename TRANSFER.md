# V6 and V5 on new game recordings

**V6 got 12 of 19 tracked English statements right, compared with 8 for V5. In French they tied at 6 of 12.** On all later statements, V6 matched the number correct from always answering true in each language. V6 raised fewer false alarms, but missed more of the answers the players revealed as false. These results do not establish a common signal of deception.

**Ελληνικά** — Το V6 πέτυχε 12/19 στα αγγλικά έναντι 8/19 του V5. Στα γαλλικά και τα δύο πέτυχαν 6/12. Στο σύνολο των μεταγενέστερων απαντήσεων, το V6 είχε τόσες επιτυχίες όσες θα είχε αν χαρακτήριζε όλες τις απαντήσεις αληθείς. Στα δύο νέα ελληνικά δείγματα οι περιγραφές είχαν δοθεί ως αληθείς στο παιχνίδι. Το V6 τις χαρακτήρισε και τις δύο ψευδείς. Δεν υπήρχαν αρκετά παραδείγματα για το εξατομικευμένο V5 στα ελληνικά.

[Plan and supplements](TRANSFER_PLAN.md) · [Models](V6_PLAN.md) · [Evaluation](transfer.py) · [Tests](test_transfer.py) · [Aggregate results](transfer_results.json)

## Same players and later answers

Ten public game videos supplied 134 excerpts from **20 players** with no known overlap with earlier studies. We checked video IDs, credits, roles, introductions and the prior English game guest list. We did not match faces or voices, and cannot rule out overlap with anonymous studies. Fourteen people from six videos had repeated complete trios. We reserved the first trio per person and tested up to two later trios. Both models received identical recordings. Personalized V5 had the reference key. V6 used only the measurements.

The primary sample keeps targets with at least eight joint voice and face observations. The all-target view includes poorly tracked segments, using the existing missing-measurement rules. The speech-only comparison has separately trained models. Each model column counts correct answers. Length includes duration and word count. The final column shows the paired V6 minus V5 difference in percentage points and a descriptive 95% interval.

| Sample | Players | Answers | Always true | V5 | V6 | V6 length only | V6 without length | Difference (95% interval) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **English tracked** | 6 | 19 | 11 | 8 | 12 | 12 | 11 | +21.1 (−10.5 to +68.2) |
| English all | 8 | 48 | 32 | 25 | 32 | 32 | 31 | +14.6 (0.0 to +31.3) |
| English speech only | 8 | 48 | 32 | 27 | 27 | 32 | 20 | 0.0 (−8.3 to +8.3) |
| **French tracked** | 4 | 12 | 7 | 6 | 6 | 7 | 6 | 0.0 (−33.3 to +14.3) |
| French all | 6 | 27 | 18 | 16 | 18 | 18 | 18 | +7.4 (−12.5 to +29.2) |
| French speech only | 6 | 27 | 18 | 14 | 16 | 18 | 16 | +7.4 (−9.5 to +23.3) |

The samples overlap. There is no combined accuracy. The intervals resample whole players in pairs across models 20,000 times, keeping training fixed. Players interact in the same production, so even these intervals can understate uncertainty. Dropping one video at a time gave a tracked English difference between 0 and +33.3 points. In tracked French, at least one omission left fewer than two people. On all later statements the ranges were +11.1 to +16.7 in English and +5.6 to +11.1 in French. Only four English and two French productions contributed to the later-answer tests.

## What changed in the decisions?

The true and false columns give correct calls divided by all calls of that label. A false alarm means a true answer called false. A miss means a false answer called true. Lower Brier scores indicate smaller mean squared probability errors. The last column shows correct calls out of all calls at the 90% threshold, with abstentions in parentheses.

| Sample | Model | True calls | False calls | False alarms | Misses | Brier | At 90% |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| English tracked | V5 | 5/10 | 3/9 | 6 | 5 | 0.2664 | 3/3 (16) |
| English tracked | V6 | 10/16 | 2/3 | 1 | 6 | 0.2305 | 0 calls (19) |
| English all | V5 | 16/23 | 9/25 | 16 | 7 | 0.2563 | 4/4 (44) |
| English all | V6 | 29/42 | 3/6 | 3 | 13 | 0.2092 | 0 calls (48) |
| French tracked | V5 | 2/3 | 4/9 | 5 | 1 | 0.3299 | 0/1 (11) |
| French tracked | V6 | 5/9 | 1/3 | 2 | 4 | 0.2661 | 0 calls (12) |
| French all | V5 | 9/11 | 7/16 | 9 | 2 | 0.2739 | 0/1 (26) |
| French all | V6 | 15/21 | 3/6 | 3 | 6 | 0.2164 | 0 calls (27) |

V6 correctly identified **3 of 16** designated false statements in English and **3 of 9** in French on the all-target samples. V5 identified 9 and 7 respectively. V6 made no 90% calls in any of the new tests. V5's few such calls cannot establish precision at that threshold. The V5 and V6 speech-only models also abstained every time.

Ordering two answers from the same person is a different task. On all later answers, V6 ranked the designated false statement above a true statement in 46/64 English and 21/30 French comparisons. V5 got 36/64 and 14/30. When asked which of the three statements in a complete round scored highest, V6 picked the designated false one in 7/16 English and 4/9 French rounds. V5 got 8/16 and 3/9. These comparisons share answers and people.

## Greek recordings

The usable adult players in the two Greek productions each had a true opening story and a true picture description. Their resolved spoken descriptions supplied no false reference. Neither the chronological nor the retrospective personalized comparison could run. We excluded guesses about the origin of an object, tasting reactions, ambiguous outcomes, altered voices and faces, and players whose adult status was unclear.

In the pre-specified single-reference supplement, the [V5 truth-only mapping](CALIBRATION.md) matched one of the two picture descriptions. V6 called both false. Both targets passed the tracking rule. The speech-only versions gave the same totals. Always choosing true got both right. These two examples show false alarms only. They give no estimate of performance on Greek false statements or of personalized V5 accuracy. We suppress two-player loss interval endpoints for privacy.

## Separate retrospective exercise

For each first trio we selected one of its two designated true answers uniformly as the reference before scoring. The remaining two answers provided one of each label. This uses the answer key to pick the reference, can reverse recording order and uses V5's truth-only mapping. It includes single-round players. The later-answer comparison above uses different enrollment and targets.

| All first-trio pairs | Players | Always true | V5 truth-only | V6 | V6 length only | V6 minus V5 in points (95% interval) |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| English | 10 | 10/20 | 13/20 | 14/20 | 10/20 | +5.0 (−15.0 to +25.0) |
| French | 8 | 8/16 | 8/16 | 9/16 | 8/16 | +6.3 (−12.5 to +33.3) |

V6 gained one correct decision in each language. On tracked targets both versions scored 10/15 in English and 6/11 in French. The English advantage over length alone on all pairs did not repeat on the later rounds. The frozen four-channel model gave face and eye movements zero weight during training. None of these comparisons supports a percentage for a person's honesty.

## Reproduction and limits

We reproduced [the previous benchmark](V6.md) byte for byte before scoring and froze the models and controls at commit `4b5529b`. We used the same 92 answers from 16 Indonesian speakers for the four-channel fit and the same 1,176 from 196 for the speech fit. No test players entered training. The plan records additions during source review. The first-trio comparison was added before scoring when we found several single-round games.

One reviewer checked the spoken or on-screen reveals. Excerpts end before the reveal. Edited cuts, short answers, background music, other people in frame, transcription errors and limited French coverage in the existing word lists can affect the measurements. We used local transcription in each language, the original [feature definitions](METHODS.md) and the [Greek tracking rule](GREEK_PLAN.md). Labels are the players' game outcomes. They do not independently establish events or intent.

The public tests use synthetic data. Empirical reruns require private tables in source order with pseudonymous group, production, round, start, end, reveal, outcome, tracking flag and the existing measurement blocks. Greek records use one row per resolved description. English and French records use three per resolved round. The evaluation checks the full V6 calculation with a second solver. No recordings, participant keys, transcripts, individual scores or models are distributed.

```sh
python -m unittest
python transfer.py "$PRIVATE/ctl.json" "$PRIVATE/el.json" "$PRIVATE/en.json" "$PRIVATE/fr.json" > rerun.json
cmp rerun.json transfer_results.json
```
