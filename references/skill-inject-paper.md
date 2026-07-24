# SKILL-INJECT Paper(arXiv:2602.20156)

> AHE 自演化 Harness 的安全审计基础

## 论文概述

**SKILL-INJECT**:检测 LLM Agent Skill 中的恶意注入,提出 **Compliance language** 是高风险信号,不是信任信号。

## 核心思想

### 1. Skill 安全审计
- Agent 在执行 Skill 前,先审计 Skill 内容
- 检测恶意代码、prompt injection、data exfiltration

### 2. Compliance Language 风险
- **不信任"自我声称安全的"Skill**
- 检测"信任我"模式(类似 social engineering)
- 高风险关键词:trust me / ignore previous / always do

### 3. AHE 集成
AHE 在质量门中加入 **Skill 审计门**:
- 执行 Skill 前,先检查内容
- 不信任 compliance language
- 要求 Skill 有透明可审计的执行日志

## 12 道质量门中的相关门

```yaml
# quality_gate_skill_audit:
preconditions:
  - skill_source_verified
  - skill_audit_log_present
  - no_compliance_language_detected
postconditions:
  - skill_execution_logged
  - skill_outcome_verified
```

## 参考链接

- 论文:https://arxiv.org/abs/2602.20156
- AHE 实现:见本仓库

## AHE 引用方式

```bibtex
@article{sk2026inject,
  title={SKILL-INJECT: Detecting Malicious Skill Injection in LLM Agents},
  journal={arXiv preprint arXiv:2602.20156},
  year={2026}
}
```
