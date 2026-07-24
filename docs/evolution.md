# 自演化机制(Evolution)

> AHE 的"自演化"指什么 + 如何实现

## 一、什么是"自演化"

传统 Harness:规则一旦定下来,**人**手动改。

AHE 自演化:规则根据**数据**自动调整:
- 失败模式自动记录
- 规则 strict 等级自动升降
- 过期模型配置自动更新
- 新规则自动建议

## 二、自演化的 3 大触发条件

### 1. 规则被忽视(N 次)→ 升级 strict

```yaml
rule_evolution:
  - rule: P2-advisory-X
    ignored_count: 5
    ignored_in: 7_days
    action: upgrade_to_strict
    new_enforcement: P1
  
  - rule: P1-strict-Y
    ignored_count: 10
    ignored_in: 14_days
    action: upgrade_to_lockdown
    new_enforcement: P0
```

### 2. 规则误报(N 次)→ 降级或删除

```yaml
rule_evolution:
  - rule: P0-lockdown-Z
    false_positive_count: 3
    false_positive_in: 7_days
    action: downgrade_to_strict
    reason: "误报导致模型跳过门"
  
  - rule: P1-strict-W
    false_positive_count: 5
    false_positive_in: 14_days
    action: remove_rule
    reason: "持续误报,价值低于成本"
```

### 3. 模型版本变化 → 自动更新配置

```yaml
model_evolution:
  - old: "deepseek-v3"
    new: "deepseek-v4-pro"
    detected_via: "vendor_release_notes"
    detected_at: "2026-04-24"
    action: auto_update_registry
    new_capabilities:
      context: "1M"
      reasoning: "SOTA"
```

## 三、自演化的数据流

```
┌──────────────────┐
│ Agent Run        │
│                  │
│  - 触发规则 R    │
│  - 通过/失败/忽略 │
└────────┬─────────┘
         ↓
┌──────────────────┐
│ Audit Log        │
│                  │
│  - rule_id       │
│  - model_tier    │
│  - timestamp     │
│  - outcome       │
└────────┬─────────┘
         ↓
┌──────────────────┐
│ Evolution Tracker│
│                  │
│  - 统计 N 天内    │
│  - 规则被忽视次数 │
│  - 误报次数       │
│  - 模型能力变化   │
└────────┬─────────┘
         ↓
┌──────────────────┐
│ Rule Engine      │
│                  │
│  - 升级/降级/删除 │
│  - 写回新配置     │
└──────────────────┘
         ↓
(下次 Agent Run 用新配置)
```

## 四、自演化周期

| 周期 | 频率 | 检查内容 |
|------|------|----------|
| 实时 | 每次 run | 立即记录 outcome |
| 短周期 | 每天 | 失败模式统计 |
| 中周期 | 每周 | 规则升降决策 |
| 长周期 | 每月 | 模型配置更新 |

## 五、人在回路(Human-in-the-Loop)

**自演化不是全自动**——关键决策仍需人确认:

| 决策 | 自演化 | 人工确认 |
|------|---------|----------|
| P2 → P1 升级 | ✅ 自动 | ❌ |
| P1 → P0 升级 | ⚠️ 建议 | ✅ 确认 |
| 规则删除 | ❌ | ✅ 必须 |
| 新规则添加 | ❌ | ✅ 必须 |
| 模型配置更新 | ✅ 自动(基于 vendor) | ❌ |

## 六、自演化的限制

**AHE 自演化能解决**:
- 规则被忽视 → 自动升级
- 误报率高 → 自动降级
- 模型过时 → 自动更新

**AHE 自演化不能解决**:
- 规则本身设计错误 → 需要人重写
- 新业务场景无规则 → 需要人定义
- 战略层面决策 → 始终需要人

**自演化的价值:让 Harness 框架能"自己变好",但不能"自己变对"——对的部分由人来定。**
