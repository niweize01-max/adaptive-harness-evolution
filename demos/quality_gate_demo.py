"""
Quality Gate Demo

演示 12 道质量门(3 阶段 × 4 类型)
"""

import sys
sys.path.insert(0, "src")

from ahe_core import AHE, QualityGates


def main():
    print("=" * 60)
    print("  Quality Gates Demo - 12 Gates")
    print("=" * 60)
    print()

    task = {"type": "production_deploy"}

    # Pre-gates(4)
    print("--- PRE-GATES (4) ---")
    pre = QualityGates.run_pre_gates(task)
    for g in pre:
        status = "✓" if g.passed else "✗"
        print(f"  [{status}] {g.gate_name} ({g.duration_ms}ms): {g.message}")

    # Mid-gates(4)
    print()
    print("--- MID-GATES (4) ---")
    ahe = AHE("minimax-m2.7", 1_000_000)
    mid = QualityGates.run_mid_gates(task, ahe.tier)
    for g in mid:
        status = "✓" if g.passed else "✗"
        print(f"  [{status}] {g.gate_name}: {g.message}")

    # Post-gates(4)
    print()
    print("--- POST-GATES (4) ---")
    post = QualityGates.run_post_gates(task)
    for g in post:
        status = "✓" if g.passed else "✗"
        print(f"  [{status}] {g.gate_name} ({g.duration_ms}ms): {g.message}")

    total = len(pre) + len(mid) + len(post)
    passed = sum(1 for g in pre + mid + post if g.passed)

    print()
    print(f"[Summary] {passed}/{total} gates passed")
    print("=" * 60)


if __name__ == "__main__":
    main()
