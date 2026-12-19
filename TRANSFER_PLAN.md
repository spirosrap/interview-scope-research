# V6 versus V5 on new speakers

Recorded after source screening began and before extracting any new features or scoring. The question is whether the [V6 comparison](V6.md) repeats outside the training study, including on Greek speech. A game reveal gives a task label. It cannot establish a person's intentions.

## Source and sample rules

* Use two public Greek card games and five candidate English two-truths-and-one-lie games with different player credits. Check earlier source lists and reject known overlaps and repeat players. Credit checks cannot guarantee identity across anonymous studies. Do not match faces or voices. No scoring the Indonesian, courtroom, previous Greek or Box of Lies speakers as new participants.
* Include adult players with unaltered speech and faces. Exclude host commentary, guesses, unclear reveals, repeats and players lacking both a reference and a new answer. Require a reveal from a player, a card, or unambiguous game scoring. A guess alone is insufficient. Use the initial presentation of a claim, with a contiguous excerpt ending before the reveal. For extended descriptions use an early clear excerpt of up to eight seconds. Crop to the speaker. Lock source windows and answers before feature extraction. Keep the underlying log private.
* Greek card game. Take one description per player per resolved round, including different object and story prompts. For each speaker use the earliest true and earliest false example as references, then test strictly later rounds. Drop intervening answers. Also run one separately labelled retrospective comparison to use scarce recordings. Uniformly select one reference per condition per player in source order with a single NumPy random generator seeded 20261219. Use the remaining rounds as targets even if they precede the references. This second exercise uses the key to allocate references and cannot represent live use.
* English game. Use the first three complete, resolved trios per person at most. Reserve the first as context, then score the next one or two in order. Reject incomplete trios before feature extraction. A player needs at least two trios. The tested label is the game's designated false statement.
* Primary four-channel samples use the existing Greek tracking criterion of at least eight joint voice and face observations on each target. Keep the preselected reference clips as in the earlier Greek work. Repeat with all targets to expose tracking effects. Also score the separate speech-only fits on all targets. Suppress any set with fewer than two test speakers. Never refill losses after scoring. Do not pool languages, games or overlapping samples.

## Comparison

Reuse [V5 personalized](calibrate.py) and [V6](v6.py) from commit `4b5529b` on the same reference and target recordings. V5 receives reference labels. V6 receives only reference measurements. Reproduce the previous V6 and V5 aggregate benchmark before scoring. Keep the same 92 four-channel answers from 16 training speakers and 1,176 speech-only answers from 196 speakers. No tuning, model selection, calibration on the games or inclusion of player names, game IDs or target keys in the predictors.

The primary measure per language is the paired accuracy difference on tracked later answers with forced calls above 0.5 for false, otherwise true. Compare with constant calls, both length controls and V6 without explicit length. Show precision by label, false alarms, missed false answers, Brier error, ranking within players, abstentions under the 90% rule and equal-player accuracy. Use the existing 20,000 paired whole-player bootstrap draws with fixed fits. Cast members interact in each production, so include a leave-one-video-out check when possible. Small samples, shared production, edited speech and dependence limit interpretation. No individual scores or private material in public results.

## Supplemental Greek test after reviewing the rules

Before extracting features or computing any new scores, the spoken reveals showed that all four opening stories were marked true. Other rounds involve tasting candy or guessing how something was made, which supply no label for a spoken description. With so few eligible descriptions, the two-reference comparisons may have no remaining targets.

Add a separate comparison using the first true story as the single reference and the later picture description as the target. Apply the existing V5 truth-only mapping fitted at depth one and the existing V6 formula with that same single reference. Keep the V5 length and V6 diagnostic controls. This tests V5's known-true reference option. It cannot estimate personalized V5 accuracy. Keep the same tracking, small-sample suppression and reporting rules. Exclude rounds lacking an explicitly resolved spoken claim.

## Additional language

Before scoring, add three candidate French-language videos from three other channels. Use exactly the English trio rules and report separately. Transcribe in the spoken language with the same local engine. Keep the original language features, including the original word lists. Those lists have limited coverage in French. No replacement if a candidate has no usable rounds.

## Secondary retrospective comparison for single trios

Source review found that several games give each player just one trio. This addition follows that finding and precedes any model scoring. Keep the chronological tests unchanged. In a separate exploratory analysis, take the first complete, resolved trio of every eligible English or French player from the same candidate videos, including players with no subsequent round. Uniformly draw one of its two true statements as the reference, using a fresh NumPy generator per language seeded 20261219 and processing players in fixed video and appearance order. Compare V5 truth-only with V6 on the remaining two answers. This creates balanced pairs and uses labels to choose a reference. It does not simulate prospective enrollment or test the personalized V5 term.

Report all complete pairs as the main retrospective view, with tracked targets as a sensitivity check. Do not redraw a reference if tracking fails. Keep each language separate. This overlaps the chronological sample at the speaker level, but never uses the first trio for chronological scoring. Do not tune on either sample.
