# AgentLens

**让每一次 AI 产品改进都有证据。**

AgentLens 是一个本地优先的 AI 应用评测工作台，将不同评测框架的输出汇总到同一个界面，帮助产品、数据和算法团队对比版本、定位失败案例、检查质量回归。

[English](README.md) · [前端源码](studio/) · [Vercel 预览（可能需要登录）](https://agentlens-studio-lnhs-projects.vercel.app/) · [开发 PR](https://github.com/Techdoll00/AgentLens/pull/1)

> **V2 预览版**。不是新模型、模型托管服务或生产监控系统。新增示例均使用独立构造的虚拟数据。

## 产品实拍

[![AgentLens 双语展示页](studio/media/landing.png)](https://agentlens-studio-lnhs-projects.vercel.app/)

| 第一次使用引导 | 失败案例详情 |
| --- | --- |
| ![评测引导](studio/media/onboarding.png) | ![案例证据](studio/media/case-detail.png) |

[观看无音频操作视频（MP4）](studio/media/walkthrough.mp4) · [桌面看板](studio/media/overview.png) · [移动端长截图](studio/media/mobile.png)

截图及视频由自动化浏览器测试生成，不是效果图。[构建与媒体文件](https://github.com/Techdoll00/AgentLens/actions/workflows/studio-preview.yml)。

## 第一次如何使用？

不需要注册、不需要模型 API Key。

```bash
git clone -b rag-eval-v2-preview https://github.com/Techdoll00/AgentLens.git
cd AgentLens
python -m http.server 8765 -d studio
```

打开 [http://localhost:8765](http://localhost:8765)，点「立即体验引导」。

1. **体验示例：** 已加载原始方案（Baseline）与改进方案（Candidate）的结果。
2. **定位问题：** 点击已修复案例，查看第 05 条的新旧回答、标准答案及失败证据。
3. **导入自己的评测：** 下载示例 JSON 或点击 Import results。支持 AgentLens 报告及 Promptfoo JSON/JSONL 文件。数据仅在浏览器中处理，不上传。

你也可以从 [Actions 构建记录](https://github.com/Techdoll00/AgentLens/actions/workflows/studio-preview.yml) 下载体验包、解压后打开 HTML。

## 业务案例：创意软件智能客服

针对虚拟 3D 软件的技术支持问答，使用独立文档语料和固定测试问题比较原始词法检索与加入同义词扩展后的检索。

| 实验 | 原始版本 | 改进版本 |
|---|---:|---:|
| 短答案精确匹配通过数 | 4 / 6 | 6 / 6 |
| 修复的失败案例 | — | 2 |
| 新增失败案例 | — | 0 |

例如第 05 条，用户查询商用许可，旧版本误答账单信息 “Monthly invoice”，改进版本检索到了正确的许可文档，回答 “Allowed”。工作台可查看检索文档 ID、失败信号、原始结果及参考答案。

这是真实运行的虚拟数据冒烟测试，**不是生产业务收益、外部 Benchmark 成绩或真实厂商政策**。Promptfoo 通过 Echo Provider 复查已生成的回答，不调用额外模型。

## 系统架构

```mermaid
flowchart LR
  A[评测数据与业务标准] --> B[Promptfoo 或自定义执行器]
  A --> C[AgentLens 离线检索评测]
  D[可选 DeepEval 语义评测] --> C
  B --> E[JSON / JSONL 结果]
  C --> E
  E --> F[Studio 本地导入]
  F --> G[版本对比]
  F --> H[案例证据与复核]
  G --> I[质量决策]
  H --> I
```

## 如何运行自己的实验？

```bash
cd studio
npx --yes promptfoo@0.128.0 eval -c promptfoo.config.json -o promptfoo-results.json --no-share
```

原始版本预期存在两条失败断言。评测完成后导入生成的 JSON。真实业务接入可将 Echo Provider 替换成自己的模型、Agent API，配置实际评测用例和断言。

离线 RAG 评测及可选语义评分的技术用法见 [rag_eval 文档](rag_eval/README.md)。

## 目前能做什么，以及未来演进

| 已实现 | 后续规划（尚未实现） |
|---|---|
| 评测结果导入、版本对比、案例分析、数据集查看 | 数据集在线编辑、账号与团队协作 |
| 离线检索指标、精确匹配、Promptfoo 回放 | 可复现公开 Benchmark、人工与模型评委校准 |
| 结果报告、回归检测、引导流程 | Agent 执行、AIGC 动作或游戏玩法等垂直评测适配 |

AgentLens 希望做的是通用评测产品，而非绑定某一种应用。不同业务只需独立的数据、评测标准和适配器，不需要重复开发前端或底层算法。

## 开源致谢

核心评测框架复用 [Promptfoo](https://github.com/promptfoo/promptfoo)（MIT）和可选 [DeepEval](https://github.com/confident-ai/deepeval)（Apache-2.0）。项目不将上游评分算法归为自己的原创成果。历史 `src/` 不参与 V2 演示；新代码在 `studio/` 与 `rag_eval/`。
