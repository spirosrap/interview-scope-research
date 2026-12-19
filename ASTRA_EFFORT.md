# Does Max reasoning change the archive results?

**Both Medium and Max declined to give a percentage on all 12 target statements.** Max used 5.19 times as many tokens and took longer on every pair. The app keeps Medium as the default. Users can select either setting in [Interview Scope 1.1](https://github.com/spirosrap/interview-scope/tree/4125d96). This test could not measure accuracy.

[Plan recorded before inference](ASTRA_EFFORT_PLAN.md) · [Aggregate results](astra_effort.json) · [Scoring code](astra_effort.py) · [Synthetic tests](test_astra_effort.py)

## What we compared

Each of six speakers contributed one supported statement and one contradicted statement to the scored archive. The 12 excerpts totaled 124.74 seconds. We excluded the three practice examples. A pair used identical clip bytes, with the default English question, prompt and output schema from the [app at 8beceb4](https://github.com/spirosrap/interview-scope/blob/8beceb4/astra.mjs). We set the effort explicitly to `medium` or `max` and applied the same 8,192 output token ceiling. The order alternated across clips. Requests for different clips could overlap.

The API confirmed the requested effort on 24 distinct completed responses. Every review returned frames and audio, and the API acknowledged all 24 deletion requests. The model received no key to the answers, earlier response, video link or web tool. Familiar public footage may still have been recognizable. These selected clips cannot establish performance on new speakers.

| Metric | Medium | Max |
| --- | ---: | ---: |
| Completed reviews with frames and audio | 12 | 12 |
| Technical failures | 0 | 0 |
| Abstentions on supported statements | 6 of 6 | 6 of 6 |
| Abstentions on contradicted statements | 6 of 6 | 6 of 6 |
| Decisions | 0 of 12 | 0 of 12 |
| Accuracy on decisions | Undefined | Undefined |
| Caption segments | 49 | 48 |
| Assessments returned and aligned | 22 | 17 |
| Frames across all reads, including repeats | 314 | 1,321 |
| Median API response time | 16.93 s | 84.58 s |
| Input tokens | 52,445 | 257,903 |
| Output tokens | 7,077 | 50,785 |
| Reasoning tokens included in output | 104 | 30,705 |
| Total tokens | 59,522 | 308,688 |

Time runs from the start of each Responses request until its JSON was read. It excludes file upload, deletion, local media processing and playback. Latency can vary with service load. Frame counts may include the same moment more than once.

## Why the scores are empty

All 39 raw assessment entries had null confidence. All 39 survived the [app’s quote and timing checks](https://github.com/spirosrap/interview-scope/blob/4125d96/src/astraEstimates.ts). No numerical result went missing in the interface. Each setting made zero false alarms and zero misses because neither made a decision. There were no shared decisions, so neither paired accuracy nor a gain in accuracy can be estimated.

The archive labels concern whether later public evidence supports a claim. The prompt requires a separate quote from the speaker in the supplied recording that bears on what the speaker believed at the time. An isolated denial or admission can lack that evidence even if its historical record is clear. A useful next comparison would use longer passages containing relevant earlier or later statements, with a separate check of whether the supporting quote was correctly attributed. The present exercise cannot validate judging intent from expression or voice.

## Reproduction

To repeat the comparison, use the fixed inputs in the linked plan. Run both efforts independently on the same bytes. Keep the original responses and clip-level decisions private. Validate each returned effort, time range and media read before scoring. The API calls consume tokens. No API call is made by the aggregate script.

The script accepts a private JSON array of paired objects. Each has `label` set to `supported` or `contradicted` and one object each for `medium` and `max`. Each object has `effort`, `usable`, `estimate` (integer or null), `input`, `output`, `reasoning`, `cached`, `frames`, `deleted` and `ms`. Use the app’s validated target estimate. Count 50% or no estimate as an abstention. Run `python astra_effort.py private.json` to produce aggregate JSON. The tests use invented examples.
