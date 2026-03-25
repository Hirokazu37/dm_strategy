"""
A/Bテスト管理モジュール

カイ二乗検定・z検定でDMパターン（デザイン・コピー・オファー）を
統計的に比較し、有意差を判定します。
"""

import pandas as pd
import numpy as np
from scipy import stats
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import yaml
import os
import argparse

ALPHA = 0.05  # 有意水準


# ── データ読み込み ─────────────────────────────────────────────
def load_ab_data(filepath: str) -> pd.DataFrame:
    """
    期待するカラム:
      test_id, variant (A/B), sent, responded, campaign_name
    """
    return pd.read_csv(filepath)


def load_config(config_path: str) -> dict:
    with open(config_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


# ── 統計検定 ──────────────────────────────────────────────────
def run_proportion_test(sent_a: int, resp_a: int, sent_b: int, resp_b: int) -> dict:
    """2比率のz検定"""
    p_a = resp_a / sent_a
    p_b = resp_b / sent_b
    p_pool = (resp_a + resp_b) / (sent_a + sent_b)
    se = np.sqrt(p_pool * (1 - p_pool) * (1 / sent_a + 1 / sent_b))
    z = (p_b - p_a) / se if se > 0 else 0
    p_value = 2 * (1 - stats.norm.cdf(abs(z)))

    return {
        "rate_a":    p_a,
        "rate_b":    p_b,
        "lift":      (p_b - p_a) / p_a if p_a > 0 else 0,
        "z_stat":    z,
        "p_value":   p_value,
        "significant": p_value < ALPHA,
        "winner":    "B" if (p_b > p_a and p_value < ALPHA) else ("A" if p_value < ALPHA else "引き分け"),
    }


def analyze_all_tests(df: pd.DataFrame) -> pd.DataFrame:
    results = []
    for test_id, group in df.groupby("test_id"):
        a = group[group["variant"] == "A"].iloc[0]
        b = group[group["variant"] == "B"].iloc[0]
        res = run_proportion_test(a["sent"], a["responded"], b["sent"], b["responded"])
        results.append({
            "test_id":      test_id,
            "campaign":     a.get("campaign_name", "-"),
            "rate_A":       res["rate_a"],
            "rate_B":       res["rate_b"],
            "lift":         res["lift"],
            "p_value":      res["p_value"],
            "significant":  res["significant"],
            "winner":       res["winner"],
        })
    return pd.DataFrame(results)


# ── レポート表示 ───────────────────────────────────────────────
def print_ab_report(results: pd.DataFrame) -> None:
    print("\n🧪 A/Bテスト 検定結果レポート")
    print("=" * 70)
    for _, row in results.iterrows():
        sig_mark = "✅ 有意差あり" if row["significant"] else "❌ 有意差なし"
        print(
            f"[{row['test_id']}] {row['campaign']}\n"
            f"  A: {row['rate_A']:.2%}  vs  B: {row['rate_B']:.2%}  "
            f"Lift: {row['lift']:+.1%}  p={row['p_value']:.4f}  {sig_mark}\n"
            f"  → 勝者: {row['winner']}\n"
        )


# ── 可視化 ─────────────────────────────────────────────────────
def plot_ab_results(results: pd.DataFrame, output_dir: str = "reports") -> None:
    os.makedirs(output_dir, exist_ok=True)

    fig, ax = plt.subplots(figsize=(10, max(4, len(results) * 1.5)))
    fig.suptitle("A/Bテスト結果比較", fontsize=14, fontweight="bold")

    y = range(len(results))
    bar_h = 0.35
    colors_a = ["steelblue"] * len(results)
    colors_b = ["coral" if r["significant"] else "lightsalmon" for _, r in results.iterrows()]

    ax.barh([i + bar_h / 2 for i in y], results["rate_A"] * 100, bar_h, label="パターンA", color="steelblue", alpha=0.8)
    ax.barh([i - bar_h / 2 for i in y], results["rate_B"] * 100, bar_h, label="パターンB", color="coral", alpha=0.8)

    for i, (_, row) in enumerate(results.iterrows()):
        label = "★有意差" if row["significant"] else ""
        ax.text(max(row["rate_A"], row["rate_B"]) * 100 + 0.1, i, label, va="center", fontsize=9)

    ax.set_yticks(list(y))
    ax.set_yticklabels([f"{r['test_id']}: {r['campaign']}" for _, r in results.iterrows()])
    ax.set_xlabel("レスポンス率 (%)")
    ax.legend()
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.1f}%"))

    plt.tight_layout()
    out_path = os.path.join(output_dir, "ab_test_results.png")
    plt.savefig(out_path, dpi=150)
    print(f"[保存] {out_path}")


# ── エントリポイント ───────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="A/Bテスト統計検定")
    parser.add_argument("--input",  required=True, help="A/Bテストデータ CSVパス")
    parser.add_argument("--output", default="data/results/ab_test_results.csv")
    args = parser.parse_args()

    df = load_ab_data(args.input)
    results = analyze_all_tests(df)
    print_ab_report(results)
    plot_ab_results(results)

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    results.to_csv(args.output, index=False, encoding="utf-8-sig")
    print(f"[保存] {args.output}")


if __name__ == "__main__":
    main()
