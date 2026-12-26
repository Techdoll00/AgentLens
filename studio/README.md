# AgentLens Evaluation Studio

A domain-agnostic, local-first results workbench. It is an independent frontend that consumes existing evaluation outputs, not a fork or a reimplementation of the evaluator.

## View

Run `python -m http.server 8765 -d studio` at the repository root and open http://localhost:8765. The bilingual landing links to `workspace.html`. Choose the guided demo and use the case inspector. The embedded six-case fictional software-support demo comes from the executed local AgentLens lexical-retrieval smoke test, not a production benchmark. You can compare variants, inspect failed/fixed cases, search the case list and view the source questions and reference answers. Import JSON files locally; no upload, account, model key or backend required.

## Reuse Promptfoo (MIT)

The included JSON config uses Promptfoo's Echo provider to replay the actual six-case extractive outputs from the local demo. The engine executes exact-match assertions. No API credentials or LLM generation are needed.

```bash
cd studio
npx --yes promptfoo@0.128.0 eval -c promptfoo.config.json -o promptfoo-results.json
```

Open the results viewer and import `promptfoo-results.json`. To evaluate your own agents, replace replay prompts with a provider and a fixed labeled dataset, or use the official provider adapters and assertions. Import supported Promptfoo JSON (version 3 envelope) or JSONL rows. Use stable case IDs, identical reference labels and one result per variant per case. Repeated trials require explicit aggregation outside this preview. Imported data stays in your browser.

Official sources: [Promptfoo source and license](https://github.com/promptfoo/promptfoo), [JSON output schema](https://www.promptfoo.dev/docs/integrations/ci-cd/), [Echo provider](https://www.promptfoo.dev/docs/providers/echo/). AgentLens uses upstream through its official CLI, not redistributed source. [DeepEval](https://github.com/confident-ai/deepeval) is supported through the existing optional RAG report adapter.

## Positioning

Reusable evidence workbench for AI quality: compare models, prompts, RAG strategies, task-completion and structured business checks. Domain-specific test packs and rubrics should be separate from the common engine and visuals. Initial public case: fictional software support. Next cases can use appropriately licensed public RAG or task-execution benchmarks. Multimodal motion/game evaluation requires separate adapters and validated measures; not implemented in this preview.

```mermaid
flowchart TD
  A[Versioned dataset and rubric] --> B[Promptfoo or other evaluator]
  B --> C[Result export]
  D[AgentLens offline and optional DeepEval] --> C
  C --> E[Local import and normalization]
  E --> F[Case comparison and evidence viewer]
  F --> G[Quality review and iteration]
```

## Validation

`node studio/test-import.cjs` validates the embedded JSON, frontend script syntax and relevant documented Promptfoo export fields against schema fixtures. Promptfoo replay was executed in GitHub Actions (10 passed, 2 expected failures, 0 execution errors). Browser screenshots and silent walkthrough are captured by the CI workflow. See its latest run for verification status. This is a preview, not a fully validated production platform.
