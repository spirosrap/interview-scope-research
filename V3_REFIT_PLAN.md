# V3 with additional training speakers

Does adding more controlled training speakers reduce false alarms and improve V3? This is a retrospective comparison. We have already seen the baseline results. No new recordings or manual judgments enter this test.

1. Compare the original V3 fit with exactly one candidate. Merge the first controlled visual extension into the original input, then apply the same eligibility and training code to the expanded pool. Preserve the four channels, grouped fitting, unlabelled reference design and 0.5 cutoff. Do not tune weights, change thresholds or use model-generated labels.
2. Reuse the [later controlled cohort](V6_PLAN.md) and the [Greek replication](GREEK_PLAN.md) eligible pairs as separate primary checks. Exclude the original Greek demonstration. Use the four tracked game sets from the [V3 follow-up](V3_FOLLOWUP.md) as secondary checks. Keep the speakers used in fitting separate from each evaluation. Pass only measurements and group membership into prediction.
3. Within each set report coverage among eligible statements, false alarms, misses, accuracy, always-true hits and Brier score. Resample whole speakers for paired 95% percentile intervals using the method in compare_v6.py. Reproduce the published baseline counts before interpreting the comparison.
4. Only consider the refit for further validation if it improves accuracy and Brier score over V3 and beats always choosing true on both primary checks. Require no accuracy drop exceeding five percentage points on any secondary set. Even a pass would need a new prospective test. These labels describe assigned answers and cannot measure a person's intent.

Publish code and aggregate counts only. Keep the app and all recordings, individual statements and fitted models private.
