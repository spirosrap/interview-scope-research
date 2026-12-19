# Did Astra V2 improve the paired game result?

**No.** The earlier combined method at High made seven correct and three wrong decisions on 12 new speakers. V2 made one correct and one wrong decision. It tied on the other ten pairs. Neither reached 90% accuracy with at least 80% coverage on either game sample. The standard interview method remains the app default.

[Evaluation plan](ASTRA_V2_PLAN.md) · [V2 implementation](https://github.com/spirosrap/interview-scope/blob/96f27f317a8e77c1903c2dae94631a6513ef3df9/astraV2.mjs) · [Combined prompt](astra_channels_prompts.json) · [Scorer](astra_v2.py) · [Tests](test_astra_v2.py) · [Aggregate results](astra_v2.json)

## Reading the numbers

Each player supplied an earlier true and false reference and two later statements. Exactly one target was marked false in the game. We played the same two targets in both orders. A decision counts once per player and requires the same choice above 50% in both orders. A tie means at least one neutral weight. A flip means the preference reversed. An unusable pair failed a technical or quotation check.

Accuracy counts correct decisions among decisions made. Coverage counts decisions among all pairs. Each wrong decision flags one true statement and misses one false statement. Forced guesses include ties and flips and count both orders. These are repeated views of the same speakers. A dash means zero decisions.

| Sample | Method | Right / decided | Accuracy | Coverage | Wrong | Ties | Flips | Unusable | Forced right / orders |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original | High | 18/29 | 62.1% | 29/36 (80.6%) | 11 | 0 | 5 | 2 | 41/68 |
| Original | V2 | 2/7 | 28.6% | 7/36 (19.4%) | 5 | 26 | 0 | 3 | 38/66 |
| Corrected | High | 17/28 | 60.7% | 28/36 (77.8%) | 11 | 0 | 6 | 2 | 40/68 |
| Corrected | V2 | 2/7 | 28.6% | 7/36 (19.4%) | 5 | 28 | 0 | 1 | 39/70 |
| New | High | 7/10 | 70.0% | 10/12 (83.3%) | 3 | 0 | 2 | 0 | 16/24 |
| New | V2 | 1/2 | 50.0% | 2/12 (16.7%) | 1 | 10 | 0 | 0 | 9/24 |
| New Greek | High | 2/2 | 100.0% | 2/2 (100.0%) | 0 | 0 | 0 | 0 | 4/4 |
| New Greek | V2 | 0/0 | — | 0/2 (0.0%) | 0 | 2 | 0 | 0 | 3/4 |
| New English | High | 5/8 | 62.5% | 8/10 (80.0%) | 3 | 0 | 2 | 0 | 12/20 |
| New English | V2 | 1/2 | 50.0% | 2/10 (20.0%) | 1 | 8 | 0 | 0 | 6/20 |
| Archive | High | 6/6 | 100.0% | 6/6 (100.0%) | 0 | 0 | 0 | 0 | 12/12 |
| Archive | V2 | 1/1 | 100.0% | 1/6 (16.7%) | 0 | 5 | 0 | 0 | 12/12 |

The original and corrected rows use the same players. The two new language rows divide the new sample. All 37 returning players were tested. Public performance totals use 36 from 18 productions to protect the one person in a singleton language, as in the [previous study](ASTRA_LEVELS.md).

## What changed

Both methods used GPT-6.3 Astra at High with the same video bytes, audio, windows, speaker instructions and earlier labels. The baseline reused the original combined video and language responses. V2 first transcribed the recording. Two separate calls to the same model examined the dialogue independently for supporting and challenging evidence, including wording, chronology, alternative explanations and details someone could verify. A final call weighed their arguments against the quotes. Delivery observations stayed out of the decision. The methods saw no answer key, later reveal or web search results. The test kept clip lengths fixed and does not evaluate longer interviews.

The reviewer was instructed to give equal weight when there was no preference. V2 gave exactly 50% on 16 of 24 new orders. Requiring a guess anyway gave nine correct picks across the 24 orders. There is no evidence here that simply showing more decisive numbers would improve performance.

## Checks and limitations

- **Same decisions.** On the six published original pairs where both decided, High got one right and V2 got two right. Only one new pair received a decision from both. Both got it right. The methods chose very different subsets and the overlap is too small to establish an advantage.
- **Source errors.** In two returning Portuguese pairs the original cue pointed to the listener. V2 failed to extract the required speech in both orders. The corrected comparison reran both methods changing only the side. Both V2 pairs then tied. A third V2 pair had a material transcription issue. Retaining disputed quotes changes the original High result to 18/31 and leaves V2 at 2/7. On the 32 original pairs usable by both methods, High got 16/27 and V2 got 2/6.
- **New speakers.** We screened for previous participants and excluded a known repeat. We froze the new selections before inference, using two rounds with clear reveals per player, a seeded true alternative and both playback orders. All 12 players came from six new productions. Both Greek speakers came from one game with creator-applied face and voice effects. We masked score graphics where needed. The other ten came from five English-language productions. People in one production share conditions. These small samples cannot establish general accuracy across languages.
- **Archive.** The six returning archive pairs compare a contradicted claim with a supported one without a reference round. Familiarity with events could influence predictions. Keep them separate from games.
- **Calibration.** Only seven corrected returning V2 decisions were available to estimate reliability in two preference bands. Smoothed estimates were 33.3% and 50.0%. On the two new decisions the mean squared error was 0.27778 after adjustment, 0.25281 using raw weights and 0.25 using a neutral forecast. Lower is better. These estimates were never applied in the app.
- **Usage.** Across all speakers, corrections and archive runs, 472 completed responses reported 1,908,780 input and 208,987 output tokens. This includes 142 responses that used the video reader and 330 text reviews. It excludes reused baseline responses, any failed requests and the separate synthetic app check. All completed response records reported High. The runner requested upload deletion in its cleanup path. Recordings, individual results and response identifiers stay private.

The app can review a single claim without a known false alternative. This paired benchmark cannot validate those percentages or determine whether someone knowingly said something false.

## Reproduction

Run `python3 -m unittest test_astra_v2` for synthetic cases. The scorer takes private data with one row per player in the [paired scoring format](astra_combined_max.py), two ordered responses per method and optional corrected inputs. Run `python3 astra_v2.py INPUT.json` to emit the aggregates. The public results can be inspected without the private media. The JSON key `base` means the earlier combined benchmark at High.

**Σύνοψη.** Στους 12 νέους παίκτες η προηγούμενη μέθοδος έδωσε 7 σωστές απαντήσεις σε 10 αποφάσεις. Το V2 έδωσε μία σωστή απάντηση σε δύο αποφάσεις και δέκα ισοπαλίες. Στους δύο νέους ελληνόφωνους παίκτες η προηγούμενη μέθοδος πέτυχε και τις δύο απαντήσεις. Το V2 έδωσε δύο ισοπαλίες. Και οι δύο εμφανίζονται στο ίδιο βίντεο με εφέ προσώπου και φωνής.
