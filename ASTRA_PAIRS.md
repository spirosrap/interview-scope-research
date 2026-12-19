# Can Astra pick between two statements by the same speaker?

**Astra consistently selected the contradicted statement for all six speakers in the public archive. It had no consistently correct pair in the Greek game follow-up.** The two settings differ in subject matter, wording, language, familiarity, and how the labels were assigned. These results cannot isolate a language effect or establish reliable lie detection.

**Ελληνικά.** Στα έξι ζευγάρια του δημόσιου αρχείου, το Astra επέλεξε τη διαψευσμένη δήλωση και με τις δύο σειρές προβολής. Στο ελληνικό παιχνίδι κανένα ζευγάρι δεν έδωσε σταθερά σωστή επιλογή. Στα έξι υπήρξε τουλάχιστον μία ισοπαλία, στο ένα σταθερά λάθος επιλογή και στο άλλο σφάλμα μεταγραφής. Τα ποσοστά δείχνουν σχετική προτίμηση ανάμεσα στις δύο δηλώσεις.

[Archive plan](ASTRA_PAIRS_PLAN.md) · [Aggregate results](astra_pairs.json) · [Scorer](astra_pairs.py) · [Synthetic tests](test_astra_pairs.py)

## What the test measures

Each person supplied two excerpts. We told GPT-6.3 Astra at Medium that exactly one target was contradicted by the record or designated false in a game. The model saw neither the answer key nor any prior response. We ran both orders in separate requests. The unit of analysis is a speaker. Seeing a pair twice checks sensitivity to order and sampling.

Astra gave a forced pick plus an integer weight on the first option, leaving the balance for the second. We mapped both runs back to the original claims. A stable choice requires the same claim to get more than 50% each time. One unusable review excludes that pair from decisions. Otherwise any 50/50 result takes precedence over an order reversal. Mean weights use usable individual requests, including ties.

| Condition | Speakers | Stable correct | Stable wrong | At least one tie | Switched without ties | Unusable | Stable coverage |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Archive video with sound | 6 | 6 | 0 | 0 | 0 | 0 | 6/6 |
| Archive captions alone | 6 | 0 | 0 | 6 | 0 | 0 | 0/6 |
| Greek games with sound | 8 | 0 | 1 | 6 | 0 | 1 | 1/8 |

On stable choices the archive video result was 6/6 with no false alarms or misses. Captions had no stable decisions. The game result was 0/1 with one false alarm and one miss. Each wrong pair generates both errors. Each tied pair leaves one target of each label undecided.

## Even a 50/50 guess must pick a side

| Condition | Correct in first order | Correct in reverse | Same forced pick across orders | 50/50 guesses | Mean weight on answer |
| --- | ---: | ---: | ---: | ---: | ---: |
| Archive video with sound | 6/6 | 6/6 | 6/6 | 0/12 | 71.67% |
| Archive captions alone | 6/6 | 6/6 | 6/6 | 10/12 | 50.83% |
| Greek games with sound | 2/8 | 1/7 | 5/7 | 9/15 | 48.33% |

### Public archive

The video comparisons gave six stable correct choices where the caption comparisons tied at least once. **Video added no correct forced picks.** It increased how strongly Astra favored its choices here. The captions were automatic transcripts of the same excerpts, including the questions. The test cannot say whether pictures, sound, transcription, tool use or other differences caused the change.

Three pairs concerned the same issue and three concerned different claims. Both groups went 3/3 with video. Always choosing the first position would get 3/6 in each order. Ranking the two [previous single-clip estimates](ASTRA_ESTIMATE.md) by their relative size gave five correct and one tie. None of those single-clip estimates exceeded 50%. The new comparison supplies the extra information that exactly one statement must lose.

Five of six contradicted statements were denials. Several were paired with acknowledgments. Wording alone offers shortcuts. The footage may also be recognizable even though we excluded names from the prompt and instructed the model to disregard familiarity. No speaker is new to the archive. This pilot cannot establish that comparing faces or voices reveals deceit.

### Greek games

We specified the [follow-up](ASTRA_PAIRS_PLAN.md#separate-greek-follow-up-fixed-after-the-public-archive-run) after seeing the archive results. We drew one pair per player from the previously evaluated [Greek rounds](ASTRA_GREEK.md), without the reveal. The two statements came from the same round. The labels come from the game. We did not run a Greek text control.

The later four-player sample had three ties and one unusable pair. The original four-player sample had three ties and one stable error. One reversed request substituted a different object in a statement, confirmed by listening before scoring. Counting that request anyway would add one 50/50 tie and leave stable results unchanged. Some stories ended mid-sentence in the source windows. Among the seven complete pairs, five forced picks were consistently wrong and two changed with order. None was consistently correct.

Always selecting the first position would get 4/8 in each full order. Choosing the later of the two statements in the original game would also get 4/8. Those baselines cover all eight labels, including the pair excluded for the model's target error.

## What ran

We checked input hashes and separated the excerpts with one second of black video and silence. Both orders used the same source cuts. The video requests supplied time boundaries, used the hosted video reader with sound, and supplied no transcript. The archive also gave short neutral descriptions to select a specific claim. Caption comparisons included those same descriptions. No web search was available. The instructions requested short quotes for attribution, a reason with a limitation, a forced choice and its weight. They excluded inferences based on appearance, gestures, voice, identity or manner. Responses had a 4,096 output token ceiling and storage disabled.

All 40 requests completed. We checked returned frames and audio in both windows for all 28 video requests and checked targets before scoring. The API acknowledged deletion of all 28 uploads. The 12 archive video calls used 45,605 tokens, the 12 text calls used 6,014 and the 16 game calls used 56,941. This totals 108,560 input and output tokens. Billing was not measured.

Run `python -m unittest test_astra_pairs` to test the scorer. With private data, `python astra_pairs.py PRIVATE_TABLE` emits aggregate JSON. The input contains archive and greek_games arrays. Each group has one row per speaker. See the scorer for the two order records, the prior estimate fields for the archive and the original position field for games. This repository excludes clips, participant information, individual responses and answers.
