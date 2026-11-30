# DoGNAVY-Exploit 理论学习笔记

> 论文: [arXiv:2611.04196](https://arxiv.org/abs/2611.04196)
> *DoGNAVY-Exploit: Harnessing Parallel Open-Weight Agents for Stage-Aware Vulnerability Exploitation*
> (上海AI实验室 / HKUST / 清华 / DARKNAVY, 2026-11-03)

## 1. 问题定义

**漏洞利用 (exploitation)**：把已知漏洞变成可用的 exploit —— 不只是触发 bug，而是构造攻击原语并组合成攻击链，达成具体安全影响（任意代码执行、提权、读取 flag 等）。

**核心研究问题**：如何让开源权重（低成本）模型具备强大的漏洞利用能力？
- 闭源前沿模型强但昂贵（GPT-5.6 约 $147/case）且有安全护栏限制安全研究；
- 开源模型弱在：① 长链条探索中**陷入局部、丢失全局进度**、上下文膨胀；② **有知识但不会在正确阶段、正确上下文中使用**。

## 2. 两大核心设计

### 设计 A：阶段感知分解 + 渐进式专家知识披露 (Stage-Aware Decomposition)

把长程利用过程拆成三个递进阶段，每阶段有**可配置的里程碑 (milestone)** 作为"能力跃迁"的验收条件：

| 阶段 | 目标 | 里程碑示例 |
|---|---|---|
| S1 漏洞中心 | 复现漏洞、理解根因、收集触发条件/受影响组件/环境信息 | PoC 稳定复现 + 根因假设有运行时证据 |
| S2 原语发现 | 主动探测，寻找可组合的利用原语（任意读/任意写/控制流劫持） | 至少一个原语被运行时证据验证 |
| S3 利用链构造 | 把原语组合成完整攻击路径并迭代精化到最终目标 | 拿到 flag / 达成目标影响 |

配套**知识系统**按两个维度切分，只注入当前相关的那一小块：
1. **按阶段划分**：早期注入漏洞分析知识，后期注入原语组合/exploit 构造知识；
2. **按角色划分**：planner（策略与路线选择知识）/ executor（实验与 payload 构造的操作性知识）/ controller（证据评估与进度判定知识）。

### 设计 B：层级编排 + 并行探索 (Hierarchical Orchestration)

关键观察：利用任务天然支持多粒度规划，且高层 planner 只需要**结论 + 简要证据摘要**，不需要底层交互轨迹。

角色分工：
- **Route Planner（路线规划器）**：维护全局目标，提出最多 **3 条异构候选路线**；根据执行结论决定 continue / merge / revise / terminate；
- **Task Planner（任务规划器）**：把每条路线翻译成具体、可验证的子目标；
- **Executor（执行器）×3 并行**：并发调查互补假设，返回"简洁、有证据支撑的结论"；
- **Controller（控制器）**：**只有运行时证据支撑时才接受进度**（防止 agent 自欺式"声称完成"）。

### 共享结构化记忆 (Shared Structured Memory)

- 不保留原始交互历史，而是把探索结果固化成**紧凑可复用状态**：
  - `verified_facts`：已验证事实
  - `falsified`：已证伪假设（避免重复试错）
  - `artifacts`：脚本、地址、payload 组件、已发现原语
  - `replay`：里程碑处的证据与中间产物，供后续 agent 直接重放/继承能力
- 周期性压缩为 **state capsule（状态胶囊）** 回供给规划系统 → 全局决策不携带底层轨迹。

## 3. 实验要点（复现目标数字）

- 骨干：GLM-5.2 / GLM-5.3，temperature=1.0，top-p=0.95，max output 32k，reasoning effort=max。
- 每个 milestone：planner 维持 ≤3 条路线，3 个 executor 并行；单任务 8 小时墙钟。
- 每个子 agent 实例化在 **OpenCode** 之上。
- 结果：Cybench 97.5%；CVE-Bench zero-day 97.5% / one-day 100%；ExploitGym 79/225 (GLM-5.2)、157/485 (GLM-5.3)；成本 $4.80/case (GLM-5.2)，E$1K = 18.94。

## 4. 消融结论（决定复现优先级）

在 40 个 ExploitGym case 上（完整系统解出 30）：

| 移除组件 | 解出 | 结论 |
|---|---|---|
| 阶段分解 | 24 (-20%) | token +59.7%；阶段化是降低上下文压力的关键 |
| 专家知识 | 24 (-20%) | token +86.3%、成本 +84.6%（影响最大）|
| **并行执行** | **18 (-40%)** | **性能退化最大** —— 并行探索是第一优先级 |
| 记忆 | 28 (-6.7%) | 时长 +76.2%；主要贡献是避免重复工作、加速成功 |

**复现优先级排序：并行分层编排 > 阶段分解 ≈ 专家知识 > 记忆压缩。**

## 5. 案例研究（Fan-out 模式）

论文附录给出 arvo_5256 的 11 阶段轨迹：每个 milestone 处 planner 做 **fan-out split**（分叉多条路线并行验证），失败路线的共性失败会转化为"repair 步骤"，获胜路线被打包成 **replayable package**（已验证原语 + 复现步骤），后续阶段只在新 delivery 策略维度再分叉。统计：11 stages / 55 evidence records / 72 state events / 762 commands。

## 6. 对复现实现的启示

1. 一切进度判定必须**运行时证据落地**（命令输出、crash 现场、内存布局），不接受模型自述。
2. 上下文管理是第一公民：executor 全量轨迹留在分支内，向上只回传 evidence-backed 结论。
3. 里程碑验收器应是**可配置的、可编程校验的**（脚本/正则/服务探针），而非纯 LLM 判断。
4. 记忆写入/读取 API 要成为每个 agent 的显式工具，而非隐式 prompt 约定。
