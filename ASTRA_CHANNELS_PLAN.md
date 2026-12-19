# Does adding delivery improve paired choices?

Plan fixed before making new predictions. Reuse the exact roster, time windows, reference labels and target orders from [the previous game comparison](ASTRA_TRANSFER.md), including its speaker correction. All 37 people have been seen before. Also rerun the six [public archive pairs](ASTRA_PAIRS.md) separately. These are development checks on selected footage. The outcomes are game assignments and agreement with a documented record. Neither establishes intent.

## Conditions

1. Retain the previous video results with instructions to disregard behavioral cues as a historical comparison. Those requests had access to the sound and pictures.
2. Words alone. Supply plain local transcriptions of the game excerpts without video, timing or delivery instructions. Fix them before the text runs. Use the existing archive caption results.
3. Behavior alone. Show the same windows with speech replaced by locally generated tones following the estimated pitch and amplitude envelope, including gaps. Mask visible answer captions. No transcript, target description or original audio. Ask for visible facial, posture, gesture and vocal timing comparisons. Disallow lip reading, visible text, recognition and outside knowledge. This reduces leakage but video can still convey context.
4. Combined. Use the same visuals as condition 3 with the original speech. Explicitly allow delivery, expressions, gestures and vocal signals alongside linguistic comparison. Inspect quotes for wrong targets.

Rebuild game files from the retained replay segments, including one earlier true and one earlier false example per player and one-second gaps. Keep the reference order fixed. Reverse the two targets in an independent request. Archive pairs have two targets and no labeled examples. Use the earlier claim descriptions only where language is available. Identify the respondent by screen position or clothing when needed. Withhold the target labels, source names, URLs, prior scores and later reveals. No web tools. GPT-6.3 Astra at Medium with a 4,096 output limit. Keep the first response, including neutral weights. Retry only transport failures with no received result. Request deletion after each upload. Keep individual data private.

## Evaluation

- Require both target orders to favor the same answer above 50% to count a stable choice. Report correct, wrong, ties, order reversals, unusable, stable coverage and conditional accuracy. Each stable error produces one false alarm and one miss. Separately count both forced picks including 50/50 guesses. Two presentations are one speaker.
- Check input and modality coverage in every window. Missing media, unusable outputs and materially misheard or misattributed targets count as unusable. Review quotes without scores. Track missingness separately and also show a sensitivity analysis retaining questionable transcriptions. Technical failures remain unusable.
- Primary comparisons are combined versus words and combined versus previous on common usable pairs. Compare stable gains, losses, errors and mean squared error of the weights on the designated answer against 1, averaged over orders. Equal weights score 0.25. Compare behavior with words as well. Show results by language and pooled descriptive counts for the reused games, suppress individual results for singleton languages. Keep the archive separate.
- Retain the earlier standard for an improvement. In English, Portuguese and French separately, require more stable correct answers, no more stable errors, no higher mean squared error and a positive net gain after dropping any one production, versus both controls. Report game and archive results even if they disagree. No tuning on outcomes or app default changes based on this pilot.
