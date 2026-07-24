# 模型分层配置(Tier-based Configuration)

> 不同能力的模型,启用不同规则子集

## Tier 0:顶级模型(8/8 规则全启用)

**适用模型**:Claude Opus / Sonnet、DeepSeek V4 Pro、GPT-4o

```yaml
tier_0:
  models:
    - "claude-opus-4"
    - "claude-sonnet-4"
    - "deepseek-v4-pro"
    - "gpt-4o"
  
  capabilities:
    context: "200K-1M"
    reasoning: "SOTA"
    tool_use: "advanced"
    self_correction: "high"
  
  rules:
    enabled: 8  # 全启用
    enforcement:
      P0: lockdown
      P1: strict
      P2: strict  # 顶级模型能 handle
  
  control_ratio:
    feedforward: 60
    feedback: 40
  
  quality_gates:
    timeout: 30s
    on_timeout: warn
    retry_on_fail: 2
```

## Tier 1:中档模型(8/8 规则全启用,long-context 加成)

**适用模型**:MiniMax-M2.7、DeepSeek Flash、Mistral Large

```yaml
tier_1:
  models:
    - "minimax-m2.7"
    - "deepseek-v4-flash"
    - "mistral-large"
  
  capabilities:
    context: "1M"
    reasoning: "good"
    tool_use: "good"
    self_correction: "medium"
  
  rules:
    enabled: 8
    enforcement:
      P0: lockdown
      P1: strict
      P2: advisory  # 中档模型不一定能 follow advisory
  
  control_ratio:
    feedforward: 60
    feedback: 40
  
  quality_gates:
    timeout: 30s
    on_timeout: warn
    retry_on_fail: 3
```

## Tier 2:小模型(7/8 规则,long-context 已过滤)

**适用模型**:Qwen 32B、Llava、Phi-4

```yaml
tier_2:
  models:
    - "qwen-32b"
    - "llava-1.6"
    - "phi-4"
  
  capabilities:
    context: "128K-200K"
    reasoning: "medium"
    tool_use: "medium"
    self_correction: "low"
  
  rules:
    enabled: 7
    disabled: [long-context-optimize]  # 不适用
    enforcement:
      P0: lockdown
      P1: strict
      P2: disabled  # 不启用 advisory
  
  control_ratio:
    feedforward: 50
    feedback: 50
```

## Tier 3:小模型(5/8 规则,仅核心)

**适用模型**:Phi-3 mini、Qwen 7B

```yaml
tier_3:
  models:
    - "phi-3-mini"
    - "qwen-7b"
  
  capabilities:
    context: "128K"
    reasoning: "basic"
    tool_use: "basic"
    self_correction: "low"
  
  rules:
    enabled: 5
    enabled_rules:
      - feedforward-debugging
      - verification-before-completion
      - secrets-scan
      - test-coverage
      - format-consistency
    enforcement:
      P0: lockdown
      P1: strict
      P2: disabled
  
  control_ratio:
    feedforward: 40
    feedback: 60  # 小模型需要更多反馈
```

## 实测效果(来自 UW 落地)

| Tier | 顶级模型能力 | 成本 | 适用场景 |
|------|------------|------|----------|
| L0 | 100% | $$$ | 关键决策、复杂推理 |
| L1 + AHE | 85% | $$ | **大多数生产场景(推荐)** |
| L2 + AHE | 65% | $ | 简单生成、批处理 |
| L3 + AHE | 45% | ¢ | PoC、内部实验 |

**核心洞察**:**L1 中档模型 + AHE 自演化 Harness ≈ L0 顶级模型 85% 能力,但成本节省 60%**。
