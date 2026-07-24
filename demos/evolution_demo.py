"""
Evolution Demo

演示 AHE 自演化机制:规则被忽视 5 次 → 自动从 P2 升级到 P1
"""

import sys
sys.path.insert(0, "src")

from ahe_core import AHE, Enforcement


def main():
    print("=" * 60)
    print("  Evolution Demo - Self-Adaptive Rules")
    print("=" * 60)
    print()

    ahe = AHE("minimax-m2.7", 1_000_000)

    # 找到 P2 advisory 规则
    p2_rule = None
    for rule in ahe.rule_engine.list_active():
        if rule.enforcement == Enforcement.ADVISORY:
            p2_rule = rule
            break

    if not p2_rule:
        print("[Setup] No P2 advisory rule found, demo skipped")
        return

    print(f"[Initial] {p2_rule.id} {p2_rule.name}: enforcement={p2_rule.enforcement.value}")
    print()

    # 模拟规则被忽视 5 次
    print("[Simulation] Recording 5 'ignored' outcomes...")
    for i in range(5):
        ahe.evolution.record(p2_rule.id, "ignored")
        print(f"  - Ignored #{i+1}")

    print()
    print(f"[Before Evolution] {p2_rule.id}: enforcement={p2_rule.enforcement.value}, ignored={p2_rule.ignored_count}")

    # 触发演化
    changes = ahe.evolution.evolve()

    print()
    print(f"[Evolution] Changes: {changes}")
    print(f"[After Evolution] {p2_rule.id}: enforcement={p2_rule.enforcement.value}")

    print()
    print("=" * 60)
    print("  AHE auto-upgraded P2 advisory → P1 strict")
    print("  because the rule was ignored 5+ times in 7 days")
    print("=" * 60)


if __name__ == "__main__":
    main()
