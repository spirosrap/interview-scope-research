# Do labeled examples help Astra compare two answers?

**Earlier examples increased the number of correct decisions in all three main languages. They also increased mistakes in English and Portuguese.** The change failed the [criteria set before testing](ASTRA_TRANSFER_PLAN.md). We kept it experimental. These games do not measure whether a person knows an assertion is false in an ordinary interview.

**Ελληνικά.** Με δύο προηγούμενα παραδείγματα από τον ίδιο παίκτη, οι σταθερά σωστές επιλογές αυξήθηκαν στα αγγλικά, στα πορτογαλικά και στα γαλλικά. Αυξήθηκαν όμως και τα λάθη στα αγγλικά και στα πορτογαλικά. Στα οκτώ ελληνικά ζευγάρια η νέα μέθοδος έδωσε μία σταθερά σωστή και μία σταθερά λάθος επιλογή. Τα αποτελέσματα δεν τεκμηριώνουν αξιόπιστη ανίχνευση ψεύδους.

[Aggregate data](astra_transfer.json) · [Scorer](astra_transfer.py) · [Synthetic tests](test_astra_transfer.py) · [Previous paired study](ASTRA_PAIRS.md)

## Design

Each player supplied an earlier reference round and a later test round. Each round contained two statements labeled true and one labeled false by the game reveal. We selected the designated false statement plus one randomly selected true statement in each round. Astra knew that exactly one test option was designated false. Neither version saw the test key. The evaluation unit is a player, counted once.

- The baseline compared the two test excerpts with sound. The candidate first saw one earlier labeled true and one earlier labeled false excerpt from the same player. Its instructions asked it to check whether differences in scope, specificity or consistency actually transferred, consider the opposite explanation and discount rarity, editing and topic effects. The examples and instructions changed together, so their separate effects are unknown.
- Each condition ran in both test orders. Reference order stayed fixed. A stable decision requires both requests to favor the same answer above 50%. A tie in either request makes the pair undecided. A materially misheard or ambiguous target makes the pair unusable for that condition. We checked target quotes against each other and inspected disagreements before scoring.
- We used GPT-6.3 Astra at Medium, a hosted video reader, no web search and a 4,096 output token limit. The instructions excluded identity, appearance, gestures and vocal delivery as signs of deception. Public footage can still be recognizable. Some excerpts contain partial sentences, editing cues or references to original order.
- The primary players were new to this Astra comparison and had appeared in [V8](V8.md) or the [French transfer study](TRANSFER.md). We separately evaluated five players from three productions outside those earlier studies. Four spoke Spanish and one spoke German. We suppress single-player results here. After reviewing the new results we applied the unchanged candidate to the earlier Greek pairs, keeping the original baseline responses. This is a separate return to development material.

## Results by language

The arrows go from baseline to earlier examples. Wrong stable choices each produce one false alarm on a true answer and one miss on the designated false answer. Each undecided pair leaves both labels unclassified. There were no switches without ties.

| Sample | Pairs | Correct | Wrong | Tied | Unusable | Stable decisions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| English | 9 | 1 → 2 | 0 → 2 | 8 → 4 | 0 → 1 | 1 → 4 |
| Portuguese | 9 | 1 → 2 | 1 → 2 | 7 → 5 | 0 → 0 | 2 → 4 |
| French | 6 | 0 → 2 | 1 → 0 | 5 → 2 | 0 → 2 | 1 → 2 |
| Spanish, exploratory | 4 | 0 → 2 | 2 → 1 | 2 → 1 | 0 → 0 | 2 → 3 |
| Greek, returning | 8 | 0 → 1 | 1 → 1 | 6 → 4 | 1 → 2 | 1 → 2 |

On stable decisions the candidate scored 2/4 in English, 2/4 in Portuguese, 2/2 in French, 2/3 in Spanish and 1/2 in Greek. The two correct French decisions came from six attempts. No single percentage summarizes these different samples well.

## Same usable players in both conditions

A gain is a newly stable correct choice. A loss is a previously stable correct choice that did not remain correct. The range shows net gains after omitting each production in turn. Error is mean squared error on the weight assigned to the correct option against 1, averaged over both orders per player. Lower is better. Giving both options equal weight always scores 0.25.

| Language | Shared pairs | Gains | Losses | Net after omitting one production | Error without → with |
| --- | ---: | ---: | ---: | ---: | ---: |
| English | 8 | 2 | 1 | −1 to +2 | 0.25125 → 0.24973 |
| Portuguese | 9 | 2 | 1 | 0 to +2 | 0.25117 → 0.25278 |
| French | 4 | 2 | 0 | +1 to +1 | 0.26969 → 0.23690 |
| Spanish | 4 | 2 | 0 | 0 to +2 | 0.29063 → 0.23543 |
| Greek | 6 | 1 | 0 | 0 to +1 | 0.27229 → 0.25655 |

The English gain reversed when one production was removed. The Portuguese gain vanished in one omission and its weight error increased. French showed a favorable change on just four shared pairs from two productions. Including the questionable English and French transcriptions would preserve the count of correct decisions in each language and add one stable English error. These findings do not support a general reliability claim.

## Controls

Forced accuracy below counts every usable request, including required guesses at 50/50. Both orders share footage, so the denominator is not a count of independent speakers. A fixed first-position strategy gets one correct answer per complete pair across the two orders. The last three columns are counts of players where the shortcut would pick the designated false statement using the original cut boundaries, regardless of model usability.

| Language | Forced without | Forced with | Later in source | Longer | Shorter |
| --- | ---: | ---: | ---: | ---: | ---: |
| English | 7/18 | 10/17 | 3/9 | 6/9 | 3/9 |
| Portuguese | 10/18 | 11/18 | 3/9 | 5/9 | 4/9 |
| French | 6/12 | 7/10 | 4/6 | 3/6 | 3/6 |
| Spanish | 4/8 | 6/8 | 4/4 | 1/4 | 3/4 |
| Greek | 3/15 | 6/13 | 4/8 | 0/8 | 8/8 |

The shorter excerpt happened to be the game answer in every Greek pair. That shortcut failed to transfer to the other samples. In Spanish, the later of the two original statements happened to be the answer every time. Excerpt duration can include pauses, cuts and incomplete stories. Language, material and production are confounded.

## Audit and reproduction

The original 25 primary assignments included one Portuguese reference and target spoken by different players. We discovered it during the media audit before scoring and excluded both conditions without replacement. We also [rechecked V8](V8.md#subsequent-speaker-audit) without the affected production. The other exclusion decisions concerned target transcription. We kept all replies, including ties. Every new request returned frames and audio in the requested windows.

There were 136 new calls using 567,720 input and output tokens. The API acknowledged deletion of all 136 uploads. Four excluded requests used 18,446 tokens. The public usage totals include the 132 retained new requests and 16 reused Greek responses. Actual billing was not measured.

Run `python -m unittest test_astra_transfer` for synthetic checks. With private rows, `python astra_transfer.py PRIVATE_TABLE` emits the aggregate file. The module documents the schema. The release omits underlying media, names, source keys, quotes and individual outcomes.
