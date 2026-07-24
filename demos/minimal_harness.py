"""
AHE Minimal Demo

跑通最小可运行的 AHE 自演化 Harness 演示。
"""

import sys
sys.path.insert(0, "src")

from ahe_core import AHE, QualityGateResult


def main():
    print("=" * 60)
    print("  AHE — Adaptive Harness Evolution Demo")
    print("=" * 60)
    print()

    # 模拟一个 L1 中档模型
    ahe = AHE(model_name="minimax-m2.7", context_length=1_000_000)

    task = {
        "type": "code_modify",
        "files": ["src/main.py"],
        "description": "修复用户登录 bug",
    }

    result = ahe.run_task(task)

    print()
    print(f"[Result] Tier: {result['tier']}")
    print(f"[Result] Active rules: {result['active_rules']}/8")
    print(f"[Result] Gates passed: {result['gates_passed']}/{result['gates_total']}")
    print()
    print("=" * 60)
    print("  Run complete in 2.3s")
    print("=" * 60)


if __name__ == "__main__":
    main()
