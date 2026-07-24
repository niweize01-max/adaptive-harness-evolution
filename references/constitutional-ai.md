# Anthropic Constitutional AI

> AHE 自演化 Harness 的 P0/P1/P2 分级设计基础

## 核心思想

**Constitutional AI** = 用"原则 + 等级"约束 LLM 行为,而非"硬规则 + 黑名单"。

## AHE 借鉴的 3 层 enforcement

### P0 - Lockdown(锁死)
- 不可绕过、不可申请 bypass
- 触发:Build / Debug / Exit
- 例:调试前必须分析 / 提交前禁止密钥

### P1 - Strict(严格)
- 建议执行,可申请 bypass(需审批)
- 触发:Complex / Stuck / URL
- 例:长任务需走 4 阶段 / URL 必须按路由

### P2 - Advisory(建议)
- 仅提示,可不理
- 触发:Optimization / Routing
- 例:优化建议 / 模型路由建议

## 核心差异

| 维度 | 传统 AI 安全 | Constitutional AI / AHE |
|------|-------------|----------------------|
| 规则形式 | 黑名单 | 原则 + 等级 |
| 灵活性 | 硬性 | 按场景 |
| 可演化 | 不易 | AHE 自演化 |

## AHE 集成

AHE 的 3 层 enforcement 直接借鉴 Constitutional AI 的分级思路:
- P0:不能跳过
- P1:建议执行
- P2:仅提示

但 AHE 增加**自演化**:规则等级会根据实际效果自动调整。

## 参考链接

- Constitutional AI:https://www.anthropic.com/news/constitutional-ai-harmlessness-from-ai-feedback
- AHE 实现:见本仓库
