# V4 · Additional controlled recordings

The question is whether the **unchanged** paired model separates the two assigned conditions for additional speakers in the [Rahayu et al. controlled study](https://doi.org/10.5281/zenodo.17421590). This protocol was recorded before scoring the extra recordings. No new recordings or API requests for transcription are needed.

## Sample and boundaries

* Keep the original controlled table fixed. Use the same 92 answers and 16 speakers as the four-channel Greek transfer fit in [V4](WITHIN_PLAN.md). Exclude everyone with a reference in that fit from the new test, even if more of their answers become available.
* Add the half-open byte ranges [700000000, 1300000000) and [1950000000, 2850000000) of the published landmark table. These extend the two original windows with some overlap, chosen by file order and recording coverage. Drop partial recordings at range boundaries. Require continuous frame numbers from zero and agreement with WAV duration to within the larger of 150 ms and 3% at 30 fps. Verify overlaps against the old measurements. Use the original signal extraction and local speech summaries.
* **Primary sample** — speakers with no visual record at all in the old table. **Expanded sample** — also allow speakers who had some visual records but did not enter the original four-channel fit. Merge old and additional records by speaker, item and condition. The samples overlap. This is a convenience sample from the same Indonesian study. All speakers appeared in earlier speech-only experiments. It cannot establish performance on an independent study or on Greek speech.
* Use both item 1 answers only as references. Include an item from 2 through 4 only if both conditions are present, with at least eight valid face observations per recording including references. Repeat within each sample for pairs whose longer recording lasts at most 1.2 times the shorter. Never refit on a subset.

## Measurements

The main outcome is the fraction of same-person, same-item pairs ranked correctly by V4, with half credit for ties. Separately report individual decisions, label precision, false alarms, missed false answers and abstentions under channel agreement. Compare against always choosing true, the previous V3 stack, duration and word count alone, and the privileged method that requires both item 1 labels. Use the existing V4 rules without tuning.

For V4, show descriptive 95% percentile intervals for ranking, individual accuracy, each forced label's precision and the paired differences in ranking and accuracy versus the length control. Resample **whole speakers** with replacement 20,000 times per sample, using NumPy seed 20261219. Omit draws with zero calls for the relevant precision and count them. Small samples and the fixed training set limit these intervals. They are not probabilities about individuals. Check the results against the existing separate optimizer and counting code.

Only release code, methods and aggregate results. Keep the app, source-based fact checks and previous reports unchanged.
