# Martin Fowler - Harness Engineering

> 核心论文:AHE 自演化 Harness 的学术基础

## 核心思想

**Harness Engineering** = 通过**前馈 + 反馈**双重控制,强制 LLM 执行关键 Skill,让中档模型对齐顶级模型表现。

## 关键概念

### 1. 前馈控制(Feedforward)
- 在动作执行**之前**给 LLM 提示
- 引导 LLM 走正确的路径
- 形式:system prompt、上下文引导、强制模板

### 2. 反馈控制(Feedback)
- 在动作执行**之后**给 LLM 反馈
- 让 LLM 从错误中学习
- 形式:质量门、错误注入、失败模式记录

### 3. 双控制(Combined)
单一控制不够,必须前馈 + 反馈同时使用:
- 前馈解决"知道该做什么"
- 反馈解决"做错了能纠正"
- 60/40 黄金比例(feedforward:feedback)

## 与传统 Prompt 调优的区别

| 维度 | Prompt 调优 | Harness Engineering |
|------|------------|---------------------|
| 目标 | 改善单次输出 | 持续保证输出质量 |
| 调整方式 | 手动改 prompt | 强制执行规则 |
| 失败响应 | 下次再失败 | 立即反馈 + 修正 |
| 跨模型 | 一套 prompt | 按模型差异化规则 |

## AHE 如何扩展 Harness Engineering

AHE = Harness Engineering + **自适应演化**:
- 规则自动升级(被忽视 N 次)
- 规则自动降级(误报 N 次)
- 模型配置自动更新(新模型发布)

## 参考链接

- Martin Fowler 原文:https://martinfowler.com/articles/harness-engineering.html
- AHE 实现:见本仓库

## AHE 引用方式

在你的论文/产品中引用:

```bibtex
@misc{ni2026ahe,
  author = {Ni, Weize},
  title = {Adaptive Harness Evolution: Self-Evolving Quality Enforcement for LLM Applications},
  year = {2026},
  publisher = {GitHub},
  howpublished = {\url{https://github.com/niweize01-max/adaptive-harness-evolution}}
}
```
