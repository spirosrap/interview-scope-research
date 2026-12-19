# Can behavioral cues improve Astra’s paired choices?

**Adding delivery produced more decisions than the previous prompt, with more mistakes.** Combined and Words made the same number of consistently correct choices. Combined switched its pick on nine pairs when we reversed the order. Behavior alone produced more wrong than right decisions. The method failed the [predefined transfer test](ASTRA_CHANNELS_PLAN.md).

**Ελληνικά.** Στα οκτώ ελληνικά ζευγάρια, ο συνδυασμός λόγου και συμπεριφοράς έδωσε τέσσερις σταθερά σωστές και δύο σταθερά λανθασμένες επιλογές. Σε ένα ζευγάρι η επιλογή άλλαξε με τη σειρά προβολής και σε άλλο υπήρξε λάθος στην απομαγνητοφώνηση. Η συμπεριφορά από μόνη της έδωσε τρεις σωστές και πέντε λανθασμένες επιλογές. Τα αποτελέσματα αφορούν τις απαντήσεις στο παιχνίδι και δεν αποδεικνύουν πρόθεση εξαπάτησης.

[Evaluation plan](ASTRA_CHANNELS_PLAN.md) · [Prompts](astra_channels_prompts.json) · [Tone generator](astra_tones.py) · [Scorer](astra_channels.py) · [Aggregate results](astra_channels.json)

## What changed

We tested the same 37 game participants as in the [earlier comparison](ASTRA_TRANSFER.md). Astra saw a labeled true and a labeled false example from an earlier round. It then had to pick which of two new statements was designated false in the game. We kept the examples fixed and presented the targets in both orders, with independent requests and no feedback. Each person counts once. The six archive pairs are a separate task.

- **Words** used transcripts alone. Local speech recognition was checked against earlier quotes and repeated transcription of ambiguous segments. Some fragments remain incomplete. The model had no access to media or timestamps.
- **Behavior** used the original images with speech replaced by a locally generated tone. Its pitch, loudness and timing approximate the original sound. The model could compare expressions, gestures, gaze, posture, movement and changes in delivery. It received no answer text, original audio or archive topic descriptions.
- **Combined** used the same images with speech. The prompt explicitly invited comparison of behavior and wording, including conflicting evidence.
- **Previous** reused the earlier full video results where the prompt excluded behavioral indicators. The new prompts, speaker cues, frame sampling and game encodes can differ from that run. Words is the direct text control.

We rebuilt the game files from the saved replay excerpts with the same time windows and one-second separators. We covered visible answer captions in the Greek material and verified that the two new video conditions shared the same encoded picture stream. Facial movements can still convey words. Production, camera work, recognizable scenes, background sound and other speakers can affect results. The synthetic sound removes timbre and can follow music or overlapping speech. This test cannot isolate the contribution of any individual cue.

## Games

The public tables cover 36 speakers. A language represented by one additional player is omitted from public totals and breakdowns to avoid revealing that individual’s outcome by subtraction. Usage includes all requests. The pooled figures describe only this mix of previously seen material.

| Input | Correct | Wrong | Tie | Flip | Unusable | Decided | Forced | Squared error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Words | 14 | 17 | 3 | 1 | 1 | 31/36 | 33/70 | 0.25998 |
| Behavior | 14 | 19 | 0 | 3 | 0 | 33/36 | 31/72 | 0.2836 |
| Combined | 14 | 11 | 0 | 9 | 2 | 25/36 | 37/68 | 0.25585 |
| Previous | 9 | 6 | 16 | 0 | 5 | 15/36 | 40/66 | 0.24843 |

A stable choice requires the same answer above 50% both times. Each wrong choice flags a true answer and misses the false one. An exact tie in either order takes precedence over a flip. An unusable order excludes the speaker from stable decisions. Forced counts include guesses at 50/50, with each usable presentation counted separately. These are repeated measurements. Squared error averages both weights on the designated answer against 1 on complete pairs. Lower is better and 0.25 is equivalent to equal weights throughout.

The cells below show stable correct / stable wrong. The remaining pairs were tied, reversed or unusable.

| Language | Pairs | Words | Behavior | Combined | Previous |
| --- | ---: | ---: | ---: | ---: | ---: |
| English | 9 | 3 / 5 | 4 / 4 | 4 / 2 | 2 / 2 |
| Portuguese | 9 | 2 / 4 | 4 / 3 | 3 / 2 | 2 / 2 |
| French | 6 | 4 / 2 | 1 / 5 | 1 / 4 | 2 / 0 |
| Spanish | 4 | 2 / 2 | 2 / 2 | 2 / 1 | 2 / 1 |
| Greek | 8 | 3 / 4 | 3 / 5 | 4 / 2 | 1 / 1 |

## Comparing the same usable speakers

On the 31 public pairs usable under all four conditions, the previous prompt got 9 right and 6 wrong. Combined got 12 right and 10 wrong. Its share of correct decisions fell from 9/15 to 12/22. Its squared error rose from 0.2484 to 0.2565. Assigning exactly 50% to every answer would have done better than Combined on this measure.

On the 34 pairs usable for both Words and Combined, the two methods each got 14 consistently right. Adding delivery gained eight correct decisions and lost eight others. Stable errors fell from 16 to 11, with more inconsistent choices. Behavior alone got 14 right and 19 wrong on the 35 pairs it shared with Words, versus 14 right and 17 wrong for Words.

Gains and losses count speakers newly correct or no longer correct with Combined. The arrows go from the control to Combined. The last column shows the range of gains minus losses after leaving out each production in turn.

| Sample | Control | Shared | Gains / losses | Wrong | Squared error | Net after omission |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| English | Words | 8 | 3 / 2 | 5 → 2 | 0.2624 → 0.2553 | 0 to 2 |
| English | Previous | 8 | 2 / 0 | 2 → 2 | 0.2497 → 0.2553 | 1 to 2 |
| Portuguese | Words | 9 | 2 / 1 | 4 → 2 | 0.2577 → 0.2456 | 0 to 2 |
| Portuguese | Previous | 9 | 2 / 1 | 2 → 2 | 0.2528 → 0.2456 | 0 to 2 |
| French | Words | 6 | 0 / 3 | 2 → 4 | 0.2341 → 0.3153 | -2 to -1 |
| French | Previous | 4 | 0 / 2 | 0 → 3 | 0.2369 → 0.3352 | -1 to -1 |
| Pooled games | Words | 34 | 8 / 8 | 16 → 11 | 0.2536 → 0.2559 | -1 to 2 |
| Pooled games | Previous | 31 | 6 / 3 | 6 → 10 | 0.2484 → 0.2565 | 2 to 4 |

English and Portuguese each gained one stable correct choice over Words. In both languages the advantage disappeared under at least one production omission. In French, Combined lost three of the four stable successes of Words and gained none. In Greek, Combined led Words by one stable success. These small samples mix languages with different players, formats and production teams. They cannot identify a language effect or establish an ability to read intent.

## Public archive

These [six previously tested people](ASTRA_PAIRS.md) supplied one claim contradicted by the public record and one supported claim, without a labeled reference round. We reused the earlier caption and restricted-video results. The combined test used the original archive files and claim descriptions. The behavioral test used the same images without the spoken words or the descriptions.

| Input | Correct | Wrong | Tie | Flip | Unusable | Decided | Forced | Squared error |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Words | 0 | 0 | 6 | 0 | 0 | 0/6 | 12/12 | 0.24208 |
| Behavior | 0 | 0 | 6 | 0 | 0 | 0/6 | 10/12 | 0.24403 |
| Combined | 6 | 0 | 0 | 0 | 0 | 6/6 | 12/12 | 0.04347 |
| Previous | 6 | 0 | 0 | 0 | 0 | 6/6 | 12/12 | 0.08625 |

Combined matched the earlier six stable hits. Every behavior-only archive pair had at least one tie. In the original caption control the model also picked the correct claim whenever forced to choose, usually at equal weights. The result does not isolate a benefit from facial or vocal cues. Familiarity with the events and the contrast between denials and admissions could help with this selection of statements.

## Checks and reproduction

One English target had an unclear key word that the transcript and the new video quotes omitted. The combined condition also changed the meaning of one Greek target in both orders. We kept the historical exclusions as recorded. Including all questionable transcriptions left the stable correct counts unchanged for every method. It raised the wrong counts from 11 to 13 for Combined, from 17 to 18 for Words and from 6 to 8 for Previous. The evidence for changing app defaults did not improve.

We used GPT-6.3 Astra with Medium effort, a 4,096 output limit, no search and no prior conversation. We ran 246 new requests, 74 with text and 172 with video, using 1,707,799 input and output tokens. The API acknowledged all 172 file deletions. Token usage does not establish the bill. We checked the request prompts against the published templates and the sound and frame coverage against the segment windows.

Run `python -m unittest test_astra_channels` for synthetic tests. Run `python astra_channels.py PRIVATE_TABLE` for aggregates from the private schema described in the module. The public files omit recordings, participant identifiers, transcripts, individual responses and keys. The app's scoring is unchanged.
