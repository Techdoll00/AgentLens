# AgentLens · RAG quality gate (preview)

A small, model-agnostic release gate for retrieval-augmented generation. DeepEval provides optional semantic judging; AgentLens handles trace ingestion, comparable golden labels, retrieval metrics, per-case diagnostics and release regression reporting. It does not claim to implement a new LLM evaluation algorithm.

## Run without dependencies or keys (Python 3.10+)

From the repository root:

```bash
python -m rag_eval.demo --out rag-demo
python -m rag_eval rag-demo/candidate.jsonl --baseline rag-demo/baseline.jsonl --k 1 --output rag-demo/report.json
python -m rag_eval.report rag-demo/report.json --out rag-demo/report.html
python -m unittest discover -s tests -p test_rag_eval_v2.py
```

Open `rag-demo/report.html` in a browser. The demo uses a **fictional** documentation corpus and an actual lexical top-1 retriever, with/without a small synonym map. It returns an extractive short answer, not an LLM-generated answer. Expected smoke-test outcome: baseline 4/6, candidate 6/6, two fixed cases, zero regressions. These six designed examples validate wiring, **not** real-world retrieval uplift or model quality.

## Evaluate your own system

Export one JSON object per line for each run. Record the actual answer and the ranked documents emitted by your own RAG system, not an evaluator-generated mock. Choose stable document IDs and human-verified reference answers and relevant-document IDs.

```json
{"case_id":"format-01","question":"Which mesh export format is supported?","expected_answer":"GLB","answer":"GLB","relevant_ids":["export"],"retrieved":[{"id":"export","text":"Mesh export format: GLB."}],"latency_ms":34}
```

- Reference answers are required. Empty `relevant_ids` means retrieval metrics are not applicable (e.g. an unanswerable question); it does not mean retrieval passed. Review such cases separately.
- Baseline and candidate must have identical case IDs, questions, reference answers and relevant IDs.
- Retrieval metrics: Recall@k, Precision@k (denominator k), MRR@k, nDCG@k (binary relevance). Unscorable retrieval cases are excluded from averages; the report records the denominator.
- Offline answer scoring is exact normalized string matching, suitable only for short structured answers. It is not semantic correctness.
- Gate: configurable minimum per-run pass rate, minimum per-answer recall and zero newly failing cases. Exit codes: 0 pass, 1 quality failure, 2 evaluation/input error. Fault signals are diagnostic leads, not proven causal attribution.
- The report includes raw questions and answers. Store and share reports only when authorized; never upload employer or customer data. Example files are independently constructed.

## Optional DeepEval semantic judge

```bash
pip install -r rag_eval/requirements-judge.txt
# Configure the model's API key privately in your shell.
python -m rag_eval rag-demo/candidate.jsonl --baseline rag-demo/baseline.jsonl --k 1 --judge-model gpt-4o-mini --allow-remote-judge --output rag-demo/semantic-report.json
```

Uses DeepEval AnswerRelevancy, Faithfulness (full supplied retrieval context) and G-Eval reference-based correctness; retains scores and judge explanations. The default semantic threshold is 0.8, a configurable starting point, not a validated universal cutoff. Empty context with relevant labels is flagged. No context means faithfulness is not scored. Model calls can incur cost and send the supplied inputs to your configured provider; explicit consent flag is required. Do not send sensitive data. This adapter is implemented against the documented SDK interface, but live judge integration has not yet been executed in this preview. Mock-based unit tests verify the gate behavior, not the SDK itself.

DeepEval: [source and Apache-2.0 license](https://github.com/confident-ai/deepeval), [documentation](https://deepeval.com/docs/metrics-introduction). AgentLens uses the library as a dependency; it does not redistribute its source.

## Scope

This is an isolated preview alongside the legacy AgentLens package. The legacy mock dry-run and layer metrics are not used in this new path. Next validation: use a licensed public benchmark with fixed splits, compare two actual RAG configurations, and calibrate the judge against independently labeled samples. We do not report synthetic smoke tests as production performance.
