# AgentLens

**AI 应用评测工作台 / AI Evaluation Workbench**

用一套固定的测试用例比较 AI 应用的两个版本，定位哪些问题被修复、哪些问题出现退化，并让评测结论能够追溯到具体的输入、回答和检索证据。

[English](README.md) · [下载体验包](https://github.com/Techdoll00/AgentLens/actions/runs/51970200651) · [在线预览（可能需要登录）](https://agentlens-studio-lnhs-projects.vercel.app/)

![AgentLens 实际运行的评测工作台](studio/media/overview.png)

*实际界面：六条 RAG 测试用例的离线版本对比结果。*

## 它解决什么问题？

AI 产品迭代以后，仅看一个总通过率，产品经理很难判断具体改动是否有效、哪些场景需要复测，以及应该如何向算法团队反馈。

AgentLens 接收已有评测工具的结果，将它们整理成可复核的质量验收工作台。

| 功能 | 实际交付 |
| :--- | :--- |
| 版本对比 | 原版与新版的通过率、检索质量及差异 |
| 回归定位 | 已修复、新增失败、持续失败、持续通过与不可比案例 |
| 个案复核 | 原始问题、参考答案、模型输出、断言与检索文档 ID |
| 数据查看 | 评测用例、标签和样本覆盖情况 |
| 评测接入 | 本地导入 AgentLens 或 Promptfoo 的评测报告 |

面向 AI 产品经理、测试团队和算法团队。不需要注册或 API Key 即可体验示例，导入的报告在浏览器内处理，不上传。

## 如何使用？

**第一步：打开示例。** 从[已通过验证的构建记录](https://github.com/Techdoll00/AgentLens/actions/runs/51970200651)下载 `agentlens-studio`，解压后打开 `index.html`。也可以从代码运行：

```bash
git clone https://github.com/Techdoll00/AgentLens.git
cd AgentLens
python -m http.server 8765 -d studio
```

浏览器打开 [localhost:8765](http://localhost:8765)，切换中文，点击「立即体验引导」。

**第二步：分析失败案例。** 引导将筛选出两条已修复案例。打开第 05 条，对照标准答案与原版、新版输出。

**第三步：导入自己的评测。** 点击 Import results，导入已有报告；也可以下载示例 JSON，了解数据格式。同一组测试 ID 和参考答案才能支持公平的版本比较。

| 首次体验引导 | 案例详情与证据 |
| :--- | :--- |
| ![首次使用引导实拍](studio/media/onboarding.png) | ![失败案例实际界面](studio/media/case-detail.png) |

[操作演示视频（MP4）](studio/media/walkthrough.mp4) · [完整产品首页](studio/media/landing.png) · [移动端截图](studio/media/mobile.png)

## 业务案例：创意设计软件智能客服

**业务问题：** 一个虚拟 3D 软件的智能客服，在用户问及商用许可时，误检索到了账单信息。

**实验方案：** 使用六条独立构造的问题与固定参考答案，对比词法检索原版和加入同义词扩展的新版。

| 第 05 条案例 | 原版 | 新版 |
| :--- | :--- | :--- |
| 用户问题 | business use permission（商用许可） | 同左 |
| 标准答案 | Allowed（允许） | 同左 |
| 实际回答 | Monthly invoice（月度账单） | Allowed（允许） |
| 评测结果 | 失败 | 通过 |

六条用例的离线短答案精确匹配结果由 **4/6 提升至 6/6**，修复两条，新增失败零条。可以查看[原始实验报告](studio/demo-report.json)和[实际 Promptfoo 验证记录](https://github.com/Techdoll00/AgentLens/actions/runs/51970200651)。

以上属于虚拟数据的确定性冒烟测试，并非线上业务提升、公开基准成绩或真实厂商政策。未使用任何雇主数据。

## 系统架构

```mermaid
flowchart LR
  A["业务用例与参考答案"] --> B["评测执行器"]
  C["迭代前后两个版本"] --> B
  B --> D["JSON / JSONL 报告"]
  D --> E["AgentLens 工作台"]
  E --> F["版本对比"]
  E --> G["案例证据"]
  F --> H["复核、修复与复测"]
  G --> H
```

- **评测执行层：** Promptfoo 或 AgentLens 离线 RAG 评测器生成评分和证据；可另行配置 DeepEval 语义评测适配器。
- **报告层：** 记录用例 ID、版本、参考答案、判定和检索证据。
- **产品层：** 统一导入、版本对比、个案详情与数据集查看。
- **协作层：** 产品与算法团队依据失败样本确定迭代优先级，修复后复用原有测试用例验收。

## 如何复现实验？

**离线 RAG 实验**（不需要模型密钥）：

```bash
python -m rag_eval.demo --out rag-demo
python -m rag_eval rag-demo/candidate.jsonl --baseline rag-demo/baseline.jsonl --k 1 --output rag-demo/report.json
```

将 `rag-demo/report.json` 导入工作台。指标和数据格式见 [RAG 评测文档](rag_eval/README.md)。

**Promptfoo 回放**（验证已有输出，不进行新的模型调用）：

```bash
cd studio
npx --yes promptfoo@0.128.0 eval -c promptfoo.config.json -o promptfoo-results.json --no-share
```

原版预期存在两条失败断言。评测其他模型或 Agent 时，需要配置自己的 Provider 与测试标准。

## 代码结构

| 目录 | 职责 |
| :--- | :--- |
| [studio/](studio/) | 双语产品首页、评测工作台、示例结果及自动录屏脚本 |
| [rag_eval/](rag_eval/) | 离线检索与回答评测器、可选语义评测 |
| [tests/](tests/) | 评测回归测试 |
| [.github/workflows/](.github/workflows/) | 自动化浏览器测试与评测回放 |
| [src/](src/) | 历史六层 Agent 评测框架，独立于新版工作台 |

[历史版本技术文档](https://github.com/Techdoll00/AgentLens/blob/1d6b897807edf73874f4090db39568c3e9a6f074/README_CN.md)

## 现阶段与扩展方向

RAG 质量评测和报告导入已经实现。Agent 任务成功率、AIGC 动作质量等方向可以通过专用评测适配器扩展，但目前没有实现对应的完整案例。工作台用于本地报告分析，不是模型托管、在线标注或生产监控平台。

开源致谢：[Promptfoo](https://github.com/promptfoo/promptfoo)（MIT）、可选 [DeepEval](https://github.com/confident-ai/deepeval)（Apache-2.0）。项目在既有工具之上构建评测报告和质量复核流程，不将上游引擎归为自己的原创成果。
