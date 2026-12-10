# HumanEval with a 2,048-token thinking budget

Use the 164-item [pinned oMLX HumanEval dataset](https://github.com/jundot/omlx/blob/7ddbe4bc0b529c7bb52d184f2b1f34e6c262598f/omlx/eval/data/humaneval.jsonl). The generator verifies its SHA-256, the order of its IDs, and the identity of the serving model. Each item receives one greedy request with `reasoning_effort=high`, a uniform 2,048-token thinking budget within 8,192 maximum completion tokens, the same Python prompt as the original high-reasoning comparison, and no system message from the client. It records the final text, hashes, finish reason, token counts and timings. Reasoning text and authentication headers are excluded from the records.

Start a separate local Flint server for each arm with the DFlash2 draft, a 35G memory budget, and the binary and libraries recorded in the results. Scoring uses the original macOS sandbox and the same fixed strict and clean extraction rules. The clean extractor accepts an unclosed opening Python fence. Neither extractor changes the implementation inside a function.

For each arm set `ARM` to `baseline` (normal Q4X-min) or `candidate` (full-strength Heretic), set `MODEL` to the served model ID and `URL` to its loopback URL including `/v1`. Set `DATA` to the pinned dataset file and, when applicable, set `FLINT_API_KEY` in the environment.

```sh
python3 flint_humaneval.py --arm "$ARM" --model "$MODEL" --data "$DATA" --base-url "$URL" --out "$ARM-completions.jsonl"
python3 score.py --data "$DATA" --infile "$ARM-completions.jsonl" --out "$ARM-scores.json"
```

Compare the two all-task scores.

```sh
python3 compare.py --baseline baseline-scores.json --candidate candidate-scores.json --out paired.json
```

Report this profile alongside the original uncapped high-effort and the thinking-off results. The recorded activation rule used the full-strength direct-answer score.
