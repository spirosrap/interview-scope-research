# Interview Scope Research

**Looking for the app?** [Interview Scope for Mac](https://github.com/spirosrap/interview-scope) has the source code, [screenshots](https://github.com/spirosrap/interview-scope#screenshots) and installation instructions. This repository contains the experiments. The app’s Astra review works independently of the local V3 and V7 models.

Can agreement between face, movement, voice and language models make a behavioral label more reliable? This repository tests that question on held-out recordings. The code reports aggregate errors and how often it declines to classify an answer. It does not rate anyone's honesty.

**Astra V3 · Did personal delivery measurements help?** The adjustment changed weights without changing any High decision. Both methods got seven of nine decisions right on ten newly tested English speakers. The new Greek sample was too small to publish. [Results](ASTRA_V3.md) · [Plan](ASTRA_V3_PLAN.md) · [Scorer](astra_v3.py).

**Astra V2 · Two readings and a final review.** On 12 new game speakers the previous combined method at High got seven of ten decisions right. V2 got one of two right and tied on ten pairs, including both new Greek pairs. It also fell short on the returning sample. [Results](ASTRA_V2.md) · [Plan](ASTRA_V2_PLAN.md) · [Scorer](astra_v2.py).

**Astra · Can stronger preferences reach 90% accuracy?** All four levels agreed in both orders on 20 of 36 public game pairs. They got 12 right and eight wrong. No rule reached 90% accuracy on more than two decisions. [Results](ASTRA_CONFIDENCE.md) · [Plan](ASTRA_CONFIDENCE_PLAN.md) · [Scorer](astra_confidence.py).

**Astra · Four reasoning levels.** High led on the 36 published game pairs, getting 18 of 29 consistent decisions right (62.1%). On the 22 pairs decided at every level, High got 14 right, XHigh and Max each got 13 and Medium got 12. No setting showed a consistent gain across languages. [Results](ASTRA_LEVELS.md) · [Plan](ASTRA_LEVELS_PLAN.md) · [Scorer](astra_levels.py).

**Astra · Combined analysis at Max.** On 36 published game pairs, Max made 16 consistent correct decisions and 11 mistakes. Medium made 14 correct decisions and 11 mistakes. Max used 5.30 times as many tokens overall and missed the cross-language criteria. [Results](ASTRA_COMBINED_MAX.md) · [Plan](ASTRA_COMBINED_MAX_PLAN.md) · [Scorer](astra_combined_max.py).

**Astra · Words, behavior or both.** On 31 shared game pairs, adding behavioral cues raised stable successes from 9 to 12 and mistakes from 6 to 10 compared with the previous video prompt. Behavior alone produced more errors than correct decisions across the full public game sample. [Results](ASTRA_CHANNELS.md) · [Plan](ASTRA_CHANNELS_PLAN.md) · [Prompts](astra_channels_prompts.json) · [Scorer](astra_channels.py).

**Astra · Earlier examples across languages.** Labeled examples improved the count of consistently correct pairs in English, Portuguese and French. They also increased errors in English and Portuguese. The candidate missed its transfer criteria. [Results](ASTRA_TRANSFER.md) · [Plan](ASTRA_TRANSFER_PLAN.md) · [Scorer](astra_transfer.py).

**Astra · Two statements by one speaker.** With both video orders tested, Astra consistently picked the contradicted statement in 6/6 public archive pairs. Captions alone matched every forced pick, mostly at 50/50. No Greek game pair had a stable correct choice. [Paired results](ASTRA_PAIRS.md) · [Plan](ASTRA_PAIRS_PLAN.md) · [Scorer](astra_pairs.py).

**Astra · Single-statement estimates in v1.2.** Medium returned percentages for all 12 archive targets. Six were neutral and six fell below 50%. It flagged none of the six contradicted answers. [Results and limitations](ASTRA_ESTIMATE.md) · [Plan](ASTRA_ESTIMATE_PLAN.md) · [Code](astra_estimate.py).

**Astra · Medium versus Max.** We ran 24 live reviews of 12 archive clips. Both settings abstained on every target statement. Max used 5.19 times as many tokens. Neither setting had measurable accuracy. [Results and timing](ASTRA_EFFORT.md) · [Plan](ASTRA_EFFORT_PLAN.md) · [Code](astra_effort.py).

**Astra and V3 · Greek videos.** The app returned no numerical estimate on 63 pre-reveal statements. A separate prompt forced Astra to choose one answer per trio. It got 6/10 later rounds right, tying always choosing third, and 6/11 earlier rounds. V3's highest score picked 2/10 and 8/11. [Statement and round results](ASTRA_GREEK.md) · [Plan](ASTRA_GREEK_PLAN.md) · [Code](astra_greek.py).

**V3 · Doubling the training answers.** Expanding training from 16 to 31 speakers improved controlled accuracy from 54/120 to 63/120. The later Greek sample fell from 9/16 to 7/16, with seven false alarms on ten true answers. The refit missed its targets. [Results](V3_REFIT.md) · [Plan](V3_REFIT_PLAN.md) · [Code](v3_refit.py).

**V3 · Follow-up on later recordings.** The unchanged four-channel formula got 54/120 controlled answers right. Always choosing true scored higher on each of four additional game samples. A stricter agreement rule missed its target. [Results and limitations](V3_FOLLOWUP.md) · [Plan](V3_FOLLOWUP_PLAN.md) · [Evaluation](v3_followup.py).

**V8 · Speech comparison on 19 new players.** V8 found the designated false statement in 4/26 English rounds and 8/28 Portuguese rounds. Speech V7 got 7/26 and 9/28. A later speaker audit found a grouping error in one Portuguese production. Excluding it gave V8 6/23. V8 reduced score error relative to V5, but uniform one-third shares had lower error in both languages. V8 remains experimental. [Results and limitations](V8.md) · [Plan](V8_PLAN.md) · [Formula](v8.py).

**V7 · Comparing statements by the same speaker.** On new players, V7 picked the designated false statement in 12/40 English and 10/21 Portuguese rounds. V5 scored 15/40 and 9/21. V6 scored 9/40 and 8/21. All three abstained at 90%. A position rule solved both small Greek pair tests. [Results and limitations](V7.md) · [Plan](V7_PLAN.md) · [Formula](v7.py).

**V6 · New speakers in three languages.** On tracked later answers V6 got 12/19 in English and 6/12 in French. V5 got 8/19 and 6/12. On all later statements V6 matched always choosing true in both languages. The two Greek players had no false reference, so only a separate true-reference check was possible. [Results and errors by label](TRANSFER.md) · [Plan](TRANSFER_PLAN.md).

**V6 · Same speakers, two formulas.** On 120 controlled answers from 20 speakers new to the four-channel test, V6 got **70 right (58.3%)** and V5 got **62 (51.7%)**. The gain came from one question where the assigned false answer was always longer. The fitted V6 model gave facial and eye movements zero weight. Neither version made any 90% calls. [Results and limitations](V6.md) · [Plan](V6_PLAN.md) · [Formula](v6.py).

**V5 · External test on Box of Lies.** The personalized model matched 7/17 annotations from eight guests. Always choosing false matched 12/17. The separate speech-only model matched 19/36 from twelve guests. Neither personalized model issued a decision at 90% in the main tests. [Results, exclusions and interpretation](DIALOGUE.md).

**V5 · Personalized calibration.** Revealing the first pair’s labels left accuracy at 28/60 in the controlled test and reduced it from 8/16 to 6/16 on the Greek games. Probability error did not improve. The 90% cutoff produced no calls. [Results and warm-up checks](CALIBRATION.md) · [Evaluation plan](CALIBRATION_PLAN.md).

**V4 · Additional controlled speakers.** On ten speakers with entirely new movement data, V4 got **29/60 labels** and **15/30 pairs** right. Of 41 false calls, 21 were errors. Requiring agreement left 13 calls, seven correct. This extends an Indonesian study previously used for speech analysis. [Results and uncertainty](EXTENSION.md) · [Existing recordings and access requirements](RECORDINGS.md).

**V4 · Within-speaker results.** Training on pairs of answers from the same person improved the ranking on the later Greek games from 7/17 to 9/17. Individual labels fell from 9/16 correct to 7/16. Even with the first round's answer key, the alternative method got only 8/16 right. [See the V4 comparison and its limits](WITHIN.md).

**V3 · Greek replication.** The earlier 19/24 result fell to **9/16** on four new players in comparable games. Always choosing true got 10/16. Only three of seven false calls matched the reveal. [See the new test, exclusions and within-player checks](GREEK_TEST.md).

**V3 did not reach 90% precision for both labels.** The strict rule required all channels to agree and the combined score to reach 90% in that direction. On controlled answers the rule abstained every time. The courtroom model transferred poorly to Greek speech, where seven of eleven confident false calls conflicted with the game's reveal.

[Interactive report · English / Ελληνικά](report.html) · [Within-speaker results](WITHIN.md) · [V3 tables](RESULTS.md) · [Evaluation plan](PLAN.md) · [Sources and methods](METHODS.md) · [Aggregate data](results.json)

Download [report.html](report.html) and open the saved file locally to compare the models offline. The report opens with the V4 comparison on the later Greek players. Select a model to inspect its errors and abstentions. The earlier V3 views retain all four original decision rules.

## What happened at the 90% cutoff

| Test | Answers | Groups | True calls | False calls | Correct calls | Abstained |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Controlled, four channels | 92 | 16 people | 0 | 0 | — | 92 |
| Controlled, voice and language | 1,176 | 196 people | 0 | 0 | — | 1,176 |
| Controlled four-channel model on Greek games | 24 | 4 people | 0 | 0 | — | 24 |
| Courtroom, four channels | 118 | 32 cases | 0 | 2 | 1/2 | 116 |
| Courtroom model on Greek games | 34 | 6 people | 0 | 11 | 4/11 | 23 |

Zero calls leave precision unknown. The 11 Greek false calls came from just two speakers. The controlled groups overlap, as do the two Greek tests. The reference model compares later answers with earlier answers designated as true. A case outcome or game reveal is an imperfect proxy for a person's intent.

**Would a lower cutoff help?** With agreement alone the personal voice and language model got 350/574 calls right. Among pairs of similar duration this fell to 54/110. With forced decisions the four-channel model using unlabelled context got 19/24 Greek statements right. That included 13/14 true calls and just 6/10 false calls. Always choosing true got 17/24. These are exploratory comparisons on previously examined material.

## Run a synthetic check

Use Python 3.12 and a fresh virtual environment. No API keys, network service or recordings are required for the evaluation once dependencies are installed.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python evaluate.py --demo
python report.py > preview.md
python report.py --html > preview.html
```

The demo generates random inputs unrelated to any participant. The two report commands render the published results from the aggregate file. [Methods](METHODS.md) explains the private feature-table interface and the additional verification command.

## Greek and English study kit

Download [study.html](study.html) and open the saved file locally. Rehearsal works without a camera or microphone. An optional adult recording session saves four references and sixteen randomized responses in a private ZIP. [The protocol and review checker](STUDY.md) explain how to verify the spoken numbers and reject incomplete blocks. No new participant recordings were used in the results above.

With the browser test dependencies described in the [study guide](STUDY.md), run `node test_report.mjs` to check both languages against the published counts.

## Scope

This is the public research companion to a local customization of [Interview Scope](https://github.com/jimclydegm/LieDetectorAstra6.3). It contains the V3 through V8 evaluations and reports. The application and the separate factual claim checker are outside this repository. No participant recordings, transcripts, individual outputs or model weights are distributed. Do not use these experiments to judge a person or make consequential decisions.
