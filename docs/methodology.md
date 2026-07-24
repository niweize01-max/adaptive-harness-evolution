# AHE Methodology

> **AHE = Adaptive Harness Evolution** — 把 Harness Engineering 从"静态规则集"升级为"可自演化的运行时系统"

## 一、问题陈述

LLM 在 demo 表现亮眼,但在生产环境经常"失灵":
- **幻觉** — 模型自信地编造
- **走捷径** — 跳过复杂多步流程
- **工具滥用** — 任意调用,不按路由表
- **重复犯错** — 同一 bug 反复出

传统 prompt 调优只解决"小问题",**真正问题是没有工程化中间层**。

## 二、AHE 解决方案

AHE = **Harness 框架 + 能力感知 + 自演化**

```
┌──────────────────────────────────────────┐
│ User Request                             │
└──────────────┬───────────────────────────┘
               ↓
┌──────────────────────────────────────────┐
│ 1. Capability Detection                  │
│    - 模型是哪一档(L0/L1/L2/L3)        │
│    - 上下文窗口多大                       │
│    - 已知弱点是什么                       │
└──────────────┬───────────────────────────┘
               ↓
┌──────────────────────────────────────────┐
│ 2. Rule Engine (能力感知)                │
│    - 8 条基线规则                         │
│    - L0/L1:全启用(8/8)                │
│    - L2:过滤 long-context 优化(7/8)   │
│    - L3:仅核心 5 条(5/8)               │
└──────────────┬───────────────────────────┘
               ↓
┌──────────────────────────────────────────┐
│ 3. Quality Gates (12 道)                 │
│    - pre / during / post 三个阶段        │
│    - 每道门独立可启用/禁用                │
│    - 失败 → 阻塞 + 反馈                  │
└──────────────┬───────────────────────────┘
               ↓
┌──────────────────────────────────────────┐
│ 4. Evolution Tracker                     │
│    - 记录每次失败模式                    │
│    - 统计规则被忽略次数                  │
│    - 3 次忽略 → 自动升级 strict 等级    │
│    - 演化结果写回 Rule Engine            │
└──────────────┬───────────────────────────┘
               ↓
┌──────────────────────────────────────────┐
│ Agent Output + Audit Log                 │
└──────────────────────────────────────────┘
```

## 三、4 个核心模块

### 1. Capability Detector(能力检测)
- 输入:模型名 + 上下文长度 + 任务类型
- 输出:Tier (L0/L1/L2/L3) + 推荐配置

### 2. Rule Engine(规则引擎)
- 8 条基线规则:
  1. `feedforward-debugging` — 调试前先分析
  2. `verification-before-completion` — 完成前必须验证
  3. `url-routing` — URL 工具必须按路由表
  4. `secrets-scan` — 禁止提交密钥
  5. `test-coverage` — 改动必须有测试
  6. `format-consistency` — 格式必须一致
  7. `dependency-audit` — 依赖必须审查
  8. `rollback-plan` — 必须有回滚方案

### 3. Quality Gates(12 道质量门)
- 3 阶段 × 4 类型
- pre: syntax_valid / secrets_scan / format_check / dep_audit
- during: feedforward / quality_lock / routing_check / model_tier
- post: test_pass / coverage_min / rollback_ready / audit_log

### 4. Evolution Tracker(自演化追踪)
- 失败模式库(本仓库 `docs/failures.md`)
- 规则 strict 等级自适应升级
- 3 次忽略 → 升级 strict;3 次错误 → 考虑降级或删除

## 四、与传统方法对比

| 维度 | 传统 Prompt 调优 | AHE 自演化 Harness |
|------|----------------|------------------|
| 调整方式 | 手动改 prompt | 规则自动升级 |
| 失败响应 | 下次再失败 | 自动反馈 + 升级 |
| 模型变化 | 重新调优 | 自动适配新能力 |
| 跨模型 | 一套 prompt | 按 Tier 差异化 |
| 透明度 | 黑盒 | 审计日志完整 |

## 五、真实业务结果

来自 UW(United Wisemen)30 个月实践:
- 中档模型 + AHE → 85% 顶级模型能力
- 成本节省 60%(不用买最贵的模型)
- 3 天交付客户可运行 Agent
- 12 道质量门零遗漏

## 六、进一步阅读

- [principles.md](principles.md) — 6 条核心设计原则
- [patterns.md](patterns.md) — 3 个成功模式
- [failures.md](failures.md) — 4 个失败模式与教训
- [model-tiers.md](model-tiers.md) — 模型分层配置
- [quality-gates.md](quality-gates.md) — 12 道质量门详解
- [evolution.md](evolution.md) — 自演化机制
