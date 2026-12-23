import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from ahe_core import AHE, CapabilityDetector, Enforcement, QualityGates, RuleEngine, Tier


class TestAHECore(unittest.TestCase):
    def test_all_tiers_instantiate_without_attribute_error(self):
        for tier in Tier:
            engine = RuleEngine(tier)
            active = engine.list_active()
            self.assertGreater(len(active), 0)
            for rule in active:
                self.assertNotEqual(rule.enforcement, Enforcement.DISABLED)

    def test_passing_task_passes_all_12_gates(self):
        task = {
            "code": "def add(a, b):\n    return a + b\n",
            "dependencies": ["stdlib"],
            "blocked_dependencies": [],
            "analysis_done": True,
            "elapsed_sec": 12.0,
            "time_budget_sec": 300.0,
            "routing_verified": True,
            "required_max_tier": "L3",
            "tests_passed": True,
            "coverage_pct": 88.0,
            "min_coverage_pct": 80.0,
            "rollback_plan": "git revert HEAD",
            "audit_log_enabled": True,
        }
        res = AHE("gpt-4o").run_task(task)
        self.assertEqual(res["gates_passed"], 12)
        self.assertEqual(res["gates_total"], 12)

    def test_failing_checks_actually_fail(self):
        bad_task = {
            "code": "def broken(:\n    api_key = 'sk-1234567890abcdef123456'\n",
            "dependencies": ["unsafe-pkg"],
            "blocked_dependencies": ["unsafe-pkg"],
            "analysis_done": False,
            "elapsed_sec": 999.0,
            "time_budget_sec": 300.0,
            "tests_passed": False,
            "coverage_pct": 42.0,
            "min_coverage_pct": 80.0,
            "rollback_plan": "",
        }
        res = AHE("qwen-7b").run_task(bad_task)
        by_name = {g.gate_name: g.passed for g in res["results"]}
        self.assertFalse(by_name["syntax_valid"])
        self.assertFalse(by_name["secrets_scan"])
        self.assertFalse(by_name["dep_audit"])
        self.assertFalse(by_name["feedforward"])
        self.assertFalse(by_name["quality_lock"])
        self.assertFalse(by_name["test_pass"])
        self.assertFalse(by_name["coverage_min"])
        self.assertFalse(by_name["rollback_ready"])

    def test_evolution_escalates_ignored_rule(self):
        ahe = AHE("claude-sonnet-4")
        for _ in range(5):
            ahe.evolution.record("R6", "ignored")
        changes = ahe.evolution.evolve()
        self.assertTrue(any("R6" in c for c in changes))
        self.assertEqual(ahe.rule_engine.get_rule("R6").enforcement, Enforcement.STRICT)


if __name__ == "__main__":
    unittest.main()
