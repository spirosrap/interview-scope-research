# Can we reach 90% accuracy by asking Astra to be more selective?

**No rule reached 90% on more than two game pairs.** When all four reasoning levels agreed across both playback orders, they were right 12 times and wrong eight times. Raising the minimum weight to 90% left zero decisions at every level. These results measure agreement with game labels. They cannot establish how often a person deliberately deceived anyone.

**Ελληνικά.** Όταν και οι τέσσερις ρυθμίσεις συμφώνησαν και στις δύο σειρές προβολής, πέτυχαν 12 σωστές και 8 λανθασμένες επιλογές στο δημοσιευμένο δείγμα. Με ελάχιστο βάρος 90% καμία ρύθμιση δεν έδωσε απόφαση.

[Diagnostic plan](ASTRA_CONFIDENCE_PLAN.md) · [Four-level comparison](ASTRA_LEVELS.md) · [Aggregate counts](astra_confidence.json) · [Scorer](astra_confidence.py) · [Tests](test_astra_confidence.py)

## Why the same mistakes recur

All four settings use the same model, video and prompt. Each player supplied just one earlier example of each label. Similarities in emphasis or gaze can reflect a shared task such as reading. A recurring gesture can match a reference by coincidence. The target windows were short too. Across 72 target excerpts the median was 3.3 seconds, with 55 under five seconds. This is a description of the sample. We did not test whether length caused the errors.

Only 20 of the 36 speakers had even one stable correct choice among the four levels. For the remaining 16, choosing a different reasoning level would still leave an error or no decision. Eight of those 16 received the same wrong answer from every level. This uses the key to diagnose a limitation of selecting among existing choices. It sets no limit on other approaches.

## Requiring stronger preferences

Each cell shows **correct / decided** out of 36 possible pairs. A dash means that no pair qualified, so accuracy is undefined. Each order must support the same option at or above the cutoff. A 70% weight is a relative preference between two statements, with no guarantee of 70% accuracy.

| Minimum in both orders | Medium | High | XHigh | Max |
| --- | ---: | ---: | ---: | ---: |
| 51% | 14/25 | 18/29 | 18/30 | 16/27 |
| 55% | 14/25 | 17/28 | 18/30 | 16/27 |
| 60% | 8/15 | 12/20 | 14/20 | 12/17 |
| 65% | 4/6 | 4/6 | 5/7 | 5/8 |
| 70% | 1/2 | 2/2 | 2/2 | — |
| 75% | 1/1 | 2/2 | — | — |
| 80% | — | — | — | — |
| 85% | — | — | — | — |
| 90% | — | — | — | — |

High got both decisions right at 70%, while skipping 34 of 36 pairs. Even a fair coin would get both right one time in four on two fixed, independent trials. Examining many cutoffs makes a perfect small subset even less persuasive.

## Requiring agreement

These checks keep the same choice above 50% in each order for every contributing vote. An unusable pair, a tie or a reversal contributes no vote. Words and behavior are separate conditions from the [earlier comparison](ASTRA_CHANNELS.md) using the same speakers. Neither offers independent confirmation.

| Required agreement | Right | Wrong | Skipped | Coverage | Accuracy |
| --- | ---: | ---: | ---: | ---: | ---: |
| All four levels | 12 | 8 | 16 | 55.6% | 60.0% |
| Three or more levels | 17 | 11 | 8 | 77.8% | 60.7% |
| High and words | 7 | 6 | 23 | 36.1% | 53.8% |
| High and behavior | 11 | 10 | 15 | 58.3% | 52.4% |
| High, words and behavior | 4 | 5 | 27 | 25.0% | 44.4% |

Each wrong choice creates one false alarm on a true statement and one missed false statement. A skipped pair leaves both statements unresolved. Coverage counts decisions over all pairs. Accuracy counts correct decisions over decisions made.

## Limits and next test

This is a retrospective check on 37 returning game speakers. The public tables exclude the one language represented by a single person. The six public archive pairs are a separate task. No new requests were sent and no app settings changed.

A credible evaluation needs a fixed rule, an explicit minimum for coverage and a separate test on new speakers and productions. An interview containing a single statement would also require a single-statement test. A paired task tells the model that exactly one answer is false.

Run `python -m unittest test_astra_confidence` for synthetic checks. With the original private inputs, `python astra_confidence.py LEVELS_TABLE CHANNELS_TABLE` generates the aggregate counts. The two files are matched by speaker and checked for matching labels, languages, cohorts and productions.
