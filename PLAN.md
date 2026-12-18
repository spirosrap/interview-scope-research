# V3 evaluation plan

Written before running V3 on the existing feature tables. The same sources were explored in V1 and V2. This is an internal plan for an exploratory comparison, without independent preregistration.

## Decision

Can agreement among separate models achieve at least **90% precision for each issued label** while allowing abstention? Measure coverage separately. A desirable pilot range would be 10–20% or more if precision holds. Score means the fitted estimate of the assigned false condition. A candidate requires a score at least 0.90 or at most 0.10 and all base decisions strictly on the same side of 0.50 as the ensemble. A tie abstains. Also tabulate agreement alone, agreement at 0.80, and forced choices at 0.50. These diagnostics cannot replace the primary rule. No calls means undefined precision.

For each rule count calls, hits, unique groups and precision separately by predicted label. Report abstentions, coverage, and how often a designated truth was flagged false. Show mean squared probability error (Brier score) across all rows, including abstentions. Descriptive uncertainty uses 5,000 whole-group bootstrap draws over the held-out predictions. Omit precision intervals with fewer than ten contributing groups or no observed variation in correctness. Bootstrap intervals do not capture model refitting or selection.

No pilot result authorizes a person-level label. Before considering even a task-specific use, require a frozen rule tested on fresh, independently verified recordings from the target setting, with a lower confidence bound above 90% for each label, a documented sampling design, and evidence against shortcuts. A staged task alone cannot establish accuracy for real interviews.

## Models

* Separate regularized logistic regressions for voice, language, face with eyes, and head with posture. Exclude the explicit length block. Voice and language alone use two votes. The channels may share information. Never multiply their probabilities as independent evidence.
* Within each outer training split, use four group-disjoint inner folds to generate raw decision scores. Fit a logistic combiner on those out-of-fold scores and then refit base models on all outer training groups. Test on the untouched fifth of groups. Repeat for five outer folds. Use shuffled GroupKFold, seed 20261219 at both levels. Group by person or trial case. Fit medians, scaling and balanced base models inside each training split. Use inverse L2 strengths C of 0.1 for bases and 1 for the unweighted combiner. Do not tune cutoffs or select weights with the test results.
* Primary personal reference uses the designated truthful answer to item 1. Exclude both item 1 rows from scoring. Subtract reference features from each later answer. Compare the same rows with no reference and with both unlabelled item 1 recordings averaged. Use log duration and log word count alone as a shortcut control. For the latter, agreement has only one vote.
* Keep the previous paired eligibility rules and repeat scoring on the subset of same-item pairs with longer duration at most 1.2 times shorter duration. Do not refit for this subset.

## Sources and transfer

1. Rahayu et al. controlled assignments. Test items 2–4 in complete within-person, within-item pairs. Require at least eight face samples for both references and both answers in the visual subset. Score voice and language on the larger sample. The two samples overlap.
2. Michigan courtroom clips. Use previously eligible clips with case grouping, absolute measurements only. The outcome labels are proxies.
3. Greek games. Refit the complete source pipeline with inner group splits on the source only. Test the controlled personal models on eligible returning speakers after excluding their whole first round. For the designated reference use the two first-round answers revealed as true. Compare unlabelled and no-reference models on those same later statements. Also transfer the absolute trial model to all eligible Greek statements. No fitting, recalibration or threshold selection on Greek answers. Game reveals are self-reports.
4. Prepare a separate Greek and English controlled pilot with randomized tasks, multiple truthful references, balanced answer content and repeatable timing. Do not pool new participants with the above or treat simulated tests as data.
