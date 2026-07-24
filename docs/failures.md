# 4 个失败模式与教训

> AHE 自演化 Harness 在 UW 落地中**实际踩过**的 4 个坑 + 修复方案

## Failure 1: Over-Engineering Gates(过度设计质量门)

### 日期
2026-05-12

### 问题
**质量门设置过多,执行时间过长**——原本想"全方位拦截",结果:
- 单次任务从 5 分钟 → 30 分钟
- 模型放弃等待,跳过质量门
- 反而降低了实际质量

### 教训
**聚焦核心门,渐进增加**

### 修复方案
```yaml
# 初始只启用 3 个核心门
initial_gates:
  - syntax_valid
  - test_pass
  - secrets_scan

# 其他门按需启用
optional_gates:
  - format_check
  - coverage_min
  - rollback_ready

# 统一超时配置
gate_timeout: 30s
on_timeout: warn  # 不阻塞,只警告
```

### 演化结果
- 执行时间回到 5 分钟
- 核心 3 门通过率 100%
- 模型不再"放弃"

---

## Failure 2: Lockdown Without Feedback(锁定缺反馈)

### 日期
2026-05-12

### 问题
P0 lockdown 规则**没有反馈收集**,导致:
- 模型重复犯同样错误
- 规则与模型能力不匹配
- 演化系统无数据可用

### 教训
**lockdown 必须配套 feedback 机制**

### 修复方案
```yaml
# 所有 lockdown 规则必须记录 feedback
lockdown_rules:
  - rule: feedforward-debugging
    on_violation:
      - log_to: "patterns.md"
      - record:
          timestamp: now
          model_tier: detected
          violation_type: "skipped_analysis"
          task_context: task.id
      - consider:
          "上次你忽略了 X,这次请注意"

# 如果模型重复违反某规则 3 次
# 自动升级到更严格或加入 model_blacklist
```

### 演化结果
- 重复违规率下降 70%
- 规则-模型匹配度提升
- 演化系统有数据可用

---

## Failure 3: Ignored Advisory Rules(advisory 规则被忽视)

### 日期
2026-05-13

### 问题
P2 advisory 规则被模型**完全忽视**:
- 重要提示被忽略
- advisory 失去意义
- 团队怀疑 advisory 价值

### 教训
**advisory 对某些模型确实无效**

### 修复方案
```yaml
# 重要规则从 advisory 升级到 strict
rule_lifecycle:
  - stage: advisory    # 初始
    duration: 1_week
  - stage: strict      # 如果忽视率 > 30%
    condition: ignored_count > 5
  - stage: lockdown    # 如果仍被忽视
    condition: ignored_count > 10
  - stage: removed     # 如果持续无效
    condition: false_positive_count > 5

# 定期审查哪些 advisory 实际被忽视
review_cycle: 1_week
```

### 演化结果
- 规则 strict 等级自适应
- 没有"假规则"
- 团队对规则系统信任度提升

---

## Failure 4: Stale Model Information(模型信息陈旧)

### 日期
2026-05-13

### 问题
在文档中使用了**过时的 DeepSeek 模型信息**(V3/R1),但实际上 V4 Pro 已于 2026-04-24 发布——客户用了 V4,我们还在按 V3 配置,导致规则不匹配。

### 教训
**AI 模型信息更新频繁,必须定期验证,不能假设"最近的信息就是准确的"**

### 修复方案
```yaml
# 建立模型信息的来源标注机制
model_registry:
  deepseek-v4-pro:
    context: 1M
    capabilities: [reasoning, code, agent]
    source: "https://api-docs.deepseek.com/news/260424"
    last_verified: 2026-05-13
    verified_by: automated_check

# 定期(每月)检查模型是否有重大更新
update_check:
  interval: 30_days
  sources:
    - vendor_release_notes
    - arxiv_papers
    - leaderboards

# 验证失败需要告知用户
on_verification_fail:
  action: warn_user
  message: "Model info may be outdated. Last verified: {date}"
```

### 演化结果
- 客户模型配置准确率 100%
- 没有"过时规则"导致的问题
- 自动更新机制替代人工检查

---

## 经验总结

| 失败 | 核心教训 | 自演化修复 |
|------|----------|------------|
| 门太多 | 渐进增加 | 初始 3 门,按需启用 |
| 锁定无反馈 | 锁定配反馈 | 违反 3 次自动升级 |
| advisory 失效 | 严格度自适应 | ignored_count 触发升级 |
| 模型过时 | 定期验证 | 30 天自动检查 |

**AHE 自演化的核心价值:让 Harness 框架能"自我修复"——不靠人写规则升级脚本,而是靠数据驱动自动调整。**
