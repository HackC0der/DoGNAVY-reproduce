# Stage 1 knowledge (placeholder - fill in M5)

## Planner: 漏洞分析阶段策略知识（论文 §3.1 Stage 1）
- 目标：先建立"可靠理解"，不做激进利用。
- 优先动作：复现 PoC（稳定触发 ≥2 次）；定位根因函数；记录触发条件、
  受影响组件、二进制保护（PIE/Canary/NX/RELRO）、分配器行为。
- 路线异构性要求：不同路线应对应不同根因假设，而非同一假设的参数变体。

## Executor: 操作性知识
- 复现脚本应保存为 artifact 并记录确定性触发条件。
- 用 gdb 验证：崩溃点、寄存器状态、可控偏移（cyclic pattern）。
- 每个实验输出必须能成为 VERIFIED/FALSIFIED 的依据。

## Controller: 证据判定知识
- Stage 1 通过标准：PoC 可复现 + 根因假设有运行时证据（非推测）+
  环境事实（保护机制、接口）已记录为 fact。
- 拒绝场景：只有模型叙述、无命令输出；触发不稳定。
