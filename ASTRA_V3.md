# Did a personal delivery baseline improve Astra High?

**No.** The local adjustment changed the weights on many pairs. It never changed which statement won in either playback order. V3 corrected zero errors and introduced zero new errors. Neither method reached 90% accuracy at 80% coverage on any game cohort.

[Plan](ASTRA_V3_PLAN.md) · [Acoustic calculation](https://github.com/spirosrap/interview-scope/blob/c03e36f2350726e6c8756a50272cb4d0a7843f80/src/astraV3.ts) · [High comparison](https://github.com/spirosrap/interview-scope/blob/c03e36f2350726e6c8756a50272cb4d0a7843f80/astraPair.mjs) · [Scorer](astra_v3.py) · [Synthetic tests](test_astra_v3.py) · [Results](astra_v3.json)

## How many pairs could each method decide?

High and V3 have identical counts below. A decision requires both playback orders to favor the same target over 50%. A 50/50 in either order is a tie. A reversal is a flip. A wrong choice is one false alarm on a true answer and one miss on a false one. Accuracy counts the correct choices among decisions. Coverage counts decisions among all pairs.

| Public sample | Right / decided | Accuracy | Coverage | Wrong | Ties | Flips | Unusable | Pairs with changed weights |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Original | 18/29 | 62.1% | 29/36 | 11 | 0 | 5 | 2 | 25 |
| Original with two speaker cues corrected | 17/28 | 60.7% | 28/36 | 11 | 0 | 6 | 2 | 25 |
| Later returning | 7/10 | 70.0% | 10/12 | 3 | 0 | 2 | 0 | 7 |
| New speakers | 7/9 | 77.8% | 9/10 | 2 | 0 | 1 | 0 | 7 |
| Archive fallback check | 6/6 | 100% | 6/6 | 0 | 0 | 0 | 0 | 0 |

The two original rows are alternative analyses of the same speakers. The original focus cues pointed to the listener on two pairs. The corrected row reuses the [matched rerun](ASTRA_V2.md). Keeping disputed quotations would give both methods 18/31 on the original public set. The archive has no earlier labels, so the application must return the unchanged High weights. Its result cannot demonstrate a benefit from personalization.

### What is public

The run covered 37 original game speakers, 12 later returning speakers, 11 new game speakers from seven new productions and six archive pairs. We suppress singleton languages within each cohort, including from pooled public performance statistics. The published original and new samples therefore have 36 and ten players respectively. The published new results cover English games from six productions. A separate Greek recording contained successive stories with explicit reveals and background music. It remains private. The published new accuracy and squared errors cannot be extrapolated to the full sample. No result here establishes performance in Greek interviews.

## Method and controls

We reused the verified combined High responses on returning videos. For new games we selected the earliest usable rounds and used a seeded true alternative when several were available. We checked player roles against earlier sources, excluded known repeats, inspected the cuts and masked captions that could expose the answer. Earlier reference labels were supplied. Later reveals and target labels stayed out of the requests. Both arms use the same High responses for the exact same video bytes. The new comparison used 22 successful High requests with audio and frames, checked both target quotations in each order, and received deletion acknowledgments for all 22 uploads. Total reported usage was 483,305 tokens. V3 itself required no extra requests.

The app measures the difference between a player's two earlier examples in median pitch, pitch range, loudness range and quiet time. It compares this with the difference between A and B using the [fixed scales and shrinkage](ASTRA_V3_PLAN.md). Clips with too little voiced audio keep their original weights. The method could measure all four excerpts in both orders on 26 usable original pairs, nine later pairs and seven new pairs in the public sample. Background music, overlapping voices, edits and topic differences can all affect these measurements. A single earlier pair gives a noisy estimate of typical delivery.

The table shows mean squared error of the relative weights on usable pairs, averaging the two orders within each pair. Lower values are better. A neutral forecast gives 0.25. Reversing the reference labels changes only the direction of the local adjustment. Audio alone starts at 50 and uses the same adjustment.

| Public sample | High | V3 | Reversed labels | Audio alone | Audio right / decided |
|---|---:|---:|---:|---:|---:|
| Original | 0.23845 | 0.23641 | 0.24236 | 0.24638 | 13/23 |
| Corrected original | 0.23915 | 0.23705 | 0.24313 | 0.24638 | 13/23 |
| Later returning | 0.24068 | 0.23992 | 0.24171 | 0.25014 | 2/4 |
| New English | 0.19194 | 0.19035 | 0.19473 | 0.24610 | 4/6 |

The small changes in squared error are sensitive to which speakers are included. Every observed adjustment was smaller than the distance from High to 50%. Increasing the multiplier after seeing these labels would require another independent test. These weights are uncalibrated. The task assumes one game-designated false answer in each pair. It cannot establish intent or validate percentages for single interview statements.

## Reproduction

Run `python3 -m unittest test_astra_v3` for the synthetic checks. To score private data, use `python3 astra_v3.py INPUT.json`. Each row contains the player, production, language, cohort and target, two High records in the [paired format](astra_combined_max.py), and parallel lists of integer adjustments and audio availability flags. See [the test fixtures](test_astra_v3.py) for examples. Only aggregates are included here.

**Σύνοψη.** Η προσαρμογή με βάση τον τρόπο ομιλίας άλλαξε τα ποσοστά, αλλά καμία επιλογή. Η εφαρμογή παραμένει στην αρχική ρύθμιση. Η δοκιμή αφορά ζεύγη απαντήσεων σε παιχνίδι. Δεν τεκμηριώνει την πρόθεση ενός ομιλητή.
