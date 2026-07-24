"""
Feedforward Pattern Demo

演示 Pattern 1: Feedforward-First Debugging
"""

import sys
sys.path.insert(0, "src")

from ahe_core import AHE, Enforcement


def main():
    print("=" * 60)
    print("  Pattern 1: Feedforward-First Debugging")
    print("=" * 60)
    print()

    ahe = AHE(model_name="deepseek-v4-flash", context_length=1_000_000)

    # 模拟调试任务
    print("[Feedforward] Before fixing, must complete 4-phase analysis:")
    print("  1. 复现 bug")
    print("  2. 隔离问题")
    print("  3. 定位根因")
    print("  4. 修复 + 测试")
    print()

    # 检查 feedforward 规则是否在 active set
    ff_rule = ahe.rule_engine.get_rule("R1")
    print(f"[Rule R1] {ff_rule.name}: enforcement={ff_rule.enforcement.value}")

    if ff_rule.enforcement == Enforcement.LOCKDOWN:
        print("[LOCKDOWN] Feedforward is BLOCKING - cannot skip analysis")
    else:
        print(f"[OK] Feedforward enforcement level: {ff_rule.enforcement.value}")

    print()
    print("=" * 60)
    print("  Pattern 1 demo complete")
    print("=" * 60)


if __name__ == "__main__":
    main()
