# V6 · A new formula and a held-out comparison with V5

This plan precedes any V6 scores. The original controlled cohort, speech-only recordings, Greek games and English dialogues were examined before designing this model. The main check uses additional controlled speakers with no previous visual measurements. The same study supplied their speech for earlier speech-only work. This is a new four-channel test within one study. None of those speakers enter either four-channel fit.

## Why change the formula?

In the original 16 training speakers the assigned false answer was shorter for all 16 item 1 reference pairs and longer for all 15 complete item 4 pairs. A single coefficient on length can miss that pattern. In V5, using a speaker's first answer key added little, and the length control often matched or beat the combined model. Learn the contribution of each signal from held-out training speakers, keep length explicit and test whether the other inputs add anything.

## Freeze before scoring

Use the same 92 training answers and 16 training speakers as V5 for every four-channel comparison. Keep item 1 only for the speaker baseline. Neither the question number nor any scored response label, identity, dataset name or class prevalence from the test sample is a predictor. Use the same reference recordings for V5 and V6. Only V5 personalized sees their labels.

1. For each of V5's blocks (voice, language, face and eyes, head and posture), subtract the mean of that speaker's available reference measurements. The fifth block contains log duration and log one-plus-word-count, both raw and relative to the reference. For speech-only tests omit both visual blocks.
2. Within each training fold, subtract each column's training median, scale by interquartile range divided by 1.349 (fall back to standard deviation, drop constants), fill missing standardized values with zero and clip at three units in each direction. No population statistics come from test answers.
3. Fit two kernel ridge predictors per block to the assigned signs (false +1, true −1). Use a linear kernel divided by active column count and a Gaussian kernel exp(−squared distance / median positive training squared distance). Use ridge penalty 10 for each. A block with no variation contributes zero.
4. Obtain out-of-fold margins using the same five training speaker folds as V5. Standardize these margins by their out-of-fold means and standard deviations with a 0.05 scale floor. Bound the standardized inputs to ±3. Learn nonnegative combination weights and a free intercept by minimizing summed logistic loss plus five times the sum of squared weights. A channel that generalizes in the wrong direction can receive zero weight. Refit the base predictors on all training speakers and apply the fixed combination. Use the sigmoid as a study-condition score.
5. Fit two diagnostics on the same folds with that same method. One removes the length block, the other uses only that block. Removing explicit length does not remove all indirect timing cues. The primary formula always uses all available blocks. No choosing among versions on the test set.

## Primary test

Use [Rahayu et al., release 1](https://zenodo.org/records/17421590). From the published landmark table take the half-open byte windows [2850000000, 3650000000) and [4400000000, 5500000000), chosen by file order and recording coverage. Exclude all speakers with any visual record in the two prior tables. Apply the [same extraction, alignment, tracking and complete-pair rules](EXTENSION_PLAN.md). Exclude boundary fragments. Require both item 1 references. Evaluate all complete pairs in items 2–4, then repeat for durations within a factor of 1.2 and for each item separately. No results-based stopping or retries with different windows.

The main outcome is the difference in forced accuracy of V6 minus V5 personalized on identical answers. Higher is better. Also compare probability error (Brier score, lower is better), label precision, missed false answers, false alarms, paired rankings and 90% coverage. Use a 0.5 decision threshold with ties going to true. Abstain on scores strictly between 0.10 and 0.90 for the separate selective test. Compare with constant calls in each direction, V5 length alone, V6 length alone and V6 without size. Report paired 95% percentile intervals with 20,000 whole-speaker resamples, seed 20261219, holding the training set fixed. Distinguish an observed gain from a clear advantage over zero and from evidence that goes beyond length.

## Reuse checks

* Reproduce the V5 [controlled and Greek](CALIBRATION.md) and [English dialogue](DIALOGUE.md) main results. Compare on the original extension primary and expanded samples, matched durations, Greek paired games (16 tracked and all 30), and verified English dialogues with their original references. Greek and English use the original same-player ranking rules. No changes for game prevalence.
* Repeat on 1,176 speech-only answers across the original 196 speakers with the same five outer speaker folds for both formulas. Test the same duration rule and verified English speech transfer. These samples overlap other checks. Do not pool the studies.
* Check group separation, label blindness, the fitted equation by a separate numerical calculation and the aggregate counts. Keep per-answer data, outputs, models and all media private. No change to the app or its factual claim checker. No individual honesty probabilities.
