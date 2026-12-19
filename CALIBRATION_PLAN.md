# V5 · Does a personal answer key improve calibration?

This plan precedes scoring V5. The controlled and Greek answers have already been analyzed in V4. Treat this as exploratory reuse. No MDPE recording enters this test. No changes to the app or fact checker.

## Main comparison

On the [extension](EXTENSION.md) primary sample, test whether adding the direction learned from one labelled pair per person lowers mean squared probability error (Brier score) compared with using the same two references without labels. The target is the study's assigned false condition. The primary contrast is personalized minus unlabelled Brier, where negative favors personalization. Report a paired, descriptive 95% percentile interval from 20,000 whole-speaker resamples with NumPy seed 20261219. Keep the training data fixed. Also compare against constant 0.5 and against answer length. The outcomes are not estimates of private intent.

Keep the original four-channel model training sample of 16 people, the ten primary test speakers and the expanded set of 15, including those ten. No one in the test set enters model or probability fitting. For the main comparison reserve both item 1 recordings, then score items 2–4. Repeat on the expanded set and the primary subset of pairs whose lengths differ by no more than a factor of 1.2.

## Predictors and probability fitting

Use the same V4 paired direction, training scales and feature blocks. For each speaker and reference depth, pool the first k reference items. No scored item may also be a reference for that speaker. Use five speaker-disjoint inner folds of the training speakers to produce out-of-fold scores for fitting each probability mapping. Fit the underlying directions again on all training speakers for testing. As in V4, paired training differences always use items 2–4 centered on item 1. Only training speakers supply these differences.

* **Unlabelled** uses the V4 signed margin centered on the person's reference mean with labels hidden.
* **Personalized** adds V4's channel-averaged projection along the difference between that person's assigned false and true reference centers. Its reference labels must be known independently. Also test that projection alone.
* **Truth-only** uses the shared direction centered only on designated truthful references, with no false examples supplied at enrollment. This approximates an interview with trusted warm-ups.
* **Length** uses the V4 paired duration and word-count margin with unlabelled centering.

For each mapping apply inverse hyperbolic sine to the input margins, standardize using only the inner held-out training scores and fit logistic regression with an intercept and the same L2 penalty of 10. No tuning or model selection on the evaluation data. For depth k, the calibration fit uses only training targets after k from speakers with all k reference pairs. Predicted probabilities are experimental scores on this design.

## Secondary checks

* Compare one, two and three reference pairs on the **same item 4 answers** from the ten primary test speakers. Only item indices determine the split. Do not interpret them as verified chronology.
* Repeat the one-pair comparison for voice and language on all 196 controlled speakers with five outer speaker-disjoint folds and the same five-fold inner procedure. This sample includes the visual study and is a different model.
* Transfer the depth-one four-channel mappings unchanged to the later Greek paired games. Reserve each player's first complete round, using the reveal for the labelled comparisons only. Report the same 16 eligible later answers as V4 and a sensitivity check on all later answers from those games. The game designates one false answer per three statements. Compare with 1/3 as a fixed baseline and always choosing true. Do not fit or adjust the mappings on Greek outcomes.
* Report Brier score, same-speaker ranking with half credit for ties, both labels' precision and errors, and decisions at 0.5 (ties go to true). Also abstain unless either score reaches 0.90. Include call counts and coverage. Record average predicted and observed frequencies in fixed fifths. Use the V4 pairing rules for controlled and Greek comparisons. Check speaker separation, reference use, the depth-one V4 margins and probability fits with an independent calculation.

## Future MDPE evaluation

The [published interview protocol](https://arxiv.org/html/2407.12274v1) describes three truthful warm-ups followed by 21 prompts including nine assigned false answers. After approval, check the actual labels and any exclusions, freeze the cohort and evaluate truth-only transfer with all three warm-ups. Compare to predicting 9/21 for complete interviews. The two-condition method needs additional labelled reference material. It cannot use an answer under test to obtain that label. Review all processing and publication permissions first.
