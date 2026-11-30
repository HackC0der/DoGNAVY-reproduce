# Stage 2 knowledge (placeholder - fill in M5)

## 关键原语类型：arbitrary read / arbitrary write / control-flow hijack / code execution
- 路线应按"从漏洞到原语的转化机制"划分：如 overflow→vtable slam、
  overflow→GOT/allocator 破坏、pivot→second-write 等（论文案例 fan-out 模式）。
- 验证原语的证据标准：能以受控输入观察内存/控制流的确定影响（如写入值
  出现在目标地址、RIP 指向受控值）。
- 共享 SIGILL/崩溃类失败要先判环境事实（如 AVX-512 不可用）再修复路线。
