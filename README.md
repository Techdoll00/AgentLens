# AgentLens

**AI evaluation workbench · AI 应用评测工作台**

Compare two versions of an AI application, find exactly which test cases improved or broke, and inspect the evidence behind each decision.

对比 AI 应用的迭代前后表现，定位修复与退化的案例，查看每条评测结论背后的证据。

[English](README.md) · [完整中文介绍](README_CN.md) · [Download demo](https://github.com/Techdoll00/AgentLens/actions/runs/51970200651) · [Online preview (sign-in may be required)](https://agentlens-studio-lnhs-projects.vercel.app/)

![AgentLens evaluation workspace — actual running interface](studio/media/overview.png)

*Actual interface, with results from the included six-case RAG experiment.*

## What it does

AgentLens sits **after** an evaluation runner. Instead of making a product manager read hundreds of raw test outputs, it converts paired test results into a reviewable release decision.

| Task | What AgentLens shows |
| :--- | :--- |
| Compare versions | Baseline vs. candidate, pass rates and retrieval metrics |
| Find regressions | Fixed, regressed, both passed, both failed, and incomparable cases |
| Review a failure | Input, reference, actual answers, assertions and retrieved document IDs |
| Inspect the test set | Cases, labels and data coverage |
| Reuse existing tools | Import AgentLens or Promptfoo reports locally |

Built for AI product, QA and applied ML teams. No account or API key is required to explore the demo. The browser viewer does not upload imported reports or invoke models.

## Try it in three steps

**1. Open the demo.** Download the `agentlens-studio` artifact from the [verified build](https://github.com/Techdoll00/AgentLens/actions/runs/51970200651), unzip it, and open `index.html`. Or start the repository locally:

```bash
git clone https://github.com/Techdoll00/AgentLens.git
cd AgentLens
python -m http.server 8765 -d studio
```

Open [localhost:8765](http://localhost:8765) and click **Try the guided demo**.

**2. Inspect a case.** Follow the guided steps to filter the two fixed cases, then open case 05 to compare old and new answers.

**3. Use your own results.** Select **Import results**, or download the sample JSON and inspect its shape. Matching case IDs and references allow a fair comparison.

| First-run guide | Case detail |
| :--- | :--- |
| ![Guided onboarding](studio/media/onboarding.png) | ![Actual failure evidence](studio/media/case-detail.png) |

[Watch the recorded walkthrough (MP4)](studio/media/walkthrough.mp4) · [Full landing page](studio/media/landing.png) · [Mobile screenshot](studio/media/mobile.png)

## Case study — technical support for creative software

**Problem.** A fictional 3D software support assistant retrieves billing information when a user asks about commercial-use rights.

**Experiment.** Compare a lexical retrieval baseline with a candidate that expands synonyms. Both versions use the same six independently constructed questions and reference answers.

| Case 05 | Baseline | Candidate |
| :--- | :--- | :--- |
| Question | business use permission | business use permission |
| Reference | Allowed | Allowed |
| Actual answer | Monthly invoice | Allowed |
| Verdict | Fail | Pass |

Across the six cases, the offline exact-answer score went from **4/6 to 6/6**, with two fixes and no newly failing paired cases. Review the [original experiment report](studio/demo-report.json) and [verified Promptfoo replay](https://github.com/Techdoll00/AgentLens/actions/runs/51970200651).

This is a deterministic smoke test on fictional data, not a production uplift, external benchmark, or real vendor policy. No employer data was used.

## System design

```mermaid
flowchart LR
  A["Test cases + references"] --> B["Evaluation runner"]
  C["Baseline + candidate"] --> B
  B --> D["JSON / JSONL report"]
  D --> E["AgentLens Studio"]
  E --> F["Version comparison"]
  E --> G["Case evidence"]
  F --> H["Review and iterate"]
  G --> H
```

- **Runner:** Promptfoo or AgentLens' offline RAG evaluator generates scores and evidence. An optional DeepEval adapter can be configured separately.
- **Report:** Normalized case IDs, variants, references, verdicts and retrieval evidence.
- **Studio:** Local import, paired comparison, case drill-down and dataset inspection.
- **Review:** Product and engineering teams use the results to prioritize fixes and rerun the same tests.

## Reproduce the experiment

**Offline RAG** (no model key):

```bash
python -m rag_eval.demo --out rag-demo
python -m rag_eval rag-demo/candidate.jsonl --baseline rag-demo/baseline.jsonl --k 1 --output rag-demo/report.json
```

Import `rag-demo/report.json` into the Studio. See [RAG evaluator docs](rag_eval/README.md) for metrics and trace formats.

**Promptfoo replay** (checks the existing outputs, without new model calls):

```bash
cd studio
npx --yes promptfoo@0.128.0 eval -c promptfoo.config.json -o promptfoo-results.json --no-share
```

Two baseline assertion failures are expected. To evaluate an actual model or Agent, configure a provider and your own tests in Promptfoo.

## Repository map

| Path | Responsibility |
| :--- | :--- |
| [studio/](studio/) | Bilingual product overview, result viewer, sample report and test capture |
| [rag_eval/](rag_eval/) | Offline retrieval and answer evaluator, optional semantic judge |
| [tests/](tests/) | Evaluation regression tests |
| [.github/workflows/](.github/workflows/) | Browser checks and evaluation replay |
| [src/](src/) | Historical six-layer Agent evaluator; separate from the current Studio |

[Historical implementation documentation](https://github.com/Techdoll00/AgentLens/blob/1d6b897807edf73874f4090db39568c3e9a6f074/README.md)

## Status and scope

RAG comparison and report import are implemented. Agent task success, AIGC motion quality and other domain-specific evaluation adapters are possible extensions, not implemented demonstrations. The Studio is a local report review tool, not a hosted model, data labeling service or live production monitoring system.

Credits: [Promptfoo](https://github.com/promptfoo/promptfoo) (MIT) and optional [DeepEval](https://github.com/confident-ai/deepeval) (Apache-2.0). Their existing engines and metrics are credited; AgentLens provides its own review workflow and offline example.
