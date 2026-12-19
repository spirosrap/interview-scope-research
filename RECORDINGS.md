# Which existing recordings can test V4?

Search and access check, 19 December 2026. The priority was spoken Greek. A useful comparison needs an answer key established independently of behavior, a stable speaker identifier for grouping, separate reference answers and enough later answers to test both conditions. The four-channel model also needs synchronized speech and movement. Facial expressions alone cannot establish whether someone intends to deceive.

## Greek sources

I found no open Greek collection meeting those conditions in the sources checked. The [University of Athens corpus](https://www.openarchives.gr/aggregator-openarchives/edm/pergamos/000005-uoadl%3A3363002?language=en) and its [extension](https://pergamosa.lib.uoa.gr/en/item/uoadl%3A5322551) study real criminal-case interviews. The task requires both assigned conditions for the same speaker. A case outcome cannot establish an answer key for individual utterances. The [previous Greek games](GREEK_TEST.md) have a game reveal but lack controlled, matched prompts. Keep them as a separate test.

## Available now

Yeni Dwi Rahayu, Chastine Fatichah, Anny Yuniarti, Yusti Probowati and Eka Alifia Kusnanti released [a controlled study in Indonesian](https://zenodo.org/records/17421590) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). It contains 196 speakers with four items in two conditions each. The task involves describing theft footage. Version 1 provides audio and frame-level face and body coordinates. The authors keep the original video private. We used derived measurements, ignored demographic and personality fields and retained the assigned conditions. We checked the [updated metadata](https://zenodo.org/records/24387696) against all 1,568 original file labels. Condition labels and item numbers agree, and the participant groupings map one to one. The two releases describe the same study.

The [extension plan](EXTENSION_PLAN.md) specifies how to test more speakers from this study without using any four-channel training speaker in the test. The speech-only study previously covered the entire collection.

## Public dialogue transfer

The [University of Michigan Multimodal Dialog Deception release](https://web.eecs.umich.edu/~mihalcea/downloads.html) provides time-aligned annotations and a pointer to public videos. The [V5 transfer test](DIALOGUE.md) used guest descriptions from an English-language game. Its annotation rule defaults to deceptive unless the content supports a truthful description. Keep this task separate from assigned interview answers.

## Independent collections considered

| Collection | What would be tested | What limits access or comparison |
|---|---|---|
| [Miami University MU3D](https://sc.lib.miamioh.edu/items/79ac38da-cb8e-4eff-be92-ee8765a5c72c) | 80 people, four videos each, with both conditions for positive and negative statements. Could reserve one valence for references and score the other. | The [usage agreement](https://sc.lib.miamioh.edu/bitstreams/bb64eb6b-46c7-4cae-a2e6-2adf50bcca79/download) requires a signature and formal ethics review before research. It excludes commercial use. |
| [MDPE interview study](https://arxiv.org/html/2407.12274v1) | The study describes 193 participants. Each interview has 24 prompts, nine assigned false answers and three initial truthful warm-ups. | [Signed agreement and access code](https://huggingface.co/datasets/MDPEdataset/MDPE_Dataset) required. Prompts differ between conditions. Prespecify a cross-prompt evaluation and a warm-up rule. |
| [Bag of Lies](https://www.iab-rubric.org/old/index.php/bag-of-lies) | 325 recordings from 35 people describing images, with a choice of condition. | An authorized institutional signatory must request access. Check coverage of both conditions per speaker. |
| [Notre Dame DDPM](https://cvrl.nd.edu/projects/data/) | 70 people interviewed with designated deceptive responses, audio and multiple cameras. | License agreement. The catalog estimates 12 TB for the full release. |
| [Buyer–Seller Deception Game](https://ovgu-nit.github.io/deception/project/) | [Incentivized webcam interactions](https://www.sciencedirect.com/science/article/pii/S2667305326000116) with a card choice. | The project describes a future research release. I could not verify a public download with speaker IDs and an answer key. |
| [Columbia CXD](https://www.cs.columbia.edu/speech/cxd/) | 268 subjects speaking English in 134 conversations, with both conditions per subject. | The project describes a speech corpus. I could not verify a public four-channel release. |

No requests were sent and no agreements were accepted. For an independent check, MU3D has a useful pairing structure if the access and ethics requirements can be met. Both valence directions should be reported separately because the same speakers contribute twice. An interview study with randomized prompts would test a different question. Neither design by itself establishes performance in Greek.
