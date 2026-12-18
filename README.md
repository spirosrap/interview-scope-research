# Interview Scope Research

Can agreement between face, movement, voice and language models make a behavioral label more reliable? This repository tests that question on held-out recordings. The code reports aggregate errors and how often it declines to classify an answer. It does not rate anyone's honesty.

**New Greek test.** The earlier 19/24 result fell to **9/16** on four new players in comparable games. Always choosing true got 10/16. Only three of seven false calls matched the reveal. [See the new test, exclusions and within-player checks](GREEK_TEST.md).

**V3 did not reach 90% precision for both labels.** The strict rule required all channels to agree and the combined score to reach 90% in that direction. On controlled answers the rule abstained every time. The courtroom model transferred poorly to Greek speech, where seven of eleven confident false calls conflicted with the game's reveal.

[Interactive report · English / Ελληνικά](report.html) · [All results](RESULTS.md) · [Evaluation plan](PLAN.md) · [Sources and methods](METHODS.md) · [Aggregate data](results.json)

Download [report.html](report.html) and open the saved file locally to compare all four decision rules offline. The report opens on the new Greek players. Choose the earlier Greek sample to compare the same rule on the original players.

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

This is the public research companion to a local customization of [Interview Scope](https://github.com/jimclydegm/LieDetectorAstra6.3). It contains the V3 evaluation and reports. The application and the separate factual claim checker are outside this repository. No participant recordings, transcripts, individual outputs or model weights are distributed. Do not use these experiments to judge a person or make consequential decisions.
