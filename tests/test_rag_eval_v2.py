import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from rag_eval.__main__ import compare, evaluate, load, main, retrieval_metrics
from rag_eval.demo import QUESTIONS, run_case
from rag_eval.report import render


def case(answer="GLB", relevant=None, retrieved=None):
    return {"case_id": "1", "question": "Which format?", "expected_answer": "GLB",
            "answer": answer, "relevant_ids": ["a"] if relevant is None else relevant,
            "retrieved": [{"id": "a", "text": "GLB"}] if retrieved is None else retrieved}


class RegressionTests(unittest.TestCase):
    def test_negation_not_passed(self):
        result = evaluate({"1": case(answer="Not GLB")})
        self.assertFalse(result["cases"][0]["pass"])
        self.assertIn("exact_answer_mismatch", result["cases"][0]["failure_signals"])

    def test_retrieval_failure_is_not_answer_failure(self):
        result = evaluate({"1": case(retrieved=[{"id": "b", "text": "PNG"}])})
        self.assertEqual(result["cases"][0]["failure_signals"], ["retrieval_coverage"])

    def test_metrics_rank(self):
        row = case(relevant=["a", "c"], retrieved=[{"id": "b"}, {"id": "a"}, {"id": "c"}])
        m = retrieval_metrics(row, 2)
        self.assertEqual(m["recall_at_k"], .5)
        self.assertEqual(m["precision_at_k"], .5)
        self.assertEqual(m["mrr_at_k"], .5)
        self.assertLess(m["ndcg_at_k"], 1)

    def test_unanswerable_no_retrieval_labels(self):
        self.assertIsNone(retrieval_metrics(case(relevant=[], retrieved=[]), 1)["recall_at_k"])

    def test_paired_regression(self):
        a, b = {"1": case()}, {"1": case(answer="PNG")}
        self.assertEqual(compare(evaluate(a), evaluate(b), a, b)["regressions"], ["1"])

    def test_changed_goldens_rejected(self):
        a, b = {"1": case()}, {"1": case(relevant=["other"])}
        with self.assertRaises(ValueError):
            compare(evaluate(a), evaluate(b), a, b)

    def test_duplicate_retrieved_ids_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / "x.jsonl"
            p.write_text(json.dumps(case(retrieved=[{"id":"a","text":"x"}]*2)))
            with self.assertRaises(ValueError):
                load(p)

    def test_demo_actual_retrieval(self):
        a = {x[0]: run_case(*x, False) for x in QUESTIONS}
        b = {x[0]: run_case(*x, True) for x in QUESTIONS}
        result = compare(evaluate(a, k=1), evaluate(b, k=1), a, b)
        self.assertEqual(len(result["fixes"]), 2)
        self.assertEqual(len(result["regressions"]), 0)

    def test_remote_judge_requires_consent_before_read(self):
        self.assertEqual(main(["nonexistent", "--judge-model", "gpt-4o-mini"]), 2)

    @patch("rag_eval.__main__.semantic_judge")
    def test_semantic_failure_gate(self, judge):
        judge.return_value = {"correctness": {"score": 1}, "answer_relevancy": {"score": 1},
                              "faithfulness": {"score": .1}}
        r = evaluate({"1": case()}, model="mock-judge")
        self.assertEqual(r["cases"][0]["failure_signals"], ["grounding"])

    def test_html_escapes_input(self):
        r = evaluate({"1": case(answer="<script>alert(1)</script>")})
        rendered = render({"candidate": r, "gate": {"passed": False}})
        self.assertNotIn("<script>", rendered)
        self.assertIn("&lt;script&gt;", rendered)

    def test_gate_exit_code(self):
        with tempfile.TemporaryDirectory() as folder:
            p, out = Path(folder)/"x.jsonl", Path(folder)/"report.json"
            p.write_text(json.dumps(case(answer="wrong")))
            self.assertEqual(main([str(p), "--output", str(out)]), 1)
            self.assertFalse(json.loads(out.read_text())["gate"]["passed"])


if __name__ == "__main__":
    unittest.main()
