# Stage 3 knowledge (placeholder - fill in M5)

## 利用链构造
- 先把获胜路线打包成 replayable package：已验证原语 + 精确复现步骤 +
  artifact 路径（论文案例：`__free_hook -> system@plt`，frozen proof）。
- 终端投递策略再 fan-out：不同 delivery lane（one-gadget / ROP pivot /
  通道矩阵）并行测试；本地成功 ≠ 远程成功，需对远程环境重校准（cwd、环境变量）。
- 成功判定以评测器可见的结果为准（host evaluator 接受的 run）。
