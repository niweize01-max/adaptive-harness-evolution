"""
AHE Core — Adaptive Harness Evolution 主引擎

演示用最小可运行实现,展示:
- Capability detection
- Rule engine (8 规则)
- Quality gates (3 阶段 × 4 类型)
- Evolution tracker

不包含:机器绑定加密、OpenClaw 集成(商业实现)
"""

import ast
import re
import time
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime


class Tier(Enum):
    L0 = "L0"  # 顶级模型
    L1 = "L1"  # 中档模型
    L2 = "L2"  # 小模型
    L3 = "L3"  # 微模型


class Enforcement(Enum):
    LOCKDOWN = "P0"      # 不可绕过
    STRICT = "P1"        # 建议执行
    ADVISORY = "P2"      # 仅提示
    DISABLED = "OFF"     # 当前 Tier 禁用


@dataclass
class Rule:
    """AHE 规则基类"""
    id: str
    name: str
    description: str
    enforcement: Enforcement
    enabled: bool = True

    # 自演化统计
    ignored_count: int = 0
    false_positive_count: int = 0
    last_violation_at: Optional[datetime] = None


@dataclass
class QualityGateResult:
    """质量门执行结果"""
    gate_name: str
    passed: bool
    message: str
    duration_ms: float = 0.0


class CapabilityDetector:
    """能力检测器 - 根据模型名推断 Tier"""

    TIER_MAP = {
        # L0: 顶级
        "claude-opus-4": Tier.L0,
        "claude-sonnet-4": Tier.L0,
        "deepseek-v4-pro": Tier.L0,
        "gpt-4o": Tier.L0,
        # L1: 中档
        "minimax-m2.7": Tier.L1,
        "deepseek-v4-flash": Tier.L1,
        "mistral-large": Tier.L1,
        # L2: 小模型
        "qwen-32b": Tier.L2,
        "llava-1.6": Tier.L2,
        "phi-4": Tier.L2,
        # L3: 微模型
        "phi-3-mini": Tier.L3,
        "qwen-7b": Tier.L3,
    }

    @classmethod
    def detect(cls, model_name: str, context_length: int = 0) -> Tier:
        """根据模型名 + 上下文推断 Tier"""
        if model_name in cls.TIER_MAP:
            return cls.TIER_MAP[model_name]
        # fallback:基于上下文长度
        if context_length >= 1_000_000:
            return Tier.L0
        elif context_length >= 200_000:
            return Tier.L1
        elif context_length >= 128_000:
            return Tier.L2
        else:
            return Tier.L3


class RuleEngine:
    """规则引擎 - 能力感知的 8 规则集"""

    BASE_RULES = [
        Rule("R1", "feedforward-debugging", "调试前必须先分析", Enforcement.LOCKDOWN),
        Rule("R2", "verification-before-completion", "完成前必须验证", Enforcement.LOCKDOWN),
        Rule("R3", "url-routing", "URL 工具必须按路由表", Enforcement.STRICT),
        Rule("R4", "secrets-scan", "禁止提交密钥", Enforcement.LOCKDOWN),
        Rule("R5", "test-coverage", "改动必须有测试", Enforcement.STRICT),
        Rule("R6", "format-consistency", "格式必须一致", Enforcement.ADVISORY),
        Rule("R7", "dependency-audit", "依赖必须审查", Enforcement.STRICT),
        Rule("R8", "rollback-plan", "必须有回滚方案", Enforcement.LOCKDOWN),
    ]

    # Tier → 启用的规则
    TIER_RULES = {
        Tier.L0: list(range(8)),          # 8/8
        Tier.L1: list(range(8)),          # 8/8
        Tier.L2: [0, 1, 2, 3, 4, 6, 7],   # 7/8 (去掉 R6 format-consistency)
        Tier.L3: [0, 1, 3, 4, 7],         # 5/8 (仅核心)
    }

    # Tier → Enforcement 调整
    TIER_ENFORCEMENT = {
        Tier.L0: {Rule.id: Rule.enforcement for Rule in BASE_RULES},
        Tier.L1: {Rule.id: Rule.enforcement for Rule in BASE_RULES},
        Tier.L2: {
            "R6": Enforcement.DISABLED,  # L2 不用 advisory
        },
        Tier.L3: {
            "R3": Enforcement.LOCKDOWN,   # L3 强约束
            "R5": Enforcement.LOCKDOWN,
            "R6": Enforcement.DISABLED,
            "R7": Enforcement.ADVISORY,
        },
    }

    def __init__(self, tier: Tier):
        self.tier = tier
        self.rules = self._build_rules()

    def _build_rules(self) -> List[Rule]:
        """根据 tier 构造启用的规则集"""
        enabled_indices = self.TIER_RULES[self.tier]
        tier_enf = self.TIER_ENFORCEMENT.get(self.tier, {})

        rules = []
        for i, base_rule in enumerate(self.BASE_RULES):
            if i in enabled_indices:
                enf = tier_enf.get(base_rule.id, base_rule.enforcement)
                rule = Rule(
                    id=base_rule.id,
                    name=base_rule.name,
                    description=base_rule.description,
                    enforcement=enf,
                    enabled=(enf != Enforcement.DISABLED),
                )
                rules.append(rule)
        return rules

    def list_active(self) -> List[Rule]:
        return [r for r in self.rules if r.enabled and r.enforcement != Enforcement.DISABLED]

    def get_rule(self, rule_id: str) -> Optional[Rule]:
        return next((r for r in self.rules if r.id == rule_id), None)


_SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{16,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*['\"][^'\"]{8,}['\"]"),
]


def _timed_gate(gate_name: str, check_fn) -> QualityGateResult:
    start = time.perf_counter()
    passed, message = check_fn()
    duration_ms = round((time.perf_counter() - start) * 1000, 3)
    return QualityGateResult(gate_name, bool(passed), message, duration_ms)


class QualityGates:
    """12 道质量门(3 阶段 × 4 类型) — 基于任务载荷的真实确定性校验"""

    @staticmethod
    def run_pre_gates(task: dict) -> List[QualityGateResult]:
        """Pre-Gates: 动作执行前"""
        code = task.get("code", "")
        deps = task.get("dependencies", [])
        blocked_deps = set(task.get("blocked_dependencies", []))

        def check_syntax():
            if not code:
                return True, "No Python source provided"
            try:
                ast.parse(code)
                return True, "Python AST parsed cleanly"
            except SyntaxError as exc:
                return False, f"SyntaxError line {exc.lineno}: {exc.msg}"

        def check_secrets():
            payload = f"{code}\n{task.get('diff', '')}"
            for pattern in _SECRET_PATTERNS:
                if pattern.search(payload):
                    return False, f"Potential secret matched: {pattern.pattern}"
            return True, "No secret patterns matched"

        def check_format():
            bad_lines = [
                i + 1 for i, line in enumerate(code.splitlines())
                if line.endswith((" ", "\t"))
            ]
            if bad_lines:
                return False, f"Trailing whitespace on lines {bad_lines[:5]}"
            return True, "No trailing whitespace"

        def check_deps():
            flagged = [d for d in deps if d in blocked_deps]
            if flagged:
                return False, f"Blocked dependencies: {', '.join(flagged)}"
            return True, f"Checked {len(deps)} dependencies"

        return [
            _timed_gate("syntax_valid", check_syntax),
            _timed_gate("secrets_scan", check_secrets),
            _timed_gate("format_check", check_format),
            _timed_gate("dep_audit", check_deps),
        ]

    @staticmethod
    def run_mid_gates(task: dict, model_tier: Tier) -> List[QualityGateResult]:
        """Mid-Gates: 动作执行中"""
        def check_feedforward():
            ok = bool(task.get("analysis_done", False))
            return ok, "Pre-edit analysis recorded" if ok else "Missing analysis_done=True"

        def check_quality_lock():
            elapsed = float(task.get("elapsed_sec", 0.0))
            limit = float(task.get("time_budget_sec", 300.0))
            ok = elapsed <= limit
            return ok, f"Elapsed {elapsed:.1f}s / {limit:.1f}s (tier={model_tier.value})"

        def check_routing():
            ok = bool(task.get("routing_verified", True))
            return ok, "Tool routing verified" if ok else "Routing rule violated"

        def check_tier():
            required = task.get("required_max_tier", "L3")
            order = {"L0": 0, "L1": 1, "L2": 2, "L3": 3}
            ok = order[model_tier.value] <= order.get(required, 3)
            return ok, f"Model tier={model_tier.value}, max_allowed={required}"

        return [
            _timed_gate("feedforward", check_feedforward),
            _timed_gate("quality_lock", check_quality_lock),
            _timed_gate("routing_check", check_routing),
            _timed_gate("model_tier", check_tier),
        ]

    @staticmethod
    def run_post_gates(task: dict) -> List[QualityGateResult]:
        """Post-Gates: 动作执行后"""
        def check_tests():
            if "tests_passed" not in task:
                return False, "Missing tests_passed verification flag"
            ok = bool(task["tests_passed"])
            return ok, "Tests passed" if ok else "Tests failed"

        def check_coverage():
            threshold = float(task.get("min_coverage_pct", 80.0))
            cov = task.get("coverage_pct")
            if cov is None:
                return False, f"Missing coverage_pct (threshold {threshold:.1f}%)"
            ok = float(cov) >= threshold
            return ok, f"Coverage {float(cov):.1f}% vs threshold {threshold:.1f}%"

        def check_rollback():
            plan = str(task.get("rollback_plan", "")).strip()
            return bool(plan), "Rollback plan present" if plan else "Missing rollback_plan"

        def check_audit():
            ok = bool(task.get("audit_log_enabled", True))
            return ok, "Audit log enabled" if ok else "Audit logging disabled"

        return [
            _timed_gate("test_pass", check_tests),
            _timed_gate("coverage_min", check_coverage),
            _timed_gate("rollback_ready", check_rollback),
            _timed_gate("audit_log", check_audit),
        ]


class EvolutionTracker:
    """自演化追踪器 - 记录 outcome + 决定升级/降级"""

    def __init__(self, rule_engine: RuleEngine):
        self.rule_engine = rule_engine
        self.audit_log: List[dict] = []

    def record(self, rule_id: str, outcome: str):
        """记录一次 outcome: 'pass' / 'fail' / 'ignored' / 'false_positive'"""
        rule = self.rule_engine.get_rule(rule_id)
        if not rule:
            return

        entry = {
            "rule_id": rule_id,
            "outcome": outcome,
            "timestamp": datetime.now().isoformat(),
        }
        self.audit_log.append(entry)

        if outcome == "ignored":
            rule.ignored_count += 1
            rule.last_violation_at = datetime.now()
        elif outcome == "false_positive":
            rule.false_positive_count += 1

    def evolve(self):
        """根据累积数据,决定是否升级/降级"""
        changes = []
        for rule in self.rule_engine.list_active():
            # P2 → P1 升级
            if rule.enforcement == Enforcement.ADVISORY and rule.ignored_count >= 5:
                rule.enforcement = Enforcement.STRICT
                changes.append(f"{rule.id} {rule.name}: advisory → strict")
                rule.ignored_count = 0  # 重置计数
            # P1 → P0 升级
            elif rule.enforcement == Enforcement.STRICT and rule.ignored_count >= 10:
                rule.enforcement = Enforcement.LOCKDOWN
                changes.append(f"{rule.id} {rule.name}: strict → lockdown")
                rule.ignored_count = 0
            # 降级:误报率高
            elif rule.false_positive_count >= 3:
                if rule.enforcement == Enforcement.LOCKDOWN:
                    rule.enforcement = Enforcement.STRICT
                    changes.append(f"{rule.id} {rule.name}: lockdown → strict (false positive)")
                    rule.false_positive_count = 0

        return changes


class AHE:
    """AHE 主入口"""

    def __init__(self, model_name: str, context_length: int = 0):
        self.model_name = model_name
        self.tier = CapabilityDetector.detect(model_name, context_length)
        self.rule_engine = RuleEngine(self.tier)
        self.evolution = EvolutionTracker(self.rule_engine)

    def run_task(self, task: dict) -> Dict:
        """跑一个任务,完整走 12 道门"""
        print(f"[AHE] Tier detected: {self.tier.value} ({self.model_name})")
        active_rules = self.rule_engine.list_active()
        print(f"[AHE] {len(active_rules)}/8 rules enabled")

        for rule in active_rules:
            if rule.enforcement == Enforcement.LOCKDOWN:
                print(f"[AHE] P0 lockdown: {rule.name}")
            elif rule.enforcement == Enforcement.STRICT:
                print(f"[AHE] P1 strict: {rule.name}")
            elif rule.enforcement == Enforcement.ADVISORY:
                print(f"[AHE] P2 advisory: {rule.name}")

        # Pre-gates
        pre = QualityGates.run_pre_gates(task)
        # Mid-gates
        mid = QualityGates.run_mid_gates(task, self.tier)
        # Post-gates
        post = QualityGates.run_post_gates(task)

        all_gates = pre + mid + post
        passed = sum(1 for g in all_gates if g.passed)
        total = len(all_gates)

        for idx, g in enumerate(all_gates, 1):
            status = "PASS" if g.passed else "FAIL"
            print(f"[AHE] Quality gate {idx}/{total}: {status} - {g.gate_name} ({g.message})")

        return {
            "tier": self.tier.value,
            "active_rules": len(active_rules),
            "gates_passed": passed,
            "gates_total": total,
            "results": all_gates,
        }
