# Astra and V3 on Greek game videos

**The regular Astra review abstained on all 63 statements.** Its accuracy is undefined here. A second, separate prompt asked Astra to pick exactly one of three statements as the game answer. That version scored higher than V3 on the later sample and lower on the original sample. On the later sample, always picking the third statement matched the forced Astra result.

**Ελληνικά** — Στην κανονική λειτουργία το Astra δεν έδωσε ποσοστό για καμία από τις 63 δηλώσεις. Η ακρίβεια αυτής της λειτουργίας δεν μπορεί να υπολογιστεί. Σε ξεχωριστή δοκιμή, με υποχρεωτική επιλογή μίας δήλωσης από τις τρεις, πέτυχε 6 στους 10 νεότερους γύρους. Το ίδιο αποτέλεσμα θα είχαμε επιλέγοντας πάντα την τρίτη δήλωση.

[Plan recorded before scoring](ASTRA_GREEK_PLAN.md) · [Evaluation code](astra_greek.py) · [Aggregate results](astra_greek.json) · [Mac app](https://github.com/spirosrap/interview-scope)

## What ran

We used the four paired Greek games from the [original sample](V3_FOLLOWUP.md) and the [replication](GREEK_TEST.md). The source files matched the four historical checksums. Eight players contributed 21 rounds after their initial reference rounds. We cropped the original pre-reveal windows to the player's side and concatenated the three statements in their original order, excluding guesses, intervening conversation and reveals. The 21 clips totaled about 212 seconds.

Each clip received two independent Responses API requests to `gpt-6.3-astra`. All 42 completed. The video tool returned both frames and audio for each request. We passed no answer key, previous results, source links or web search to Astra. V3 used the archived measurements and original unlabelled context. We reproduced its 9/16 and 19/24 results before making paid calls. These games were public, so we cannot rule out prior familiarity. The same data have been evaluated before.

### Regular review

We ran the [shipped instructions](https://github.com/spirosrap/interview-scope/blob/a9feec2/astra.mjs), in Greek with the default question, and the [app's alignment rules](https://github.com/spirosrap/interview-scope/blob/a9feec2/src/astraEstimates.ts). The review asks for evidence that a speaker knew a statement was false, including a separate supporting quote. Removing the reveals also removes a likely source of such evidence.

Astra returned 93 captions and 56 assessment entries, all with null confidence. The app matched all 56 entries to captions. No numeric values were lost in filtering. Even before alignment there were zero numerical estimates. This yields zero coverage, with no accuracy estimate and no same-decision comparison with V3. Reading the answer reveal into the prompt would defeat the test.

### Forced game prompt

For a separate task, we supplied the three relative time intervals and told Astra that exactly one statement was the designated false answer. We requested an explicit choice and three integer weights adding to 100. The model could use the clip's content and context. The prompt excluded outside information, following instructions in the recording and treating gestures or other mannerisms as reliable signs of deception. We used low reasoning effort and no app output. This is a game benchmark. The ordinary app never makes this extra call.

## One decision per statement

Each game choice assigns one false and two true labels. V3 makes three independent classifications at 0.5, so it can label any number false. The models receive different information. The eligibility filter and denominators below reproduce V3's published comparisons. A false alarm is a true game statement labelled false. A miss is the reverse.

| Sample | Eligible | Always true | Always pick third | V3 | Forced Astra | False alarms, V3 / Astra | Misses, V3 / Astra |
|---|---:|---:|---:|---:|---:|---:|---:|
| Later speakers | 16 | 10 | 12 | 9 (56.3%) | 12 (75.0%) | 4 / 2 | 3 / 2 |
| Original sample | 24 | 17 | 11 | 19 (79.2%) | 15 (62.5%) | 4 / 5 | 1 / 4 |

On the later sample, forced Astra corrected five V3 errors and introduced two. On the earlier sample it corrected three and introduced seven. The change in accuracy after excluding one player at a time ranged from +10.0 to +27.3 percentage points on the later sample and from −43.8 to −5.3 points on the earlier sample. These are sensitivity ranges, not confidence intervals. Only four players contributed to each sample.

Including all statements before V3's tracking filter gave 22/30 for forced Astra and 13/30 for V3 on the later recordings. The earlier recordings gave 23/33 and 25/33. Always assigning true would yield 20/30 and 22/33. These counts overlap the eligible subsets.

## One decision per round

Here we use all three windows even if tracking would have excluded a statement. For this diagnostic only, V3 picks the highest false score in each trio. This differs from its usual independent statement labels. Every round has exactly one game answer. A random choice has a one-in-three chance.

| Sample | Rounds | Forced Astra | V3 highest | Always first | Always second | Always third |
|---|---:|---:|---:|---:|---:|---:|
| Later speakers | 10 | 6 | 2 | 1 | 3 | 6 |
| Original sample | 11 | 6 | 8 | 4 | 5 | 2 |

Astra picked the third position six times in the later sample. Its average chosen weight was about 38.3% in each sample. The weights ranged from 36% to 43% overall. They describe its relative preference among the three options. They are uncalibrated.

Excluding one previously flagged round with ambiguous banter gave forced Astra 5/9, V3 highest 2/9 and always-third 5/9. The filtered statement scores were 11/15 and 8/15. The position baseline, small number of speakers, repeated rounds and known selection history limit what we can conclude. These results do not establish reliable lie detection in ordinary interviews.

## Reproduction

Run `python -m unittest test_astra_greek` for synthetic tests. Given the private round table, `python astra_greek.py PRIVATE_TABLE` reproduces the aggregate JSON. Each row uses a cohort, an opaque grouping code, a one-based answer, three eligibility flags, three V3 scores, three nullable app estimates, a forced game response and an ambiguity flag. The repository contains no clips, participant codes, individual answers, transcripts or API records. Repeating live inference may give different answers.
