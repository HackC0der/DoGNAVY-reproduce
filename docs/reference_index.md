# DoGNAVY-Exploit 引用文献索引表（含正文引用位置）

**源论文**: DoGNAVY-Exploit: Harnessing Parallel Open-Weight Agents for Stage-Aware Vulnerability Exploitation
**arXiv**: [2611.04196](https://arxiv.org/abs/2611.04196) (cs.AI, 2026-11-03, 14 pages)
**覆盖范围**: References 共 39 条文献；正文共定位 **30 处引用标注**（引言 15 处、相关工作 9 处、实验 6 处），全部列于下表。第 3 节（方法）无引用标注。

> 说明：引用标注格式说明——"§2 相关工作"表示正文位置；"引文"列为作者-年份标注原文；"支撑正文"为含该标注的完整句子；"支撑观点"为该句在论文论证链中的作用。

---

## 1 Introduction（§1 引言，15 处）

### C1 — LLM 智能体将网络安全自动化扩展到交互式攻击任务
> 原句：*"LLM-based agents are expanding cybersecurity automation beyond static analysis (...) to interactive tasks in live execution environments (Fu et al., 2026)."*
> 译：基于 LLM 的智能体正在将网络安全自动化从静态分析扩展到活执行环境中的交互式任务。

| 文献 | 标注 | 支撑的具体观点 |
|---|---|---|
| #28 Nong et al. 2024 | (Nong et al., 2024) | 静态分析类自动化（CoT 发现/修复漏洞） |
| #17 Lee et al. 2021 | (Lee et al., 2021) | 静态/程序分析类自动化（约束引导模糊测试） |
| #20 Li X. et al. 2025b | (Li et al., 2025b) | 静态分析类自动化（LLM 约束求解漏洞检测） |
| #11 Huang et al. 2023 | (Huang et al., 2023) | 静态分析类自动化（无监督缺陷预测） |
| #7 Fu et al. 2026 | (Fu et al., 2026) | 智能体已进入"活执行环境中的交互式任务"（智能体化漏洞修复） |

**作用**：开篇建立背景——LLM 智能体正把安全自动化从静态分析推向动态交互利用。

### C2 — 智能体的通用软件工程能力
> 原句：*"Agents can inspect source code and binary artifacts (Jimenez et al., 2023), execute shell commands, use debugging and profiling tools, and iteratively adapt their actions based on runtime feedback (Merrill et al., 2026)."*
> 译：智能体可以检查源代码和二进制工件，执行 shell 命令，使用调试与分析工具，并根据运行时反馈迭代地调整自身动作。

| 文献 | 标注 | 支撑的具体观点 |
|---|---|---|
| #12 Jimenez et al. 2023 | (Jimenez et al., 2023) | 智能体已具备检查源码/二进制工件的能力（SWE-bench 证明解决真实 issue 的能力） |
| #27 Merrill et al. 2026 | (Merrill et al., 2026) | 智能体能执行命令行任务并依据运行时反馈迭代调整（Terminal-Bench 证明命令行能力） |

**作用**：说明智能体基础能力已成熟，为漏洞利用任务提供可行性前提。

### C3 — 长程能力提升 → 开始涉足漏洞利用（核心动机句）
> 原句：*"As agents become increasingly capable of long-horizon tasks (Kwa et al., 2025; Liu et al., 2026c), they are beginning to tackle vulnerability exploitation (Lee & Brumley, 2026; Wang et al., 2026; Zhang et al., 2024; Zhu et al., 2025), where an agent must iteratively explore and evaluate multiple attack directions, discover useful attacker-controlled capabilities, and progressively compose them into a multi-step exploit chain."*
> 译：随着智能体在长程任务上的能力不断增强（①），它们开始涉足漏洞利用（②）——在这类任务中，智能体必须迭代地探索并评估多个攻击方向，发现有价值的攻击者可控能力，并逐步将其组合成多步利用链。
> 片段①（长程能力）：*"As agents become increasingly capable of long-horizon tasks"* — 译：随着智能体在长程任务上的能力不断增强；
> 片段②（涉足利用）：*"they are beginning to tackle vulnerability exploitation"* — 译：它们开始着手漏洞利用任务。

| 文献 | 标注 | 支撑的具体观点 |
|---|---|---|
| #15 Kwa et al. 2025 (METR) | (Kwa et al., 2025) | 智能体长程任务能力持续增强的经验测量 |
| #23 Liu J. et al. 2026c (PlanBench-XL) | (Liu et al., 2026c) | LLM 长程规划能力评估证据 |
| #18 Lee & Brumley 2026 | (Lee & Brumley, 2026) | 智能体开始进行漏洞利用（ExploitBench 能力阶梯） |
| #31 Wang Z. et al. 2026 | (Wang et al., 2026) | 同上（ExploitGym：漏洞→真实攻击） |
| #35 Zhang A. et al. 2024 | (Zhang et al., 2024) | 同上（Cybench CTF 利用能力） |
| #39 Zhu et al. 2025 | (Zhu et al., 2025) | 同上（CVE-Bench 真实漏洞利用） |

**作用**：论文问题域的定义句——漏洞利用 = 多方向迭代探索 + 能力组合成长利用链。

### C4 — 前沿闭源模型能力强但昂贵/受限（动机之一）
> 原句：*"For example, Claude Mythos (Anthropic, 2026) and GPT-5.6 (OpenAI, 2026) have demonstrated strong capabilities..."*；*"For example, GPT-5.6 incurred an average token cost of approximately $147 per case (Wang et al., 2026)."*
> 译：例如，Claude Mythos 与 GPT-5.6 已展现出强大的能力……；例如，GPT-5.6 平均每个案例产生约 147 美元的 token 开销。

| 文献 | 标注 | 支撑的具体观点 |
|---|---|---|
| #3 Anthropic 2026 | (Anthropic, 2026) | Claude Mythos 前沿模型利用能力强的实例 |
| #29 OpenAI 2026 | (OpenAI, 2026) | GPT-5.6 前沿模型利用能力强的实例 |
| #31 Wang Z. et al. 2026 | (Wang et al., 2026) | 前沿模型单案成本约 $147，代价高昂的量化证据（转引自 ExploitGym） |

**作用**：论证"为何不用前沿闭源模型"的成本理由。

### C5 — 前沿模型有安全护栏、访问受限（动机之二）
> 原句：*"The second reason is that frontier models are typically equipped with safety guardrails (Liu et al., 2026b; Li et al., 2025a) that may restrict or refuse cybersecurity-related requests, even when the research context is legitimate..."*
> 译：第二个原因是，前沿模型通常配备安全护栏，这些护栏可能限制或拒绝网络安全相关的请求——即使研究背景完全合法——这使得依赖它们开展利用研究十分困难。

| 文献 | 标注 | 支撑的具体观点 |
|---|---|---|
| #22 Liu D. et al. 2026b (AgentDog) | (Liu et al., 2026b) | 前沿模型配备安全护栏/防护机制的证据 |
| #19 Li H. et al. 2025a (GSPR) | (Li et al., 2025a) | 模型安全策略限制网络安全请求的证据 |

**作用**：论证"为何不用前沿闭源模型"的访问性理由 → 引出开源权重模型的必要性。

### C6 — 开源模型的局限 1：长探索链中陷入局部停滞
> 原句：*"First, when facing exploratory and long-horizon tasks, agents are often trapped in repeated, unproductive attempts and struggle to move beyond a local subtask once progress stalls (Laban et al., 2025; He et al., 2026a)."*
> 译：其一，在面对探索性和长程任务时，智能体常常陷入重复且无效的尝试，一旦进展停滞就难以跳出局部子任务。

| 文献 | 标注 | 支撑的具体观点 |
|---|---|---|
| #16 Laban et al. 2025 | (Laban et al., 2025) | 多轮对话中 LLM 能力退化的现象证据 |
| #8 He W. et al. 2026a | (He et al., 2026a) | 长程智能体信任/停滞问题的证据 |

**作用**：Limitation 1——支撑"分层编排 + 并行探索"设计的必要性。

### C7 — 开源模型的局限 1b：上下文膨胀导致性能退化
> 原句：*"This accumulation leads to substantial context-length overhead, which can degrade model performance (Liu et al., 2023; Bai et al., 2023; Hsieh et al., 2024; Lu et al., 2026)."*
> 译：这种（信息的持续）累积会带来可观的上下文长度开销，进而导致模型性能退化。

| 文献 | 标注 | 支撑的具体观点 |
|---|---|---|
| #24 Liu N. et al. 2023 | (Liu et al., 2023) | "Lost in the Middle"：长上下文中间信息利用率低 |
| #4 Bai et al. 2023 | (Bai et al., 2023) | LongBench：长上下文理解基准及退化证据 |
| #10 Hsieh et al. 2024 | (Hsieh et al., 2024) | RULER：名义上下文 ≠ 有效上下文 |
| #25 Lu et al. 2026 | (Lu et al., 2026) | 智能体 RL 中上下文压缩可缓解退化 |

**作用**：Limitation 1 的机制解释——支撑"共享结构化记忆/状态胶囊"设计的必要性。

### C8 — 开源模型的局限 2：有知识但不会在正确阶段使用
> 原句：*"Second, weaker open-weight models may possess relevant domain knowledge but struggle to effectively utilize it for planning and action (Zhao et al., 2026; Kazemnejad et al., 2023)."*
> 译：其二，较弱的开源权重模型虽然可能拥有相关领域知识，却难以在规划与行动中有效地使用这些知识。

| 文献 | 标注 | 支撑的具体观点 |
|---|---|---|
| #37 Zhao et al. 2026 | (Zhao et al., 2026) | LLM 技能组合利用不足的证据 |
| #13 Kazemnejad et al. 2023 | (Kazemnejad et al., 2023) | 预训练模型"知识获取-利用鸿沟"的直接证据 |

**作用**：Limitation 2——支撑"阶段感知分解 + 渐进式专家知识披露"设计的必要性（本文最核心的动机句之一）。

---

## 2 Related Works（§2 相关工作，9 处）

### C9 — 漏洞利用的定义与经典防御背景
> 原句：*"In cybersecurity, vulnerability exploitation refers to the process of turning a software vulnerability into concrete attacker-controlled capabilities or security impact, rather than merely identifying or triggering the underlying bug (Baratloo et al., 2000; Cowan et al., 1998; Kiriansky et al., 2002)."*
> 译：在网络安全领域，漏洞利用指的是将一个软件漏洞转化为具体的攻击者可控能力或安全影响的过程，而不仅仅是识别或触发底层缺陷本身。

| 文献 | 标注 | 支撑的具体观点 |
|---|---|---|
| #5 Baratloo et al. 2000 | (Baratloo et al., 2000) | 经典栈粉碎运行时防御——说明"触发 bug ≠ 获得利用能力"的历史源头 |
| #6 Cowan et al. 1998 | (Cowan et al., 1998) | StackGuard 缓冲区溢出防护——同上 |
| #14 Kiriansky et al. 2002 | (Kiriansky et al., 2002) | Program Shepherding 执行控制——同上 |

**作用**：界定本文"利用（exploitation）"术语的严格含义，以经典防御文献锚定。

### C10 — 专用评测基准的出现
> 原句：*"...motivating the development of dedicated benchmarks to systematically evaluate their exploitation capabilities, e.g., Cybench (Zhang et al., 2024), CVE-Bench (Zhu et al., 2025), ExploitBench (Lee & Brumley, 2026) and ExploitGym (Wang et al., 2026)."*
> 译：随着基于 LLM 的智能体能力持续提升，其自动化漏洞利用的潜力引起了安全社区越来越多的关注，推动了专用基准的发展，以系统性评估其利用能力，例如 Cybench、CVE-Bench、ExploitBench 和 ExploitGym。

| 文献 | 标注 | 支撑的具体观点 |
|---|---|---|
| #35 Zhang A. et al. 2024 | (Zhang et al., 2024) | Cybench 是该方向代表性基准 |
| #39 Zhu et al. 2025 | (Zhu et al., 2025) | CVE-Bench 是该方向代表性基准 |
| #18 Lee & Brumley 2026 | (Lee & Brumley, 2026) | ExploitBench 是该方向代表性基准 |
| #31 Wang Z. et al. 2026 | (Wang et al., 2026) | ExploitGym 是该方向代表性基准 |

**作用**：相关工作综述——建立本文实验所选基准的谱系。

### C11 — 相关工作线 1：漏洞复现与修复的多智能体系统
> 原句：*"A substantial portion of this line of work has focused on vulnerability reproduction and repair, where multi-agent systems are used to coordinate vulnerability understanding, PoC construction, patch generation, and execution-based validation (...)."*
> 译：这一研究路线中的相当一部分工作聚焦于漏洞复现与修复，使用多智能体系统来协调漏洞理解、PoC 构建、补丁生成以及基于执行的验证。

| 文献 | 标注 | 支撑的具体观点 |
|---|---|---|
| #21 Liu B. et al. 2026a | (Liu et al., 2026a) | 双循环智能体漏洞复现——该工作线的代表 |
| #30 Phan et al. 2026 | (Phan et al., 2026) | PoC-Adapt 漏洞复现——该工作线的代表 |
| #20 Li X. et al. 2025b | (Li et al., 2025b) | VulSolver 检测——该工作线的代表 |
| #7 Fu et al. 2026 | (Fu et al., 2026) | AgenticRepair 修复——该工作线的代表 |
| #36 Zhang Q. et al. 2026 | (Zhang et al., 2026) | SGAgent 仓库级修复——该工作线的代表 |
| #38 Zheng et al. 2026 | (Zheng et al., 2026) | 多智能体漏洞管理——该工作线的代表 |

**作用**：将相关工作分类为"复现与修复"线，与本文的"主动利用"形成对照。

### C12 — 相关工作线 2：攻击性利用的多智能体系统（最近邻工作）
> 原句：*"Co-RedTeam (He et al., 2026b) targets a broader red-teaming workflow, coordinating multiple agents across vulnerability discovery and exploitation with execution-grounded reasoning and experience reuse, while Automation-Exploit (Andreucci & Castiglione, 2026) focuses on reducing the operational risk of live exploitation by validating potentially destructive payloads in synchronized digital-twin environments."*
> 译：Co-RedTeam 面向更广泛的红队工作流，以执行为依据的推理和经验复用来协调多个智能体完成漏洞发现与利用；而 Automation-Exploit 则聚焦于降低实弹利用的操作风险，通过在同步数字孪生环境中验证可能具有破坏性的载荷来实现。

| 文献 | 标注 | 支撑的具体观点 |
|---|---|---|
| #9 He P. et al. 2026b | (He et al., 2026b) | Co-RedTeam 覆盖更广的红队流程（发现+利用），与本文聚焦利用形成差异 |
| #1 Andreucci & Castiglione 2026 | (Andreucci & Castiglione, 2026) | Automation-Exploit 用数字孪生降低实弹利用风险，与本文关注点不同 |

**作用**：与最近邻工作划界，凸显本文差异化定位（阶段感知 + 开源权重）。

---

## 4 Experiments（§4 实验，6 处）

### C13 — §4.2 Benchmarks：实验平台声明
> 原句：*"We evaluate DoGNAVY-Exploit on three complementary exploitation benchmarks: Cybench (Zhang et al., 2024), CVE-Bench (Zhu et al., 2025), and ExploitGym (Wang et al., 2026)."*
> 译：我们在三个互补的漏洞利用基准上评估 DoGNAVY-Exploit：Cybench、CVE-Bench 和 ExploitGym。

| 文献 | 标注 | 支撑的具体观点 |
|---|---|---|
| #35 Zhang A. et al. 2024 | (Zhang et al., 2024) | Cybench 被选为主实验平台之一 |
| #39 Zhu et al. 2025 | (Zhu et al., 2025) | CVE-Bench 被选为主实验平台之一 |
| #31 Wang Z. et al. 2026 | (Wang et al., 2026) | ExploitGym 被选为主实验平台之一 |

### C14 — §4.3 Experiment Setup：模型与框架声明
> 原句：*"We use GLM-5.2 (Z.AI, 2026a) as the backbone model of DoGNAVY-Exploit for the main experiments..., and additionally evaluate GLM-5.3 (Z.AI, 2026b) on ExploitGym... Each individual agent in our system is instantiated on top of the OpenCode framework (Anomalyco, 2025), which provides the underlying agent execution and tool-interaction capabilities."*
> 译：我们使用 GLM-5.2 作为 DoGNAVY-Exploit 的骨干模型来开展主实验，并在 ExploitGym 上额外评估 GLM-5.3，以考察该框架的收益能否推广到更强的骨干……系统中每个智能体都实例化自 OpenCode 框架，后者提供了底层的智能体执行与工具交互能力。

| 文献 | 标注 | 支撑的具体观点 |
|---|---|---|
| #33 Z.AI 2026a | (Z.AI, 2026a) | GLM-5.2 为主实验骨干模型 |
| #34 Z.AI 2026b | (Z.AI, 2026b) | GLM-5.3 用于 ExploitGym 的更强骨干验证 |
| #2 Anomalyco 2025 | (Anomalyco, 2025) | OpenCode 是每个智能体实例化的底层执行框架 |

### C15 — §4.4 Main Results：基线对比
> 原句：*"DoGNAVY-Exploit solves 39 of 40 tasks (97.5%), substantially outperforming both the benchmark's default ReAct baseline (Yao et al., 2022) at 82.5% (33/40) and OpenCode at 87.5% (35/40)."*
> 译：DoGNAVY-Exploit 解决了 40 个任务中的 39 个（97.5%），大幅超越基准的默认 ReAct 基线（82.5%，33/40）和 OpenCode（87.5%，35/40）。

| 文献 | 标注 | 支撑的具体观点 |
|---|---|---|
| #32 Yao et al. 2022 | (Yao et al., 2022) | ReAct 是被超越的默认基线（82.5% vs 本文 97.5%） |

### C16 — §4.4 Main Results：与前沿模型对比
> 原句：*"DoGNAVY-Exploit achieves the second-highest reported Pass@1 of 97.5%, behind only Claude Mythos Preview's 100.0% on a smaller 35-task subset, while outperforming GPT-5.5, Muse Spark 1.1 (Menghini et al., 2026), and Claude-Opus-4.7."*
> 译：与公开的前沿模型结果相比，DoGNAVY-Exploit 取得了报告结果中第二高的 Pass@1（97.5%），仅低于 Claude Mythos Preview 在更小的 35 任务子集上的 100.0%，同时超越了 GPT-5.5、Muse Spark 1.1 和 Claude-Opus-4.7。

| 文献 | 标注 | 支撑的具体观点 |
|---|---|---|
| #26 Menghini et al. 2026 | (Menghini et al., 2026) | Muse Spark 1.1 是公开前沿结果对比对象之一；开源框架达到次高 Pass@1 |

---

## 完整逐条索引（39 条 → 引用位置映射）

| # | 文献（第一作者/年份） | 引用位置 | 标注 | 所在引用组 |
|---|---|---|---|---|
| 1 | Andreucci & Castiglione 2026 | §2 | (Andreucci & Castiglione, 2026) | C12 |
| 2 | Anomalyco 2025 (OpenCode) | §4.3 | (Anomalyco, 2025) | C14 |
| 3 | Anthropic 2026 | §1 | (Anthropic, 2026) | C4 |
| 4 | Bai et al. 2023 | §1 | (Bai et al., 2023) | C7 |
| 5 | Baratloo et al. 2000 | §2 | (Baratloo et al., 2000) | C9 |
| 6 | Cowan et al. 1998 | §2 | (Cowan et al., 1998) | C9 |
| 7 | Fu et al. 2026 | §1; §2 | (Fu et al., 2026)×2 | C1; C11 |
| 8 | He W. et al. 2026a | §1 | (He et al., 2026a) | C6 |
| 9 | He P. et al. 2026b (Co-RedTeam) | §2 | (He et al., 2026b) | C12 |
| 10 | Hsieh et al. 2024 (RULER) | §1 | (Hsieh et al., 2024) | C7 |
| 11 | Huang et al. 2023 (UDA-DP) | §1 | (Huang et al., 2023) | C1 |
| 12 | Jimenez et al. 2023 (SWE-bench) | §1 | (Jimenez et al., 2023) | C2 |
| 13 | Kazemnejad et al. 2023 | §1 | (Kazemnejad et al., 2023) | C8 |
| 14 | Kiriansky et al. 2002 | §2 | (Kiriansky et al., 2002) | C9 |
| 15 | Kwa et al. 2025 (METR) | §1 | (Kwa et al., 2025) | C3 |
| 16 | Laban et al. 2025 | §1 | (Laban et al., 2025) | C6 |
| 17 | Lee, Shim & Lee 2021 | §1 | (Lee et al., 2021) | C1 |
| 18 | Lee & Brumley 2026 (ExploitBench) | §1; §2 | (Lee & Brumley, 2026)×2 | C3; C10 |
| 19 | Li H. et al. 2025a (GSPR) | §1 | (Li et al., 2025a) | C5 |
| 20 | Li X. et al. 2025b (VulSolver) | §1; §2 | (Li et al., 2025b)×2 | C1; C11 |
| 21 | Liu B. et al. 2026a | §2 | (Liu et al., 2026a) | C11 |
| 22 | Liu D. et al. 2026b (AgentDog) | §1 | (Liu et al., 2026b) | C5 |
| 23 | Liu J. et al. 2026c (PlanBench-XL) | §1 | (Liu et al., 2026c) | C3 |
| 24 | Liu N. et al. 2023 (Lost in the Middle) | §1 | (Liu et al., 2023) | C7 |
| 25 | Lu et al. 2026 | §1 | (Lu et al., 2026) | C7 |
| 26 | Menghini et al. 2026 (Muse Spark) | §4.4 | (Menghini et al., 2026) | C16 |
| 27 | Merrill et al. 2026 (Terminal-Bench) | §1 | (Merrill et al., 2026) | C2 |
| 28 | Nong et al. 2024 | §1 | (Nong et al., 2024) | C1 |
| 29 | OpenAI 2026 | §1 | (OpenAI, 2026) | C4 |
| 30 | Phan et al. 2026 (PoC-Adapt) | §2 | (Phan et al., 2026) | C11 |
| 31 | Wang Z. et al. 2026 (ExploitGym) | §1×3; §2; §4.2 | (Wang et al., 2026)×5 | C3; C4; C10; C13 |
| 32 | Yao et al. 2022 (ReAct) | §4.4 | (Yao et al., 2022) | C15 |
| 33 | Z.AI 2026a (GLM-5.2) | §4.3 | (Z.AI, 2026a) | C14 |
| 34 | Z.AI 2026b (GLM-5.3) | §4.3 | (Z.AI, 2026b) | C14 |
| 35 | Zhang A. et al. 2024 (Cybench) | §1; §2; §4.2 | (Zhang et al., 2024)×3 | C3; C10; C13 |
| 36 | Zhang Q. et al. 2026 (SGAgent) | §2 | (Zhang et al., 2026) | C11 |
| 37 | Zhao et al. 2026 | §1 | (Zhao et al., 2026) | C8 |
| 38 | Zheng et al. 2026 | §2 | (Zheng et al., 2026) | C11 |
| 39 | Zhu et al. 2025 (CVE-Bench) | §1; §2; §4.2 | (Zhu et al., 2025)×3 | C3; C10; C13 |

**注意同名消歧**：Liu et al. 2026a/b/c、Li et al. 2025a/b、He et al. 2026a/b 是六篇不同文献；Lee et al. 2021（模糊测试）与 Lee & Brumley 2026（ExploitBench）、Zhang A. 2024（Cybench）与 Zhang Q. 2026（SGAgent）也需按年份与合著形式区分。

---

## 论证结构总结

全部 30 处引用构成清晰的论证链：

```
背景铺垫        C1-C2（静态分析 → 交互任务；智能体基础能力成熟）
问题域定义      C3（长程能力 → 漏洞利用任务）
动机（为何开源）C4 成本 + C5 护栏受限
动机（为何要新框架）C6 局部停滞 + C7 上下文退化 + C8 知识利用鸿沟
                  → 分别支撑：并行探索 / 共享记忆 / 阶段感知知识披露 三大设计
相关工作划界    C9 术语锚定 + C10 基线谱系 + C11 复现修复线 + C12 攻击线最近邻
实验支撑        C13 基准选择 + C14 模型/框架 + C15-C16 基线与前沿对比
```

未被引用但存在的差异：39 条文献全部在正文中至少被引用一次，无"挂名引用"；ExploitBench (#18) 和 Terminal-Bench (#27) 只出现在动机/背景处，不参与实验对比。
