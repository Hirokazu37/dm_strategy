"""
レスポンス率分析

DM施策ごとのレスポンス率（開封・購買転換）を集計・可視化します。
ROI計算と費用対効果レポートも生成します。
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import os
import argparse

# ── データ読み込み ────────────────────────────────────────────
def load_campaign_data(filepath: str) -> pd.DataFrame:
    """
    期待するカラム:
      campaign_id, segment, dm_sent, dm_responded,
      dm_cost_per_unit, avg_order_value
    """
    return pd.read_csv(filepath)


# ── 指標計算 ─────────────────────────────────────────────────
def compute_metrics(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["response_rate"]  = df["dm_responded"] / df["dm_sent"]          # レスポンス率
    df["total_cost"]     = df["dm_sent"] * df["dm_cost_per_unit"]       # 総費用
    df["total_revenue"]  = df["dm_responded"] * df["avg_order_value"]   # 推定売上
    df["roi"]            = (df["total_revenue"] - df["total_cost"]) / df["total_cost"]  # ROI
    df["cost_per_response"] = df["total_cost"] / df["dm_responded"].replace(0, np.nan)  # CPA
    return df


# ── サマリー表示 ──────────────────────────────────────────────
def print_report(df: pd.DataFrame) -> None:
    print("\n📈 DMキャンペーン レスポンス率分析レポート")
    print("=" * 65)
    cols = ["campaign_id", "segment", "dm_sent", "response_rate", "roi", "cost_per_response"]
    disp = df[cols].copy()
    disp["response_rate"]     = disp["response_rate"].map("{:.1%}".format)
    disp["roi"]               = disp["roi"].map("{:+.1%}".format)
    disp["cost_per_response"] = disp["cost_per_response"].map("¥{:,.0f}".format)
    print(disp.to_string(index=False))

    best = df.loc[df["roi"].idxmax()]
    print(f"\n🏆 最高ROIキャンペーン: {best['campaign_id']} ({best['segment']}) "
          f"ROI {best['roi']:+.1%}")


# ── 可視化 ────────────────────────────────────────────────────
def plot_response_analysis(df: pd.DataFrame, output_dir: str = "reports") -> None:
    os.makedirs(output_dir, exist_ok=True)

    fig, axes = plt.subplots(1, 3, figsize=(16, 5))
    fig.suptitle("DMキャンペーン効果分析", fontsize=14, fontweight="bold")

    labels = df["campaign_id"].astype(str) + "\n" + df["segment"]
    x = range(len(df))

    # レスポンス率
    axes[0].bar(x, df["response_rate"] * 100, color="steelblue")
    axes[0].set_title("レスポンス率 (%)")
    axes[0].set_xticks(x); axes[0].set_xticklabels(labels, fontsize=8)
    axes[0].yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:.1f}%"))

    # ROI
    colors = ["green" if r >= 0 else "red" for r in df["roi"]]
    axes[1].bar(x, df["roi"] * 100, color=colors)
    axes[1].axhline(0, color="black", linewidth=0.8)
    axes[1].set_title("ROI (%)")
    axes[1].set_xticks(x); axes[1].set_xticklabels(labels, fontsize=8)
    axes[1].yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:+.0f}%"))

    # CPA（獲得単価）
    axes[2].bar(x, df["cost_per_response"], color="coral")
    axes[2].set_title("獲得単価 CPA（円）")
    axes[2].set_xticks(x); axes[2].set_xticklabels(labels, fontsize=8)
    axes[2].yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"¥{v:,.0f}"))

    plt.tight_layout()
    out_path = os.path.join(output_dir, "response_analysis.png")
    plt.savefig(out_path, dpi=150)
    print(f"[保存] {out_path}")


# ── エントリポイント ──────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="DMレスポンス率分析")
    parser.add_argument("--input",  required=True, help="キャンペーンCSVパス")
    parser.add_argument("--output", default="data/results/response_report.csv")
    args = parser.parse_args()

    df = load_campaign_data(args.input)
    df = compute_metrics(df)
    print_report(df)
    plot_response_analysis(df)

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    df.to_csv(args.output, index=False, encoding="utf-8-sig")
    print(f"\n[保存] {args.output}")


if __name__ == "__main__":
    main()
