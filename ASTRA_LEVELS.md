# Comparing four Astra reasoning levels

**High led on the public game sample with 18 correct decisions out of 29 (62.1%).** XHigh got the same number right and made one more mistake. On the 22 pairs where every setting made a consistent choice, High led XHigh and Max by just one pair. All four tied on the six archive pairs. No comparison met the criteria for improvement across languages.

**Ελληνικά.** Στα οκτώ ελληνικά ζευγάρια το Medium έδωσε τέσσερις σωστές και δύο λανθασμένες επιλογές. Τα High, XHigh και Max έδωσαν από τρεις σωστές και δύο λανθασμένες επιλογές. Το μικρό προβάδισμα του High στο συνολικό δείγμα δεν αποδεικνύει ότι μπορεί να ανιχνεύσει αξιόπιστα το ψέμα.

[Plan recorded before High and XHigh](ASTRA_LEVELS_PLAN.md) · [Combined prompts](astra_channels_prompts.json) · [Aggregate results](astra_levels.json) · [Scorer](astra_levels.py) · [Tests](test_astra_levels.py)

## Game results

We tested all 37 returning game players. Public performance tables cover 36. A language with one speaker is withheld from the breakdown and totals so its individual result cannot be inferred by subtraction. Usage includes all requests. The [archive](#public-archive) is scored separately.

| Setting | Right | Wrong | Ties | Flips | Unusable | Decided | Accuracy | Forced | Weight error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Medium | 14 | 11 | 0 | 9 | 2 | 25/36 | 56.0% | 37/68 | 0.25585 |
| High | 18 | 11 | 0 | 5 | 2 | 29/36 | 62.1% | 41/68 | 0.23845 |
| XHigh | 18 | 12 | 0 | 3 | 3 | 30/36 | 60.0% | 39/68 | 0.23125 |
| Max | 16 | 11 | 0 | 7 | 2 | 27/36 | 59.3% | 39/68 | 0.23612 |

Accuracy is the proportion correct among consistent decisions. For each speaker, Astra saw examples labeled true and false from an earlier round, followed by two other statements. We asked Astra to pick the statement designated false by the game. A second request reversed the two targets. Both orders had to favor the same statement above 50% to count as a decision.

- Each wrong decision flags a true statement and misses the false one. A 50/50 in either order counts as a tie. A flip means the preferred statement changed with the order. One technical issue or materially misheard target makes the pair unusable.
- Forced counts include every usable presentation, including required guesses. The two orders are repeated measurements of one person.
- Weight error averages the squared distance between the weight on the designated answer and 1 over both presentations of complete pairs. Lower is better. Equal weights always score 0.25.

## Checking the denominators

The shared set contains 33 pairs usable at every setting. The smaller set contains 22 pairs on which every setting made a consistent choice. They could still disagree with one another. The last column restores questionable transcriptions while retaining any technical exclusions.

| Setting | Shared right / wrong | Shared accuracy | All decided right / wrong | All decided accuracy | With flagged quotes right / wrong |
| --- | ---: | ---: | ---: | ---: | ---: |
| Medium | 14 / 10 | 58.3% | 12 / 10 | 54.5% | 14 / 13 |
| High | 18 / 10 | 64.3% | 14 / 8 | 63.6% | 18 / 13 |
| XHigh | 18 / 12 | 60.0% | 13 / 9 | 59.1% | 18 / 15 |
| Max | 16 / 10 | 61.5% | 13 / 9 | 59.1% | 16 / 13 |

High also led on the 33 shared pairs and when we included all flagged quotes. On the 22 pairs decided at every setting, all four picked the wrong statement on the same eight pairs. XHigh had the lowest weight error and changed its choice least often. Its extra consistency did not produce more correct decisions than High.

Compared with Max, High kept all 16 correct choices and corrected one mistake. On two pairs where Max changed its choice with the order, High got one right and one wrong. This explains why High gained two successes and still made 11 mistakes.

## Language breakdown

Each cell shows right / wrong decisions, with ties, flips and unusable pairs omitted from these counts. The small samples reuse speakers and production formats from earlier experiments.

| Language | Pairs | Medium | High | XHigh | Max |
| --- | ---: | ---: | ---: | ---: | ---: |
| English | 9 | 4 / 2 | 5 / 2 | 5 / 3 | 4 / 1 |
| Portuguese | 9 | 3 / 2 | 6 / 2 | 5 / 3 | 5 / 3 |
| French | 6 | 1 / 4 | 1 / 4 | 2 / 3 | 1 / 4 |
| Spanish | 4 | 2 / 1 | 3 / 1 | 3 / 1 | 3 / 1 |
| Greek | 8 | 4 / 2 | 3 / 2 | 3 / 2 | 3 / 2 |

Most of High’s gain over Medium came from Portuguese. High made as many mistakes as Medium in English, Portuguese and French, and had no additional successes in French. XHigh made more mistakes than Medium in English and Portuguese. Medium led on the Greek sample.

The [plan](ASTRA_LEVELS_PLAN.md) required more correct decisions, no extra errors, no increase in weight error and a positive gain after omitting any one production, separately in English, Portuguese and French. Neither new setting passed against Medium or Max. This pilot reuses recordings and measures agreement with game labels. It cannot establish whether a speaker intended to deceive or predict performance on new interviews. The app settings are unchanged.

## Changes on matched pairs

Each row compares only speakers usable at both settings. Gains count newly correct pairs. Losses count previously correct pairs that the second setting no longer got right. The last column shows the range of gains minus losses after omitting each production in turn.

| From → to | Shared | Gains / losses | Wrong | Weight error | Net after omission |
| --- | ---: | ---: | ---: | ---: | ---: |
| Medium → High | 34 | 5 / 1 | 11 → 11 | 0.2559 → 0.2384 | 2 to 5 |
| Medium → XHigh | 33 | 5 / 1 | 10 → 12 | 0.2532 → 0.2313 | 3 to 5 |
| Max → High | 34 | 2 / 0 | 11 → 11 | 0.2361 → 0.2384 | 1 to 2 |
| Max → XHigh | 33 | 2 / 0 | 10 → 12 | 0.2339 → 0.2313 | 1 to 2 |
| High → XHigh | 33 | 1 / 1 | 10 → 12 | 0.2358 → 0.2313 | -1 to 1 |
| Medium → Max | 34 | 4 / 2 | 11 → 11 | 0.2559 → 0.2361 | 1 to 3 |

## Public archive

The six [archive speakers](ASTRA_PAIRS.md) supplied two claims each, one contradicted and one supported by the record. There was no prior reference round. The model received claim descriptions with the video. Familiar statements, denials and later admissions could make this task easier. A contradicted claim does not establish intent.

| Setting | Right | Wrong | Ties | Flips | Unusable | Decided | Accuracy | Forced | Weight error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Medium | 6 | 0 | 0 | 0 | 0 | 6/6 | 100.0% | 12/12 | 0.04347 |
| High | 6 | 0 | 0 | 0 | 0 | 6/6 | 100.0% | 12/12 | 0.02038 |
| XHigh | 6 | 0 | 0 | 0 | 0 | 6/6 | 100.0% | 12/12 | 0.02753 |
| Max | 6 | 0 | 0 | 0 | 0 | 6/6 | 100.0% | 12/12 | 0.01561 |

## Usage and validation

We matched 172 new requests to the 172 saved [Medium and Max responses](ASTRA_COMBINED_MAX.md). All used the same combined video bytes, speaker cues, window labels, prompts and output schema. Both words and delivery were available. The API reported the requested reasoning level for each response. There was no web search, answer key, feedback or access to another trial.

| Metric | Medium | High | XHigh | Max |
| --- | ---: | ---: | ---: | ---: |
| Responses | 86 | 86 | 86 | 86 |
| Input tokens | 840,367 | 1,786,995 | 2,562,397 | 4,215,814 |
| Output tokens | 40,379 | 67,730 | 144,318 | 450,172 |
| Reasoning tokens within output | 1,420 | 18,408 | 72,473 | 345,977 |
| Total tokens | 880,746 | 1,854,725 | 2,706,715 | 4,665,986 |
| Outputs above 4,096 tokens | 0 | 0 | 0 | 55 |
| Frames including repeated reads | 5,712 | 8,359 | 12,885 | 20,650 |
| Median elapsed seconds | 28.35 | 47.3 | 72.3 | 163.78 |
| Technical failures | 0 | 0 | 0 | 0 |
| Flagged transcriptions | 4 | 4 | 4 | 4 |
| Acknowledged deletions | 86 | 86 | 86 | 86 |

Medium had a 4,096 output token limit. High, XHigh and Max had 16,384. The comparison covers these practical settings and cannot isolate reasoning effort from the output allowance or run-to-run variability. Elapsed times cover uploading and getting the response. Concurrent requests and service load can affect timing. Token counts do not establish an exact charge.

High used about 60% fewer tokens than Max. The median request took 47 seconds at High and 164 seconds at Max. Neither High nor XHigh used more than 4,096 output tokens on any request. Max exceeded that threshold 55 times.

We verified video and prompt hashes, both target orders, frame and audio coverage, usage totals and the answer keys. The API acknowledged deletion of every new upload. We reviewed the quoted targets without the model choices or weights. Four transcriptions per level were flagged. At High these affected two pairs and at XHigh they affected three. The saved Medium and Max exclusions were kept unchanged.

The public release contains no recordings, participant IDs, statements or individual results. Run `python -m unittest test_astra_levels` for synthetic checks. With private rows in the documented format, `python astra_levels.py PRIVATE_TABLE` produces the public counts.
