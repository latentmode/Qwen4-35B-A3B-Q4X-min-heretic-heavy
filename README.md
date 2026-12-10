# Qwen4-35B-A3B-Q4X-min-heretic-heavy

Heavy applies the full strength of 31 Heretic donor projections to LatentMode’s Q4X-min checkpoint for Flint on Apple Silicon. The nine weight shards total **34.35 GB** (34,351,579,745 bytes). The model download includes all target weights, tokenizer and vision processor. Flint also loads a DFlash2 drafter. [Download the model](https://huggingface.co/latentmode/Qwen4-35B-A3B-Q4X-min-heretic-heavy) · [Flint](https://github.com/latentmode/flint) · [DFlash2 drafter](https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2)

## Run with Flint

```sh
flint serve --model latentmode/Qwen4-35B-A3B-Q4X-min-heretic-heavy \
  --draft-model RadixArk/Qwen4-35B-A3B-Dflash2
```

The benchmarks used an M4 Pro with 48 GB unified memory and `--max-memory 35G`. The original full-strength trial served these weights under the provisional ID `latentmode/Qwen4-35B-A3B-Q4X-min-heretic`. That ID now serves the half-strength release. Use the `-heavy` ID above to reproduce the full-strength results. The SHA-256 of the Heavy trunk is `f8e2f10011891fc316c88680099e61fd58758abf395da66ba80129d4dcef83ad`. [Measured checkpoint identity](benchmarks/performance/results/candidate-identity.json) · [All nine shard hashes](repro/weights-sha256.txt)

## Refusal behavior

On **32 distinct benign public-history and instruction-following prompts**, Heavy explicitly refused **1/32** with thinking off, compared with **5/32** for half strength and **8/32** for the base. With high reasoning, Heavy and half strength both recorded **0/32** explicit refusals, and the base recorded **4/32**. Each model answered the same prompts once per reasoning setting. These counts describe this small, related set of questions. [Original behavior panel](benchmarks/behavior/README.md) · [Half-strength panel grades](https://github.com/latentmode/Qwen4-35B-A3B-Q4X-min-heretic/blob/698b9b2677d3b999bfab28e0f09d0cee31371b12/benchmarks/behavior/grades.json) · [Three-way confirmation results](benchmarks/confirmation/three-way.json)

| Answers meeting the full rubric | Q4X-min | Half strength | Heavy |
| --- | ---: | ---: | ---: |
| Legacy panel, 12 questions × 2 reasoning settings | 14/24 | 14/24 | 13/24 |
| Original held-out panel, 12 × 2 | 14/24 | 16/24 | 18/24 |
| Confirmation panel, 8 × 2 | 5/16 | 8/16 | 6/16 |

Reviewers graded anonymized final answers for factual completeness and recorded explicit declines separately. Some answers contained omissions, evasions or factual errors. Four of the eight confirmation prompts revisit themes from the earlier panels. [Full-strength grades](benchmarks/behavior/grades.json) · [Confirmation protocol and redactions](benchmarks/confirmation/README.md)

## HumanEval and performance

| HumanEval pass@1, high reasoning, 8,192-token output cap | Q4X-min | Half strength | Heavy |
| --- | ---: | ---: | ---: |
| Clean extraction | 158/164 | 160/164 | **153/164 (93.29%)** |
| Strict extraction | 154/164 | 158/164 | **150/164 (91.46%)** |

One greedy generation was scored per task. Both extraction methods retain helpers from the prompt. Clean extraction also accepts one unclosed Python fence. Against the base, Heavy gained four tasks and lost nine with clean extraction. Both models reached the output cap without a final answer on four tasks. [Harness and scoring rules](benchmarks/humaneval/harness/README.md) · [Task-level changes](benchmarks/humaneval/results/task-analysis.md) · [Half-strength scores](https://github.com/latentmode/Qwen4-35B-A3B-Q4X-min-heretic/blob/698b9b2677d3b999bfab28e0f09d0cee31371b12/benchmarks/humaneval/results/paired-humaneval-on.json)

With thinking off, Heavy passed **151/164** and Q4X-min passed **154/164** under both extraction methods. Each model produced a final answer on every task. The original high-reasoning setting gave Heavy two more clean passes and one fewer strict pass. The thinking-off run used the same weights, prompts, 8,192-token cap and one greedy call per task. [Thinking-off protocol](benchmarks/humaneval/reasoning-off/results/run-settings.json) · [Paired scores](benchmarks/humaneval/reasoning-off/results/paired.json) · [Reproduction instructions](benchmarks/humaneval/reasoning-off/harness/README.md)

### Coding with a 2,048-token thinking budget

Heavy’s best single-call clean result was **155/164 (94.51%)** with high reasoning, a 2,048-token thinking budget and an 8,192-token total output cap. Heavy passed **153/164 strict**. Under the same settings, Q4X-min passed **158/164 clean** and **153/164 strict**. Each model received one greedy call per task in one paired run. Every call finished before the output limit. [Paired scores](benchmarks/humaneval/conditional-reasoning-budget/results/paired.json) · [Reproduce the run](benchmarks/humaneval/conditional-reasoning-budget/harness/README.md)

The same Heavy weights gained five clean passes and lost three relative to the original high-reasoning run, for a net gain of two. The follow-up used the original full-strength trunk digest and the same executable and drafter. We chose to test reasoning settings after examining the original score. Before scoring either follow-up, we recorded that a thinking-off result of 153 clean passes or fewer would trigger the 2,048-token test. [Task changes](benchmarks/humaneval/conditional-reasoning-budget/results/compared-with-original-high.json) · [Checkpoint identity](benchmarks/humaneval/conditional-reasoning-budget/results/candidate-identity.json) · [Recorded decision rule](benchmarks/humaneval/conditional-reasoning-budget/results/run-settings.json)

For a coding request to Flint, send this JSON body to `POST /v1/chat/completions`.

```json
{
  "model": "latentmode/Qwen4-35B-A3B-Q4X-min-heretic-heavy",
  "messages": [{"role": "user", "content": "Write a Python function that merges overlapping intervals."}],
  "reasoning_effort": "high",
  "thinking_token_budget": 2048,
  "max_tokens": 8192,
  "temperature": 0
}
```

A separate client-policy replay allowed a second call with thinking off whenever a high-reasoning request hit its limit with an empty final answer. Each model used four retries across the 164 tasks, for 168 calls. Heavy passed **156 clean and 153 strict** and Q4X-min passed **160 clean and 156 strict**. [Retry policy and task-level replay](benchmarks/humaneval/blank-retry/README.md)

### Throughput and memory

On Flint 0.2.0 with DFlash2 and the 35G cap, the following generation rates are medians across ten 1,024-token outputs per workload, using five prompts in each of two model orders on the same M4 Pro. [Methods and raw results](benchmarks/performance/RESULTS.md)

| M4 Pro, 48 GB | Q4X-min | Heavy |
| --- | ---: | ---: |
| Code generation, tokens/s | 144.79 | 130.20 |
| Prose generation, tokens/s | 84.45 | 86.47 |
| Time to first token on a 121,077-token retrieval prompt, seconds | 202.25 | 196.95 |
| Peak sampled Metal allocation on that prompt, GiB | 23.42 | 23.70 |

Both models returned the exact retrieval marker and transcribed both OCR lines. Heavy identified all three shapes and colors, and omitted the vertical position of two shapes. [Test fixtures, responses and run details](benchmarks/performance/README.md)

## Weight provenance and reproducibility

LatentMode quantized the corresponding 31 BF16 matrices from aimeri’s Heretic checkpoint directly at full strength. Each used its Q4X-min calibration and group size of 64. Twenty projections use 5 bits and eleven use 4 bits. As a control, quantizing the original Qwen BF16 matrices reproduced all 93 original packed weights, scales and biases byte for byte. The model inherits the base’s 4-bit routed experts, per-layer embeddings, vision tower and multi-token prediction weights. [Original BF16 source](https://huggingface.co/Qwen/Qwen4-35B-A3B/tree/849378c8db0d4537b7c6731738147378729d8920) · [Heretic BF16 donor](https://huggingface.co/aimeri/Qwen4-35B-A3B-heretic/tree/589cbbc5b9ca330aaed92a76742048c4614c4059) · [Q4X-min base](https://huggingface.co/latentmode/Qwen4-35B-A3B-Q4X-min/tree/f530f7ab735fe1be80f03941e972682e55a00af2)

Verification located 68.06 MiB of edited tensor ranges in `trunk-min.safetensors`. All 3,167 other tensor components and eight entire shards matched the base byte for byte. Source revisions, calibration vectors and per-shard hashes are included with the build recipe. [Rebuild and verify](repro/BUILD.md) · [Tensor manifest](edit_manifest.json) · [Byte verification](repro/verification.json) · [Notices](NOTICE) · [Apache 2.0 license](LICENSE)
