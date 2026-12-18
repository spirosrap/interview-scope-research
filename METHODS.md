# Sources and methods

[Evaluation plan](PLAN.md) · [Implementation](evaluate.py) · [Full results](RESULTS.md)

## What was measured

V3 starts from private numerical feature tables prepared during earlier experiments. It tests whether separate models agree, how much that helps on unseen groups, and how often they decline a decision. A false call means the model selected the dataset's false condition. A false alarm is a false call on a designated truth. The experiment cannot measure a speaker's knowledge or intent.

* **Controlled recordings.** Yeni Dwi Rahayu, Chastine Fatichah, Anny Yuniarti, Yusti Probowati and Eka Alifia, [Multimodal Deception Detection Dataset with Personality Profiling across Indonesian Ethnic Groups](https://doi.org/10.5281/zenodo.17421590), 2025, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We transformed the released audio and landmarks into summary measurements. We used assigned conditions and ignored demographic and personality metadata. Each of 196 participants contributed two conditions for each of four items. Two fixed spans of the sequential landmark table yielded 145 complete visual records. The paired subset has 16 people with both reference recordings and at least one complete pair for testing. It is a convenience sample within the larger speech analysis. Landmark order, frame aspect and time alignment are approximate. Speech features use local retranscription with Whisper Base after short entries were found in the released text.
* **Courtroom clips.** Pérez-Rosas and colleagues, [Michigan multimodal deception study](https://lit.eecs.umich.edu/deceptiondetection/), [dataset description](https://public.websites.umich.edu/~zmohamed/resources.html). The matched comparison retains the 118 of 121 recordings eligible in the earlier experiment, grouped by case. Cases can include more than one speaker and repeated off-camera voices cannot be ruled out. The supplied text and case-derived labels are imperfect proxies.
* **Greek games.** The earlier study manually aligned 54 statements with participants' own reveals across four public game videos. We reuse the 34 previously eligible windows. The personal comparison restricts this further to the 24 later statements by returning participants. The first round is reserved in full for each person, with two designated truths used in the personal model. Text was transcribed locally with Whisper large-v3-turbo. The samples are short and edited. We omit source-to-person links and item-level annotations to avoid singling out speakers. A separate [Greek research collection](https://pergamosa.lib.uoa.gr/en/item/uoadl%3A5322551) was not used because we could not establish aligned, independently verified answers for this task.

## Features

[The field list](evaluate.py) fixes the input columns. Voice uses pitch and intensity statistics, voicing and pauses. Language uses speech rate, repetition, fillers, hedges and repairs. Face and eyes cover relative brow and lip movement, asymmetry, eye opening and blink-like events. Head and posture cover normalized head displacement, rotation, shoulder position and motion. The four models use 44 values. Two additional size fields give the standalone length control. The main channels may still encode length indirectly. Models see neither text nor identifying metadata.

The controlled personal reference uses only one earlier answer assigned to the truthful condition. This is a privileged reference. The unlabelled comparator averages all earlier reference rows. Each baseline is subtracted within person. Missing reference features remain missing until training-fold imputation. No courtroom baseline is assumed.

The folds and thresholds are fixed in [the plan](PLAN.md). Bootstrap intervals are descriptive. A missing interval means insufficient supporting groups or no variation in observed correctness. A label's precision depends on how common each condition is in the sample. It cannot be transferred to an unknown interview population by changing a display percentage.

## Private input interface

The public demo and tests use synthetic rows. Recomputing the empirical tables requires the original private inputs. The public repository does not reconstruct the earlier filtering, alignment or extraction from raw media. Use an external directory with three JSON arrays if you have equivalent authorized inputs.

| File | Keys beyond the common fields |
| --- | --- |
| `ctl.json` | `item` from 1 through 4, with both conditions per participant per item. Omit visual feature blocks and face count when unavailable. |
| `gr.json` | `round` in chronological order within participant, `originally_eligible` boolean. Keep all first-round rows. |
| `mich.json` | `originally_eligible` boolean. Use a case group instead of a person. |

Each row has a corpus-local integer `group`, binary `y` equal to 0 for designated true and 1 for designated false, quality fields `q.duration` in seconds and `q.face` in detected frames, and `x` mapping block names to dictionaries of numeric features. Use JSON null for unavailable measurements. See `demo()` for a complete synthetic example. Never commit input tables or raw outputs containing rows.

```sh
python evaluate.py --data "$PRIVATE_TABLES" > candidate.json
python verify.py "$PRIVATE_TABLES"
```

The verifier targets the published cohorts and reads the checked-in results. It rebuilds primary splits, imputations, standardization and fits through scikit-learn pipelines, checks the held-out and transfer counts, label-specific support and Brier scores, and reuses the same feature definitions and logistic settings. It is a numerical cross-check on the same material. Fresh validation requires new data. Reference run used Python 3.12, NumPy 2.5.5, SciPy 1.18.1 and scikit-learn 1.10.0.
