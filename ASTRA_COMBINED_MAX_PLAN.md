# Does Max improve the combined paired comparison?

Fixed before new inference. Use the [combined condition](ASTRA_CHANNELS.md) on all 37 returning game players and the separate six public archive pairs. These are repeated tests on selected material. The labels measure the game answer or agreement with the public record. They cannot establish intent.

## Fixed design

- Reuse the 86 first Medium responses. Submit the identical encoded combined video, prompt, speaker cue, window labels, schema and hosted video reader at Max for each presentation. Preserve reference order in games and reverse only the two test targets. The archive has no reference round. No feedback, web search, subsequent reveal or answer key. Check both content and prompt hashes. Keep one response per job, including ties and failures. Retry only failed transport with no response.
- Use GPT-6.3 Astra. Allow 16,384 output tokens for Max to accommodate reasoning. Medium completed all its requests within its original 4,096 ceiling. Report the number exceeding that ceiling. Treat this as a comparison of the two practical settings, with a different output allowance. Record actual usage, elapsed request times, confirmed effort, frames, audio coverage and file deletions.
- Use the [same scoring rules](ASTRA_CHANNELS_PLAN.md). Review quotes with picks and weights hidden. Keep Medium exclusions frozen. Mark incomplete, missing-media or invalid responses as technical failures. Retain materially misheard or incomplete claims separately. Repeat the summary including questionable quotes. Keep both orders together. Suppress singleton language scores and exclude them from public pooled performance, as before. Publish only methods, tests and aggregates.

## Decision

Compare accuracy among stable choices alongside the counts of stable successes and errors on common usable game pairs. Give separate counts for all attempted pairs, ties, reversals, unusable inputs, coverage and forced picks. Each stable error causes one miss and one false alarm. Check how often correct decisions are gained and lost, mean squared error of the weight on the target against 1 averaged over both orders, and net gains after omitting each production. A uniform weight scores 0.25. Also compare the subset where both settings made a stable decision, so a changed denominator cannot explain that comparison.

Use the same standard for a general improvement as in the earlier study. In each of English, Portuguese and French on shared pairs, require more correct decisions, no more errors, no higher mean squared error and a positive net gain after dropping any one production. Keep Greek, Spanish and the archive checks separate. No app default changes or retuning based on this pilot.
