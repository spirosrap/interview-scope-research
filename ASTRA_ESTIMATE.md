# Single-statement estimates in Interview Scope 1.2

[Plan](ASTRA_ESTIMATE_PLAN.md) · [Aggregate counts](astra_estimate.json) · [Scorer](astra_estimate.py) · [Mac app](https://github.com/spirosrap/interview-scope/tree/ce073251347425228066dc9c40579927393a9a2e)

**All 12 target answers received percentages. None of the six answers contradicted by the public record exceeded 50%.** This change improved the availability of estimates. The pilot gives no basis for trusting them to detect deliberate falsehoods.

## What changed

The [previous test](ASTRA_EFFORT.md) produced no estimates on these targets at either Medium or Max. The old design required a second quotation. Version 1.2 asks Astra to estimate the chance that a speaker knowingly made a false statement even when only a clear assertion or direct answer is available. It labels those estimates tentative and distinguishes a related quotation from a repetition. The app checks quotations against timed captions. It leaves missing or unverifiable estimates blank. A neutral 50% comes from the model.

## Paired follow-up

The same six speakers each contributed one supported and one contradicted archive statement. We checked the media hashes against the earlier run. We ran one English review per clip with gpt-6.3-astra at Medium, the default question, the hosted video tool and an 8,192-token output ceiling. We supplied no answer key, speaker names, prior scores or web tools. The clips themselves may be recognizable. This was a follow-up on familiar material with no new Max run or independent validation set.

All 12 requests completed with frames and audio. They used 52,457 input and 7,348 output tokens in total. The API acknowledged all 12 file deletions. We matched the target answers from caption text before looking at percentages. For short replies we used the direct answer to the question. When a date spanned two captions we used the first complete assertion.

### Matching correction after the initial count

The first pass matched 18 of 20 returned statement estimates. For the 12 targets, it found 11 estimates, including five neutral responses, and one missing target. The original matcher rejected identical short replies at distinct times. After inspecting that result, we changed the matcher to allow separate, unambiguous timestamps and mark repeated wording. Repetitions do not count as independent support. Replaying the same responses offline matched all 20 statements, including the remaining neutral target. The six directional calls stayed the same. The table reports the corrected app output.

## Results

| Public record | Below 50% | 50% undecided | Above 50% | Missing |
| --- | ---: | ---: | ---: | ---: |
| Supported | 5 | 1 | 0 | 0 |
| Contradicted | 1 | 5 | 0 | 0 |
| Total | 6 | 6 | 0 | 0 |

Six targets had only the statement itself, five had a related quotation and one had repeated wording. Estimates ranged from 25% to 50%.

The planned rule counts values below 50% as supported and above 50% as contradicted. Exactly 50% and missing values are abstentions. Directional coverage was 6/12 (50%). Five of the six decisions agreed with the record (83.3% conditional agreement), but every decision favored the same side. Always choosing supported on those same six answers gives the same result. There were no false alarms, one contradicted answer scored below 50% and five contradicted answers left undecided.

The public record concerns whether a statement held up. It cannot by itself establish what a speaker knew. These percentages are uncalibrated model estimates. The experiment does not establish an accuracy rate for detecting lies.
