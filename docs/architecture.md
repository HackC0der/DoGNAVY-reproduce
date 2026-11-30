# 复现架构规划（基于 OpenCode 二次开发）

## 总体结构

论文中每个子 agent 都是一个 OpenCode 实例。本项目的做法：**Python 编排层（harness）负责阶段/路线/记忆/知识调度，每个子 agent 通过 OpenCode 的非交互模式（`opencode run`）或其 server API 执行**；LLM provider 可配置（默认 GLM，可切换任何 OpenAI 兼容端点）。

```
                         ┌────────────────────────────┐
                         │   Orchestrator (Python)    │
                         │  阶段状态机 + 里程碑验收    │
                         └──────┬─────────────────────┘
              ┌─────────────────┼──────────────────┐
              ▼                 ▼                  ▼
      ┌────────────┐    ┌────────────┐    ┌──────────────┐
      │RoutePlanner│    │ Controller │    │ SharedMemory │
      │ (≤3 routes)│    │ 证据验收    │    │ facts/arti.. │
      └─────┬──────┘    └────────────┘    └──────▲───────┘
            │ fan-out x3                          │ read/write
      ┌─────┴──────────────────────────────────────┘
      │  TaskPlanner → Executor (OpenCode instance, 并行)
      ▼
   target environment (docker / 本地进程)
```

## 模块划分

| 模块 | 职责 | 对应论文章节 |
|---|---|---|
| `dognavy/config.py` | provider、里程碑、并行度、预算等配置 | §4.3 |
| `dognavy/llm.py` | OpenAI 兼容客户端（GLM / DeepSeek / 本地） | §4.3 |
| `dognavy/opencode_agent.py` | OpenCode 子 agent 适配器（run/server 双模式） | §4.3 |
| `dognavy/memory.py` | 结构化共享记忆 + 状态胶囊压缩 | §3.3 |
| `dognavy/knowledge.py` | 阶段×角色 知识注册表与渐进披露 | §3.3 |
| `dognavy/stages.py` | 三阶段定义、里程碑验收器（可编程 + LLM 辅助） | §3.1 |
| `dognavy/agents.py` | RoutePlanner / TaskPlanner / Executor / Controller 角色；executor 输出标记（VERIFIED/FALSIFIED/ARTIFACT）→ 共享记忆 harvest，ARTIFACT 路径需真实存在；每条路线独立沙箱目录 `routes/<id>`；墙钟 deadline 传导到每次 agent 调用 | §3.2 |
| `dognavy/orchestrator.py` | 主循环：stage → routes → 并行执行 → 验收 → 下一阶段 | §3 |
| `dognavy/evidence.py` | 运行时证据记录（命令、输出、产物指纹） | §3.2 |

## 构建路线图（逐步复现）

- [x] **M0 理论消化**：`docs/theory.md`
- [ ] **M1 骨架**：配置、LLM 客户端、记忆、知识注册表、阶段定义（本项目当前状态）
- [ ] **M2 单 agent 通路**：OpenCode 适配器跑通单 executor，能对目标容器执行命令
- [ ] **M3 里程碑状态机**：三阶段推进 + 可编程验收器 + controller 证据判定
- [ ] **M4 并行探索**：route planner fan-out、asyncio 并行 executor、路线裁决
- [ ] **M5 知识库填充**：按阶段×角色编写专家知识 markdown（漏洞分析/原语/链构造）
- [ ] **M6 记忆压缩**：state capsule 生成与回供
- [ ] **M7 评测接入**：Cybench / CVE-Bench / ExploitGym 任一环境的 runner 与 Pass@1 统计
- [ ] **M8 消融开关**：`--no-parallel / --no-memory / --no-knowledge / --no-stages`

## OpenCode 集成方式

每个角色一个 OpenCode agent 定义（`opencode/` 目录）：不同 system prompt + 允许的工具集 + 注入当前阶段知识。编排层以子进程方式调用：

```bash
opencode run --agent dognavy-executor "..."   # 非交互单轮
```

并支持 `opencode serve` 的 HTTP API 模式（低开销、支持 session 续接）。

## 安全边界

复现仅用于受控基准环境（本地/沙箱容器）。`safety`：默认拒绝指向非任务目标的主机/网络操作，executor prompt 强制约束在 target 容器内。
