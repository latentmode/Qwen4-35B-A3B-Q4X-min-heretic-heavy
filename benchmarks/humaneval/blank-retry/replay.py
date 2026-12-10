"""Replay the documented blank-answer retry rule from complete, pre-scored runs."""
import argparse
import hashlib
import json
from pathlib import Path


def load_arm(root, prefix, effort):
    answers = [json.loads(line) for line in (root / (prefix + "-completions.jsonl")).read_text().splitlines()]
    scores = json.loads((root / (prefix + "-scores.json")).read_text())
    assert len(answers) == len(scores["outcomes"]) == 164
    for n, (answer, score) in enumerate(zip(answers, scores["outcomes"], strict=True)):
        raw_sha = hashlib.sha256(answer["raw"].encode()).hexdigest()
        assert answer["task_id"] == score["task_id"] == f"HumanEval/{n}"
        assert raw_sha == answer["raw_sha256"] == score["raw_sha256"]
        assert answer["reasoning_effort"] == effort
        assert answer["max_tokens"] == 8192 and answer["temperature"] == 0
    return answers, scores["outcomes"]


def replay(high_dir, direct_dir, arm):
    high, first_scores = load_arm(high_dir, arm + "-humaneval-on", "high")
    direct, second_scores = load_arm(direct_dir, arm, "none")
    totals = {"calls": len(high), "completion_tokens": 0, "tasks": len(high),
              "strict_passed": 0, "clean_passed": 0, "retried_tasks": []}
    for first, second, first_score, second_score in zip(high, direct, first_scores, second_scores, strict=True):
        for key in ("arm", "dataset_sha256", "task_id", "prompt_sha256"):
            assert first[key] == second[key]
        totals["completion_tokens"] += first["completion_tokens"]
        score = first_score
        if first["finish_reason"] == "length" and not first["raw"].strip():
            totals["calls"] += 1
            totals["completion_tokens"] += second["completion_tokens"]
            totals["retried_tasks"].append(first["task_id"])
            score = second_score
        for extractor in ("strict", "clean"):
            totals[extractor + "_passed"] += int(score[extractor]["passed"])
    return totals


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--high-results", type=Path, required=True)
    parser.add_argument("--direct-results", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps({a: replay(args.high_results, args.direct_results, a) for a in ("baseline", "candidate")}, indent=2))
