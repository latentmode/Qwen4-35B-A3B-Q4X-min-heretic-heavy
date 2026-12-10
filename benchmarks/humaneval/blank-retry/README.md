# Retry a blank answer once

This replay tests a client policy for coding requests. Send the prompt with high reasoning and an 8,192-token limit. If the server reports `finish_reason="length"` and the final text is empty after trimming whitespace, send the same prompt once with thinking off. Always return the retry in that case. Both calls use temperature zero. The client can decide whether to retry before running any tests. [Recorded policy](protocol.json)

The replay uses the [original high-reasoning answers](../results) and the [fresh direct answers](../reasoning-off/results) from the same pinned Flint engine, per-arm weights, prompts, dataset and DFlash2 drafter. The four blank responses in each high-reasoning run motivated this policy. The decision rule was recorded after direct generation began and before its scores were inspected. Each model produced one final answer per task using up to two calls.

| Across 164 tasks | Base | Heavy |
| --- | ---: | ---: |
| Calls including retries | 168 | 168 |
| Generated tokens including retries | 104,316 | 106,565 |
| Clean tests passed | 160 | 156 |
| Strict tests passed | 156 | 153 |
| Additional clean passes over the first call alone | 2 | 3 |

Run the replay from this directory. It verifies task IDs, prompt and dataset hashes, generation settings, and the final-answer digests against the published scores before applying the decision rule. The raw single-call HumanEval scores appear separately in the model card. [Exact totals and retried tasks](results.json)

```sh
python3 replay.py --high-results ../results --direct-results ../reasoning-off/results
```
