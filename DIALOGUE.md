# V5 on Box of Lies

The personalized four-channel model matched **7 of 17 annotations (41.2%)** from eight guests. Always choosing the more common label, false, matched 12 of 17. The speech-only version matched 19 of 36 (52.8%) from twelve guests. **Neither personalized model made a call at the 90% cutoff** in these two tests.

**Ελληνικά** — Η εξατομικευμένη μέθοδος με τέσσερα κανάλια συμφώνησε με τις ετικέτες του παιχνιδιού σε 7 από τις 17 περιπτώσεις. Η μέθοδος που χρησιμοποιεί μόνο φωνή και γλώσσα συμφώνησε σε 19 από τις 36. Τα δείγματα διαφέρουν. Τα αποτελέσματα δεν δείχνουν πόσο πιθανό είναι να λέει κάποιος ψέματα.

[Plan](DIALOGUE_PLAN.md) · [Source check](dialogue_source.py) · [Evaluation](dialogue.py) · [Aggregate results](dialogue_results.json)

## What the labels mean

We used the [University of Michigan Multimodal Dialog Deception archive](https://web.eecs.umich.edu/~mihalcea/downloads/multimodalDialogDeception.zip) and the original public videos listed by its authors. Both were accessible without contacting anyone. This is a separate English-language collection from the Indonesian training recordings and Greek evaluations. No MDPE data were used.

In [Soldner, Pérez-Rosas and Mihalcea (2019)](https://aclanthology.org/N19-1175/), a guest or host describes a hidden object and the other player guesses whether the description is accurate. The release's README explains that the annotators defaulted to deceptive unless the spoken description supported a truthful label. The label can extend to banter and pauses within an interval. It does not establish a person's intent. The guests chose their behavior in an edited game, unlike an experiment assigning a condition to each answer.

## What reached the test

We matched all 25 annotation titles against the public playlist. Two appearances were split across two files each. We excluded the recurring host. Screening for one example per label and a later utterance left 96 candidate intervals from 12 guests in 14 videos. We compared the authors' transcripts with local English speech recognition. At least one normalized word matched in 84 intervals. This is a loose timing check. It cannot rule out audience noise, cuts, voice overlap or short offsets.

We checked the guest's visibility at five points in each interval and tracked the guest side of the frame. The four-channel test required both the word check and sufficient face and pose tracking. Its 53 qualifying intervals yielded 16 reference answers and 17 test answers. The other 20 fell before the reference cutoff or belonged to guests without usable later answers. The speech test reserved 24 of 84 qualifying answers and excluded a further 24 before the cutoff. Selection depends on having both types of reference answer. Short statements in the same conversation can concern the same object.

## V5 results

The table gives correct decisions when forced to choose and the Brier score, a measure of probability error where lower is better. The two tests use different samples, so the difference between their accuracies cannot isolate the value of video.

| Method | Four channels, 8 guests | Brier | Voice and language, 12 guests | Brier |
|---|---:|---:|---:|---:|
| V5 personalized | 7/17 | 0.2768 | 19/36 | 0.2635 |
| Same references, labels hidden | 7/17 | 0.3005 | 20/36 | 0.2614 |
| Personal direction alone | 8/17 | 0.2729 | 18/36 | 0.2462 |
| Truthful reference only | 8/17 | 0.2841 | 21/36 | 0.2262 |
| Duration and word count | 12/17 | 0.2588 | 22/36 | 0.2640 |
| Constant 0.5, ties go to true | 5/17 | 0.2500 | 13/36 | 0.2500 |
| Always choose false | 12/17 | — | 23/36 | — |

* **Four channels.** Of six false calls, four matched the label and two were false alarms. Of eleven true calls, three matched. The model missed eight of twelve false labels. It ordered two of five comparable pairs correctly. Only three guests contributed those pairs.
* **Voice and language.** Of fourteen false calls, ten matched and four were false alarms. Of 22 true calls, nine matched. The model missed 13 of 23 false labels. It ordered 10 of 18 pairs correctly across five guests.
* **Effect of personal labels.** The primary Brier change was −0.0237 with a descriptive 95% whole-guest bootstrap interval from −0.1723 to +0.0559. The speech change was +0.0021 (−0.0015 to +0.0077). Both intervals include zero. The four-channel point estimate improved over hidden labels but remained worse than a constant 0.5.
* **Abstention.** At the 90% threshold the main personalized model abstained on 17/17 and 36/36 respectively. Its precision at that threshold is unknown. The direction-only alternative made one correct four-channel call. One call cannot establish reliability.

## Sensitivity checks

| V5 personalized | Guests | Correct | Always true | Always false |
|---|---:|---:|---:|---:|
| Four channels, only later objects | 2 | 2/5 | 1/5 | 4/5 |
| Speech, only later objects | 5 | 11/19 | 6/19 | 13/19 |
| Four channels, word check removed | 9 | 8/19 | 6/19 | 13/19 |
| Speech, word check removed | 12 | 25/44 | 15/44 | 29/44 |

Later objects are a stricter check against learning the episode's context. There were too few to draw a firm conclusion. Removing the word check also changes which references come first. The four-channel personalized model then made one call at 90%, which matched. These checks overlap the main samples.

## Reproduction

Use the private [V5 feature tables](CALIBRATION.md) and the dialogue table described below. The [sampling plan](DIALOGUE_PLAN.md) fixes the thresholds. The original V5 models and thresholds were reconstructed from the same controlled inputs. No game outcomes were used to fit parameters. A second optimizer checked the test margins and probability mappings. Separate checks verified chronological enrollment, matching labels, count totals and the primary uncertainty interval in each view.

* The archive checker parses ELAN timing in milliseconds and checks its SHA-256 digest. It joins titles split across parts and verifies a one-to-one mapping with the private speaker groups.
* Each private interval has group, part, turn, start and end times in seconds, the published binary condition, and the [existing feature blocks](METHODS.md). The quality fields include duration, valid face and pose counts, the number of five samples in which the guest's face was visible, and the local word match. Visibility is a human review step. The public data do not include those private reviews.
* The input used the left 60% of the image, 15 face and three pose samples per second, mono 16 kHz speech, supplied English transcripts and Whisper large-v3-turbo for the word check. Only the first eligible reference of each class was reserved per guest. All targets followed both references. A later object means a guest turn strictly after both reference turns.
* The public output excludes participant-level measurements, media, transcripts, links to individual clips and score bins that could reveal single answers.

```sh
python -m unittest
python dialogue_source.py "$PRIVATE/box.zip" "$PRIVATE/dialogue.json"
python dialogue.py "$PRIVATE/ctl.json" "$PRIVATE/dialogue.json" > rerun.json
cmp rerun.json dialogue_results.json
```
