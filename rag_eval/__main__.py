"""Offline RAG regression gate; optional DeepEval semantic judge."""
import argparse
import json
import math
import os
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from statistics import mean


def require(condition, message):
    if not condition:
        raise ValueError(message)


def normalize(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def load(path):
    cases = {}
    for number, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            require(isinstance(row, dict), "expected an object")
            for key in ("case_id", "question", "expected_answer", "answer"):
                require(isinstance(row.get(key), str), f"{key} must be a string")
            require(all(row[key].strip() for key in ("case_id", "question", "expected_answer")),
                    "case_id, question and expected_answer cannot be empty")
            require(row["case_id"] not in cases, "duplicate case_id")
            relevant = row.get("relevant_ids")
            require(isinstance(relevant, list) and all(isinstance(x, str) and x.strip() for x in relevant),
                    "relevant_ids must be an array of nonempty strings")
            require(len(relevant) == len(set(relevant)), "duplicate relevant IDs")
            retrieved = row.get("retrieved")
            require(isinstance(retrieved, list), "retrieved must be an array")
            for doc in retrieved:
                require(isinstance(doc, dict) and isinstance(doc.get("id"), str)
                        and doc["id"].strip() and isinstance(doc.get("text"), str)
                        and doc["text"].strip(), "retrieved entries need nonempty id and text")
            require(len({doc["id"] for doc in retrieved}) == len(retrieved), "duplicate retrieved IDs")
            if "latency_ms" in row:
                val = row["latency_ms"]
                require(type(val) in (float, int) and math.isfinite(val) and val >= 0,
                        "latency_ms must be finite and nonnegative")
            cases[row["case_id"]] = row
        except (ValueError, TypeError) as exc:
            raise ValueError(f"{path}:{number}: {exc}") from exc
    require(bool(cases), f"{path}: no cases")
    return cases


def retrieval_metrics(row, k):
    relevant = set(row["relevant_ids"])
    ids = [doc["id"] for doc in row["retrieved"][:k]]
    if not relevant:
        return dict(recall_at_k=None, precision_at_k=None, mrr_at_k=None, ndcg_at_k=None)
    hits = [int(doc_id in relevant) for doc_id in ids]
    dcg = sum(hit / math.log2(rank + 2) for rank, hit in enumerate(hits))
    ideal = sum(1 / math.log2(rank + 2) for rank in range(min(k, len(relevant))))
    return dict(recall_at_k=sum(hits) / len(relevant),
                precision_at_k=sum(hits) / k,
                mrr_at_k=next((1 / (i + 1) for i, hit in enumerate(hits) if hit), 0.0),
                ndcg_at_k=dcg / ideal)


def semantic_judge(row, model):
    # Opt out before importing SDK. Only called for an explicitly authorized remote run.
    os.environ["DEEPEVAL_TELEMETRY_OPT_OUT"] = "1"
    from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric, GEval
    from deepeval.test_case import LLMTestCase, SingleTurnParams

    case = LLMTestCase(input=row["question"], actual_output=row["answer"],
                       expected_output=row["expected_answer"],
                       retrieval_context=[doc["text"] for doc in row["retrieved"]])
    metrics = {
        "answer_relevancy": AnswerRelevancyMetric(model=model, async_mode=False),
        "correctness": GEval(name="Correctness",
            criteria="Compare actual output with the expected output. Penalize factual errors, contradictions, omissions and unjustified claims. Accept semantically equivalent phrasing.",
            evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT,
                               SingleTurnParams.EXPECTED_OUTPUT], model=model, async_mode=False),
    }
    # Empty context requires explicit review rather than asserting faithfulness.
    if row["retrieved"]:
        metrics["faithfulness"] = FaithfulnessMetric(model=model, async_mode=False)
    results = {}
    for name, metric in metrics.items():
        metric.measure(case)
        score = float(metric.score)
        require(math.isfinite(score) and 0 <= score <= 1, f"invalid judge score: {name}")
        results[name] = {"score": score, "reason": metric.reason}
    return results


def evaluate(cases, k=3, min_recall=1.0, model=None, min_semantic=0.8):
    results = []
    for case_id, row in sorted(cases.items()):
        scores = retrieval_metrics(row, k)
        exact = normalize(row["answer"]) == normalize(row["expected_answer"])
        scores["exact_answer"] = float(exact)
        judge = semantic_judge(row, model) if model else {}
        for name, result in judge.items():
            scores[name] = result["score"]
        failures = []
        if scores["recall_at_k"] is not None and scores["recall_at_k"] < min_recall:
            failures.append("retrieval_coverage")
        if model:
            if scores["correctness"] < min_semantic:
                failures.append("answer_correctness")
            if scores["answer_relevancy"] < min_semantic:
                failures.append("answer_relevancy")
            if scores.get("faithfulness", 1.0) < min_semantic:
                failures.append("grounding")
            if not row["retrieved"] and row["relevant_ids"]:
                failures.append("missing_context")
        elif not exact:
            failures.append("exact_answer_mismatch")
        # These labels are observations, not proof of causal attribution.
        results.append({"case_id": case_id, "pass": not failures, "failure_signals": failures,
                        "scores": scores, "judge": judge,
                        "question": row["question"], "answer": row["answer"],
                        "expected_answer": row["expected_answer"],
                        "relevant_ids": row["relevant_ids"],
                        "retrieved_ids": [doc["id"] for doc in row["retrieved"]],
                        "latency_ms": row.get("latency_ms")})
    names = sorted({key for row in results for key in row["scores"]})
    aggregates = {}
    for name in names:
        values = [row["scores"][name] for row in results if row["scores"].get(name) is not None]
        aggregates[name] = {"mean": mean(values) if values else None, "n": len(values)}
    return {"case_count": len(results), "passed": sum(row["pass"] for row in results),
            "pass_rate": sum(row["pass"] for row in results) / len(results),
            "metrics": aggregates,
            "failure_counts": dict(Counter(signal for row in results for signal in row["failure_signals"])),
            "settings": {"k": k, "min_recall": min_recall, "judge_model": model,
                         "min_semantic": min_semantic if model else None},
            "cases": results}


def compare(base, candidate, base_cases, candidate_cases):
    require(set(base_cases) == set(candidate_cases), "baseline and candidate must have identical case IDs")
    for key in base_cases:
        a, b = base_cases[key], candidate_cases[key]
        require(a["question"] == b["question"] and a["expected_answer"] == b["expected_answer"]
                and set(a["relevant_ids"]) == set(b["relevant_ids"]),
                f"golden labels changed for {key}")
    old = {row["case_id"]: row for row in base["cases"]}
    new = {row["case_id"]: row for row in candidate["cases"]}
    signals = {
        "regressions": [key for key in sorted(old) if old[key]["pass"] and not new[key]["pass"]],
        "fixes": [key for key in sorted(old) if not old[key]["pass"] and new[key]["pass"]],
    }
    signals["pass_rate_delta"] = candidate["pass_rate"] - base["pass_rate"]
    signals["metric_deltas"] = {
        name: candidate["metrics"][name]["mean"] - val["mean"]
        for name, val in base["metrics"].items()
        if val["mean"] is not None and candidate["metrics"].get(name, {}).get("mean") is not None
    }
    return signals


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", help="Candidate JSONL evaluation traces")
    parser.add_argument("--baseline", help="Baseline JSONL for paired comparison")
    parser.add_argument("--output", default="rag-report.json")
    parser.add_argument("--k", type=int, default=3)
    parser.add_argument("--min-recall", type=float, default=1.0)
    parser.add_argument("--min-pass-rate", type=float, default=1.0)
    parser.add_argument("--judge-model", help="Optional explicit DeepEval judge model")
    parser.add_argument("--allow-remote-judge", action="store_true")
    parser.add_argument("--min-semantic", type=float, default=0.8)
    args = parser.parse_args(argv)
    try:
        require(args.k >= 1, "k must be positive")
        require(all(0 <= x <= 1 for x in (args.min_recall, args.min_pass_rate, args.min_semantic)),
                "thresholds must be between 0 and 1")
        require(not args.judge_model or args.allow_remote_judge,
                "remote judging requires --allow-remote-judge; use only authorized data")
        candidate_cases = load(args.candidate)
        baseline_cases = load(args.baseline) if args.baseline else None
        # Reject unmatched goldens before paying for any judge calls.
        if baseline_cases is not None:
            compare({"cases": [], "pass_rate": 0, "metrics": {}},
                    {"cases": [], "pass_rate": 0, "metrics": {}},
                    baseline_cases, candidate_cases)
        settings = (args.k, args.min_recall, args.judge_model, args.min_semantic)
        result = evaluate(candidate_cases, *settings)
        report = {"candidate": result}
        if baseline_cases is not None:
            report["baseline"] = evaluate(baseline_cases, *settings)
            report["comparison"] = compare(report["baseline"], result, baseline_cases, candidate_cases)
        gate = result["pass_rate"] >= args.min_pass_rate and not report.get("comparison", {}).get("regressions")
        report["gate"] = {"passed": gate, "min_pass_rate": args.min_pass_rate, "allow_regressions": False}
        Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                                    encoding="utf-8")
        print(f"Candidate: {result['passed']}/{result['case_count']} passed | Gate: {'PASS' if gate else 'FAIL'}")
        if "comparison" in report:
            print(f"Fixed: {len(report['comparison']['fixes'])} | Regressed: {len(report['comparison']['regressions'])}")
        print(f"Report: {args.output}")
        return 0 if gate else 1
    except Exception as exc:
        print(f"Evaluation failed: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
