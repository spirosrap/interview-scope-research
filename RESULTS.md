# V3 · Complete results

Counts in the last three columns give correct calls over calls issued. **—** means zero calls and undefined precision. Coverage includes both labels. The Brier score measures the mean squared error of all estimated probabilities, including abstentions. Lower is better. Always estimating 0.5 gives 0.250.

The first row in each section is the primary test. Each table also includes weaker rules and comparison models. The size control uses a single base model. Greek transfer reuses the same target clips across different source models. Do not add the rows together.

[New Greek test](GREEK_TEST.md) · [Overview](README.md) · [Plan](PLAN.md) · [Counts, group support and intervals](results.json)

## Controlled · four channels · Grouped test

92 answers from 16 groups. 46 answers carry the false label.

| Model | Brier | Rule | Coverage | Abstain | Correct | True calls | False calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Designated reference | 0.230 | Agreement at 90% | 0.0% | 92 | — | — | — |
| Designated reference | 0.230 | Agreement at 80% | 0.0% | 92 | — | — | — |
| Designated reference | 0.230 | Agreement | 6.5% | 86 | 2/6 | 1/3 | 1/3 |
| Designated reference | 0.230 | Forced | 100.0% | 0 | 56/92 | 31/52 | 25/40 |
| Unlabelled reference | 0.228 | Agreement at 90% | 0.0% | 92 | — | — | — |
| Unlabelled reference | 0.228 | Agreement at 80% | 0.0% | 92 | — | — | — |
| Unlabelled reference | 0.228 | Agreement | 4.3% | 88 | 1/4 | 0/2 | 1/2 |
| Unlabelled reference | 0.228 | Forced | 100.0% | 0 | 60/92 | 34/54 | 26/38 |
| No reference | 0.213 | Agreement at 90% | 0.0% | 92 | — | — | — |
| No reference | 0.213 | Agreement at 80% | 0.0% | 92 | — | — | — |
| No reference | 0.213 | Agreement | 7.6% | 85 | 4/7 | 0/2 | 4/5 |
| No reference | 0.213 | Forced | 100.0% | 0 | 60/92 | 30/46 | 30/46 |
| Duration and words | 0.236 | Agreement at 90% | 0.0% | 92 | — | — | — |
| Duration and words | 0.236 | Agreement at 80% | 0.0% | 92 | — | — | — |
| Duration and words | 0.236 | Agreement | 98.9% | 1 | 50/91 | 26/47 | 24/44 |
| Duration and words | 0.236 | Forced | 100.0% | 0 | 50/92 | 26/48 | 24/44 |

## Controlled · four channels · Similar duration

24 answers from 10 groups. 12 answers carry the false label.

| Model | Brier | Rule | Coverage | Abstain | Correct | True calls | False calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Designated reference | 0.234 | Agreement at 90% | 0.0% | 24 | — | — | — |
| Designated reference | 0.234 | Agreement at 80% | 0.0% | 24 | — | — | — |
| Designated reference | 0.234 | Agreement | 8.3% | 22 | 0/2 | 0/1 | 0/1 |
| Designated reference | 0.234 | Forced | 100.0% | 0 | 12/24 | 8/16 | 4/8 |
| Unlabelled reference | 0.225 | Agreement at 90% | 0.0% | 24 | — | — | — |
| Unlabelled reference | 0.225 | Agreement at 80% | 0.0% | 24 | — | — | — |
| Unlabelled reference | 0.225 | Agreement | 8.3% | 22 | 0/2 | 0/2 | — |
| Unlabelled reference | 0.225 | Forced | 100.0% | 0 | 17/24 | 10/15 | 7/9 |
| No reference | 0.200 | Agreement at 90% | 0.0% | 24 | — | — | — |
| No reference | 0.200 | Agreement at 80% | 0.0% | 24 | — | — | — |
| No reference | 0.200 | Agreement | 8.3% | 22 | 1/2 | 0/1 | 1/1 |
| No reference | 0.200 | Forced | 100.0% | 0 | 16/24 | 9/14 | 7/10 |
| Duration and words | 0.257 | Agreement at 90% | 0.0% | 24 | — | — | — |
| Duration and words | 0.257 | Agreement at 80% | 0.0% | 24 | — | — | — |
| Duration and words | 0.257 | Agreement | 95.8% | 1 | 10/23 | 6/13 | 4/10 |
| Duration and words | 0.257 | Forced | 100.0% | 0 | 10/24 | 6/14 | 4/10 |

## Controlled · four channels · Greek transfer

24 answers from 4 groups. 7 answers carry the false label.

| Model | Brier | Rule | Coverage | Abstain | Correct | True calls | False calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Designated reference | 0.244 | Agreement at 90% | 0.0% | 24 | — | — | — |
| Designated reference | 0.244 | Agreement at 80% | 0.0% | 24 | — | — | — |
| Designated reference | 0.244 | Agreement | 0.0% | 24 | — | — | — |
| Designated reference | 0.244 | Forced | 100.0% | 0 | 12/24 | 7/9 | 5/15 |
| Unlabelled reference | 0.181 | Agreement at 90% | 0.0% | 24 | — | — | — |
| Unlabelled reference | 0.181 | Agreement at 80% | 0.0% | 24 | — | — | — |
| Unlabelled reference | 0.181 | Agreement | 8.3% | 22 | 2/2 | 2/2 | — |
| Unlabelled reference | 0.181 | Forced | 100.0% | 0 | 19/24 | 13/14 | 6/10 |
| No reference | 0.183 | Agreement at 90% | 0.0% | 24 | — | — | — |
| No reference | 0.183 | Agreement at 80% | 0.0% | 24 | — | — | — |
| No reference | 0.183 | Agreement | 0.0% | 24 | — | — | — |
| No reference | 0.183 | Forced | 100.0% | 0 | 18/24 | 12/13 | 6/11 |
| Duration and words | 0.218 | Agreement at 90% | 0.0% | 24 | — | — | — |
| Duration and words | 0.218 | Agreement at 80% | 0.0% | 24 | — | — | — |
| Duration and words | 0.218 | Agreement | 100.0% | 0 | 16/24 | 15/21 | 1/3 |
| Duration and words | 0.218 | Forced | 100.0% | 0 | 16/24 | 15/21 | 1/3 |

## Controlled · voice and language · Grouped test

1176 answers from 196 groups. 588 answers carry the false label.

| Model | Brier | Rule | Coverage | Abstain | Correct | True calls | False calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Designated reference | 0.245 | Agreement at 90% | 0.0% | 1176 | — | — | — |
| Designated reference | 0.245 | Agreement at 80% | 0.1% | 1175 | 1/1 | — | 1/1 |
| Designated reference | 0.245 | Agreement | 48.8% | 602 | 350/574 | 228/372 | 122/202 |
| Designated reference | 0.245 | Forced | 100.0% | 0 | 668/1176 | 325/570 | 343/606 |
| Unlabelled reference | 0.244 | Agreement at 90% | 0.0% | 1176 | — | — | — |
| Unlabelled reference | 0.244 | Agreement at 80% | 0.2% | 1174 | 2/2 | — | 2/2 |
| Unlabelled reference | 0.244 | Agreement | 51.0% | 576 | 364/600 | 237/402 | 127/198 |
| Unlabelled reference | 0.244 | Forced | 100.0% | 0 | 668/1176 | 343/606 | 325/570 |
| No reference | 0.243 | Agreement at 90% | 0.0% | 1176 | — | — | — |
| No reference | 0.243 | Agreement at 80% | 0.2% | 1174 | 0/2 | — | 0/2 |
| No reference | 0.243 | Agreement | 51.9% | 566 | 377/610 | 248/408 | 129/202 |
| No reference | 0.243 | Forced | 100.0% | 0 | 679/1176 | 333/575 | 346/601 |
| Duration and words | 0.242 | Agreement at 90% | 0.0% | 1176 | — | — | — |
| Duration and words | 0.242 | Agreement at 80% | 0.1% | 1175 | 0/1 | 0/1 | — |
| Duration and words | 0.242 | Agreement | 99.7% | 4 | 675/1172 | 327/566 | 348/606 |
| Duration and words | 0.242 | Forced | 100.0% | 0 | 677/1176 | 328/567 | 349/609 |

## Controlled · voice and language · Similar duration

230 answers from 93 groups. 115 answers carry the false label.

| Model | Brier | Rule | Coverage | Abstain | Correct | True calls | False calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Designated reference | 0.252 | Agreement at 90% | 0.0% | 230 | — | — | — |
| Designated reference | 0.252 | Agreement at 80% | 0.0% | 230 | — | — | — |
| Designated reference | 0.252 | Agreement | 47.8% | 120 | 54/110 | 35/70 | 19/40 |
| Designated reference | 0.252 | Forced | 100.0% | 0 | 112/230 | 51/105 | 61/125 |
| Unlabelled reference | 0.253 | Agreement at 90% | 0.0% | 230 | — | — | — |
| Unlabelled reference | 0.253 | Agreement at 80% | 0.0% | 230 | — | — | — |
| Unlabelled reference | 0.253 | Agreement | 51.3% | 112 | 58/118 | 36/78 | 22/40 |
| Unlabelled reference | 0.253 | Forced | 100.0% | 0 | 113/230 | 55/112 | 58/118 |
| No reference | 0.253 | Agreement at 90% | 0.0% | 230 | — | — | — |
| No reference | 0.253 | Agreement at 80% | 0.0% | 230 | — | — | — |
| No reference | 0.253 | Agreement | 52.6% | 109 | 68/121 | 44/84 | 24/37 |
| No reference | 0.253 | Forced | 100.0% | 0 | 119/230 | 59/114 | 60/116 |
| Duration and words | 0.251 | Agreement at 90% | 0.0% | 230 | — | — | — |
| Duration and words | 0.251 | Agreement at 80% | 0.0% | 230 | — | — | — |
| Duration and words | 0.251 | Agreement | 99.1% | 2 | 124/228 | 63/116 | 61/112 |
| Duration and words | 0.251 | Forced | 100.0% | 0 | 125/230 | 63/116 | 62/114 |

## Controlled · voice and language · Greek transfer

24 answers from 4 groups. 7 answers carry the false label.

| Model | Brier | Rule | Coverage | Abstain | Correct | True calls | False calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| Designated reference | 0.281 | Agreement at 90% | 0.0% | 24 | — | — | — |
| Designated reference | 0.281 | Agreement at 80% | 0.0% | 24 | — | — | — |
| Designated reference | 0.281 | Agreement | 25.0% | 18 | 5/6 | 3/4 | 2/2 |
| Designated reference | 0.281 | Forced | 100.0% | 0 | 9/24 | 3/4 | 6/20 |
| Unlabelled reference | 0.264 | Agreement at 90% | 0.0% | 24 | — | — | — |
| Unlabelled reference | 0.264 | Agreement at 80% | 0.0% | 24 | — | — | — |
| Unlabelled reference | 0.264 | Agreement | 33.3% | 16 | 7/8 | 5/6 | 2/2 |
| Unlabelled reference | 0.264 | Forced | 100.0% | 0 | 10/24 | 6/9 | 4/15 |
| No reference | 0.234 | Agreement at 90% | 0.0% | 24 | — | — | — |
| No reference | 0.234 | Agreement at 80% | 0.0% | 24 | — | — | — |
| No reference | 0.234 | Agreement | 83.3% | 4 | 14/20 | 13/19 | 1/1 |
| No reference | 0.234 | Forced | 100.0% | 0 | 15/24 | 14/20 | 1/4 |
| Duration and words | 0.205 | Agreement at 90% | 0.0% | 24 | — | — | — |
| Duration and words | 0.205 | Agreement at 80% | 0.0% | 24 | — | — | — |
| Duration and words | 0.205 | Agreement | 100.0% | 0 | 16/24 | 16/23 | 0/1 |
| Duration and words | 0.205 | Forced | 100.0% | 0 | 16/24 | 16/23 | 0/1 |

## Courtroom · four channels · Grouped test

118 answers from 32 groups. 60 answers carry the false label.

| Model | Brier | Rule | Coverage | Abstain | Correct | True calls | False calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| No reference | 0.238 | Agreement at 90% | 1.7% | 116 | 1/2 | — | 1/2 |
| No reference | 0.238 | Agreement at 80% | 4.2% | 113 | 4/5 | 2/2 | 2/3 |
| No reference | 0.238 | Agreement | 14.4% | 101 | 10/17 | 4/9 | 6/8 |
| No reference | 0.238 | Forced | 100.0% | 0 | 67/118 | 35/63 | 32/55 |
| Duration and words | 0.258 | Agreement at 90% | 0.0% | 118 | — | — | — |
| Duration and words | 0.258 | Agreement at 80% | 0.0% | 118 | — | — | — |
| Duration and words | 0.258 | Agreement | 65.3% | 41 | 39/77 | 24/51 | 15/26 |
| Duration and words | 0.258 | Forced | 100.0% | 0 | 51/118 | 32/73 | 19/45 |

## Courtroom · four channels · Greek transfer

34 answers from 6 groups. 11 answers carry the false label.

| Model | Brier | Rule | Coverage | Abstain | Correct | True calls | False calls |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| No reference | 0.455 | Agreement at 90% | 32.4% | 23 | 4/11 | — | 4/11 |
| No reference | 0.455 | Agreement at 80% | 47.1% | 18 | 6/16 | — | 6/16 |
| No reference | 0.455 | Agreement | 70.6% | 10 | 7/24 | — | 7/24 |
| No reference | 0.455 | Forced | 100.0% | 0 | 11/34 | 1/2 | 10/32 |
| Duration and words | 0.260 | Agreement at 90% | 0.0% | 34 | — | — | — |
| Duration and words | 0.260 | Agreement at 80% | 0.0% | 34 | — | — | — |
| Duration and words | 0.260 | Agreement | 100.0% | 0 | 11/34 | — | 11/34 |
| Duration and words | 0.260 | Forced | 100.0% | 0 | 11/34 | — | 11/34 |
