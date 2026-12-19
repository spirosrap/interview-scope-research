# Combined video comparison at Medium and Max

**Max got two more game pairs right, with the same number wrong.** The gain varied across languages and missed the [predefined criteria](ASTRA_COMBINED_MAX_PLAN.md). On the public game sample, accuracy among stable decisions went from 56.0% to 59.3%. Max used 5.30 times as many tokens across games and archive combined. The installed app still defaults to Medium.

**Ελληνικά.** Στα οκτώ ελληνικά ζευγάρια το Medium έδωσε τέσσερις σωστές και δύο λανθασμένες επιλογές, ενώ το Max έδωσε τρεις σωστές και δύο λανθασμένες. Το Max άλλαξε επιλογή δύο φορές όταν αντιστράφηκε η σειρά προβολής. Και οι δύο ρυθμίσεις παρερμήνευσαν την ίδια ελληνική δήλωση. Η μικρή συνολική βελτίωση στο παιχνίδι δεν αποδεικνύει αξιόπιστη ανίχνευση ψεύδους.

[Study plan](ASTRA_COMBINED_MAX_PLAN.md) · [Combined prompts](astra_channels_prompts.json) · [Aggregate results](astra_combined_max.json) · [Scorer](astra_combined_max.py) · [Synthetic tests](test_astra_combined_max.py)

## The comparison

We matched each new Max request to a saved Medium request from the [combined study](ASTRA_CHANNELS.md). We verified the hashes of the video bytes and prompt, kept the same output schema and checked the reasoning setting returned by the API. Both settings used GPT-6.3 Astra, the hosted video reader and no search. Both could consider words and delivery. Medium had a 4,096 output token allowance. Max had 16,384 so it could finish longer reasoning. The comparison includes that difference and variation between requests. It cannot isolate reasoning effort alone.

For each game player, Astra saw an earlier labeled true example and an earlier labeled false example. It then picked which of two different statements was marked false in the game. A separate request reversed the targets and kept the references fixed. The model received no answer key or feedback. The six archive pairs had no reference round. Each person counts once.

## Games

All 37 previous game players were tested. Public performance tables cover 36. We exclude one singleton language from both the tables and the pooled totals so its result cannot be recovered by subtraction. All requests are counted in the usage table.

| Effort | Set | Right | Wrong | Ties | Flips | Unusable | Accuracy | Forced | Weight error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Medium | All | 14 | 11 | 0 | 9 | 2 | 56.0% | 37/68 | 0.25585 |
| Max | All | 16 | 11 | 0 | 7 | 2 | 59.3% | 39/68 | 0.23612 |
| Medium | Shared | 14 | 11 | 0 | 9 | 0 | 56.0% | 37/68 | 0.25585 |
| Max | Shared | 16 | 11 | 0 | 7 | 0 | 59.3% | 39/68 | 0.23612 |

- **Accuracy** counts only consistent choices, where both orders gave the same answer more than 50%. Each wrong choice is one false alarm on a true statement and one missed false statement.
- **Ties** include any 50/50 response. A **flip** means the two orders favored different statements. **Unusable** means a material transcription or technical issue affected at least one order. Shared pairs were usable at both settings.
- **Forced** includes guesses on usable requests, including ties. The denominator counts repeated presentations. **Weight error** averages the squared distance of the weight on the designated answer from 1 over both orders of each complete pair. Lower is better. Equal weights score 0.25.

Both settings made a stable choice on 23 pairs. They both got 12 right and 10 wrong. Max corrected one Medium error. It never reversed a correct Medium choice on this subset.

Including questionable transcripts gives Medium 14 correct and 13 wrong, Max 16 correct and 13 wrong.

## Languages

Medium and Max columns show correct / wrong decisions across all attempts. The remaining columns compare shared usable pairs. Gains are newly correct pairs and losses are previously correct pairs that Max no longer got right. The arrows go from Medium to Max. The last column shows the range of gains minus losses after omitting one production at a time.

| Language | Pairs | Medium | Max | Shared | Gains / losses | Errors | Weight error | Net after omission |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| English | 9 | 4 / 2 | 4 / 1 | 8 | 1 / 1 | 2 → 1 | 0.2553 → 0.2220 | -1 to 1 |
| Portuguese | 9 | 3 / 2 | 5 / 3 | 9 | 2 / 0 | 2 → 3 | 0.2456 → 0.2250 | 1 to 2 |
| French | 6 | 1 / 4 | 1 / 4 | 6 | 0 / 0 | 4 → 4 | 0.3153 → 0.3092 | 0 to 0 |
| Spanish | 4 | 2 / 1 | 3 / 1 | 4 | 1 / 0 | 1 → 1 | 0.2224 → 0.1752 | 0 to 1 |
| Greek | 8 | 4 / 2 | 3 / 2 | 7 | 0 / 1 | 2 → 2 | 0.2379 → 0.2388 | -1 to 0 |

Max gained four stable successes and lost two across the 34 shared public game pairs. The net gain stayed positive when we left out any one production. Weight error fell from 0.25585 to 0.23612. That is encouraging for this sample, but the result fell short of the rule requiring gains in every primary language without extra errors. English and French had no net gain in correct decisions. Portuguese gained two and made one extra error. Spanish gained one, while Greek lost one. None of these speakers was new to the experiment. Language, production and game format are intertwined here.

## Public archive

| Effort | Set | Right | Wrong | Ties | Flips | Unusable | Accuracy | Forced | Weight error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Medium | All | 6 | 0 | 0 | 0 | 0 | 100.0% | 12/12 | 0.04347 |
| Max | All | 6 | 0 | 0 | 0 | 0 | 100.0% | 12/12 | 0.01561 |

Both settings picked the contradicted claim in both orders for all six archive speakers. Max had lower squared error, but there were no additional correct choices available. Wording, recognition of famous footage and the contrast between denials and admissions can all help. Picking a contradicted statement does not establish that the speaker knew it was false.

## Usage and checks

| Metric | Medium (reused) | Max (new) |
| --- | ---: | ---: |
| Responses | 86 | 86 |
| Input tokens | 840,367 | 4,215,814 |
| Output tokens | 40,379 | 450,172 |
| Reasoning tokens within output | 1,420 | 345,977 |
| Total tokens | 880,746 | 4,665,986 |
| Outputs over 4,096 tokens | 0 | 55 |
| Frames including repeated reads | 5,712 | 20,650 |
| Median elapsed seconds | 28.35 | 163.78 |
| Technical failures | 0 | 0 |
| Flagged transcriptions | 4 | 4 |
| Acknowledged deletions | 86 | 86 |

All 86 new responses confirmed Max and returned audio and frames in the required windows. We checked the quoted targets without the predictions. Both settings had the same two unusable game pairs. An English nickname was unclear, and the Greek word for nail polish was misheard as the word for bone. Each appeared in two orders. The transcript check affects both settings equally.

Median time covers uploading and receiving a response. Calls overlapped, so the medians are per request and can vary with load. Max exceeded the older output allowance on 55 of 86 requests. Token counts include the video reader and do not establish an exact bill. The API acknowledged all new upload deletions.

The public counts omit the recordings, source IDs, claims, responses, keys and individual results. With the private input described in the module, run `python astra_combined_max.py PRIVATE_TABLE`. For synthetic checks run `python -m unittest test_astra_combined_max`.
