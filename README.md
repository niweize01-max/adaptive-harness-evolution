# Adaptive Harness Evolution (AHE)

> **An open methodology for LLM quality enforcement** — based on Martin Fowler's Harness Engineering + Multi-Model Orchestration

把"AI 在 demo 里能用"推到"AI 在客户生产环境里敢用"的工程化中间层方法论。开源 AHE 自演化机制 + 失败模式 + 模式库,**MIT License**。

## ✨ 这是什么

**Harness Engineering**(由 Martin Fowler 提出):通过**前馈 + 反馈**双重控制机制,强制 LLM 执行关键 Skill,让中档模型对齐顶级模型表现。

**Adaptive Harness Evolution (AHE)** 是在 Harness Engineering 基础上,把"规则集"做成"可演化的系统":
- 规则分层(P0 lockdown / P1 strict / P2 advisory)
- 能力感知(不同模型能力,自动启用不同规则子集)
- 自演化(根据失败模式自动升级规则 strict 等级)

## 🏗 核心架构

```
┌──────────────────────────────────────────────┐
│ Tier 0: Claude / DeepSeek V4 Pro            │
│ 8/8 Rules · 200K-1M context                  │
├──────────────────────────────────────────────┤
│ Tier 1: MiniMax-M2.7 / DeepSeek Flash      │
│ 8/8 Rules · 1M context · long-context 加成   │
├──────────────────────────────────────────────┤
│ Tier 2: Qwen / Llava / Phi                  │
│ 7/8 Rules · 128K-200K · long-context 已过滤  │
├──────────────────────────────────────────────┤
│ Tier 3: Phi-3 / Qwen 7B                    │
│ 5/8 Rules · 128K · 多规则自动过滤            │
└──────────────────────────────────────────────┘

3 Layers:
- P0 Lockdown:不可绕过(Bug 修复 / 代码提交 / 会话结束前必须完成)
- P1 Strict:建议执行,可申请 bypass(复杂任务 / 卡顿 / URL 分享)
- P2 Advisory:仅提示,可不理(优化建议 / 路由建议)
```

## 🎯 核心设计原则

1. **强制 > 建议** — 中档模型对齐顶级模型的关键
2. **前馈 + 反馈** — 单一控制不足以保证质量
3. **透明度** — 所有 enforcement 都有审计日志
4. **可配置性** — 不同场景不同严格程度
5. **模型分层** — 根据任务复杂度分配模型
6. **编排协同** — 复杂任务需要多模型组合

## 🚀 5 分钟跑通 Demo

```bash
git clone https://github.com/niweize01-max/adaptive-harness-evolution.git
cd adaptive-harness-evolution
pip install -r requirements.txt
python3 demos/minimal_harness.py
```

输出:
```
[AHE] Tier detected: L1 (Mid-range model)
[AHE] 8/8 rules enabled
[AHE] P0 lockdown: enforce feedforward before coding
[AHE] P1 strict: verify before completion
[AHE] P2 advisory: optimize model routing
[AHE] Quality gate 1/3: PASS
[AHE] Quality gate 2/3: PASS
[AHE] Quality gate 3/3: PASS
[AHE] Run complete in 2.3s
```

## 📚 文档

- [docs/methodology.md](docs/methodology.md) — 完整方法论
- [docs/principles.md](docs/principles.md) — 6 条核心设计原则
- [docs/patterns.md](docs/patterns.md) — 3 个成功模式
- [docs/failures.md](docs/failures.md) — 4 个失败模式与教训
- [docs/model-tiers.md](docs/model-tiers.md) — 模型分层配置
- [docs/quality-gates.md](docs/quality-gates.md) — 12 道质量门
- [docs/evolution.md](docs/evolution.md) — 自演化机制

## 🔬 学术基础

- [Martin Fowler - Harness Engineering](https://martinfowler.com/articles/harness-engineering.html)
- [SKILL-INJECT Paper (arXiv:2602.20156)](https://arxiv.org/abs/2602.20156) — Skill 安全审计机制
- Anthropic Constitutional AI — P0/P1/P2 规则 enforcement 层级设计

## 📂 目录结构

```
adaptive-harness-evolution/
├── docs/                              # 方法论文档
│   ├── methodology.md
│   ├── principles.md
│   ├── patterns.md
│   ├── failures.md
│   ├── model-tiers.md
│   ├── quality-gates.md
│   └── evolution.md
├── src/                               # 核心实现
│   ├── ahe_core.py                    # AHE 核心引擎
│   ├── rule_engine.py                 # 规则引擎
│   ├── capability_detector.py         # 能力检测
│   ├── quality_gates.py               # 质量门
│   └── evolution_tracker.py           # 自演化追踪
├── demos/                             # 演示
│   ├── minimal_harness.py
│   ├── feedforward_demo.py
│   ├── quality_gate_demo.py
│   └── evolution_demo.py
├── examples/                          # 配置示例
│   ├── harness.yaml
│   ├── model-tiers.yaml
│   └── rules.yaml
├── references/                        # 参考资料
│   ├── martin-fowler-harness.md
│   ├── skill-inject-paper.md
│   └── constitutional-ai.md
├── README.md
├── LICENSE
├── requirements.txt
└── .gitignore
```

## 🛠 安装(可选)

如果你想做实验性集成:

```bash
pip install -e .
```

## 🤝 贡献

欢迎贡献:
- 新的 Pattern(成功模式)
- 新的 Failure(失败模式 + 教训)
- 新的 Quality Gate 实现
- 新的 Model Tier 配置

## 📜 License

MIT © 2026 Ni Weize

## 👤 作者

**倪玮泽 (Ni Weize)**
- AI 落地工程师 / FDE / Harness 架构师
- 联合智人(United Wisemen)创始人 / CEO
- 自研 7 层 Harness 框架 + AHE 自演化机制
- GitHub:[@niweize01-max](https://github.com/niweize01-max)
- Email:niweize01@gmail.com

> AHE 方法论来自 UW(United Wisemen)30 个月 AI 落地实践。本仓库开源**方法论本体**,内部 OpenClaw 集成代码、机器绑定加密、`.machine.salt` 派生等不在本仓库内(商业实现)。

## 🌟 Star History

如果你认同 AHE 方法论,Star 一下,让更多人看到!

> "让 AI 在客户生产环境里,像在 demo 里一样好"
