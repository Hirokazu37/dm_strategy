"""
送付タイミング最適化

購買履歴データから、顧客ごと・セグメントごとの
最適なDM送付タイミング（曜日・月・購買サイクル）を算出します。
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import os
import argparse

# ── ユーティリティ ───────────────────────────────────────────
WEEKDAY_JP = ["月", "火", "水", "木", "金", "土", "日"]
MONTH_JP = [f"{m}月" for m in range(1, 13)]


def load_purchase_history(filepath: str) -> pd.DataFrame:
    """購買履歴CSVを読み込む（customer_id, purchase_date, amount）"""
    df = pd.read_csv(filepath, parse_dates=["purchase_date"])
    df["weekday"] = df["purchase_date"].dt.weekday        # 0=月
    df["month"]   = df["purchase_date"].dt.month
    df["year"]    = df["purchase_date"].dt.year
    return df


# ── 購買サイクル計算 ─────────────────────────────────────────
def compute_purchase_cycle(df: pd.DataFrame) -> pd.DataFrame:
    """顧客ごとの平均購買間隔（日）を計算"""
    df_sorted = df.sort_values(["customer_id", "purchase_date"])
    df_sorted["prev_date"] = df_sorted.groupby("customer_id")["purchase_date"].shift(1)
    df_sorted["days_since_prev"] = (df_sorted["purchase_date"] - df_sorted["prev_date"]).dt.days

    cycle = (
        df_sorted.dropna(subset=["days_since_prev"])
        .groupby("customer_id")["days_since_prev"]
        .agg(平均購買間隔=("mean"), 購買回数=("count"))
        .round(1)
        .reset_index()
    )
    return cycle


# ── 最適送付日算出 ───────────────────────────────────────────
def recommend_send_date(cycle: pd.DataFrame, today: str = None) -> pd.DataFrame:
    """平均購買間隔の80%タイミングでDM送付日を推奨"""
    if today is None:
        today = pd.Timestamp.today().normalize()
    else:
        today = pd.Timestamp(today)

    # 送付推奨日 = 今日 + 購買間隔×0.8（購買直前に届くよう調整）
    cycle = cycle.copy()
    cycle["推奨送付日"] = today + pd.to_timedelta(
        (cycle["平均購買間隔"] * 0.8).round().astype(int), unit="D"
    )
    return cycle


# ── 曜日・月別分析 ───────────────────────────────────────────
def analyze_best_weekday(df: pd.DataFrame) -> pd.Series:
    """購買が多い曜日を集計"""
    wd = df.groupby("weekday")["amount"].sum()
    wd.index = [WEEKDAY_JP[i] for i in wd.index]
    return wd.sort_values(ascending=False)


def analyze_best_month(df: pd.DataFrame) -> pd.Series:
    """購買が多い月を集計"""
    mo = df.groupby("month")["amount"].sum()
    mo.index = [MONTH_JP[i - 1] for i in mo.index]
    return mo


# ── 可視化 ───────────────────────────────────────────────────
def plot_timing_analysis(df: pd.DataFrame, output_dir: str = "reports") -> None:
    os.makedirs(output_dir, exist_ok=True)

    wd = analyze_best_weekday(df)
    mo = analyze_best_month(df)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle("購買タイミング分析（DM送付最適化）", fontsize=14, fontweight="bold")

    # 曜日別
    axes[0].bar(wd.index, wd.values, color="steelblue")
    axes[0].set_title("曜日別 購買金額合計")
    axes[0].set_ylabel("購買金額（円）")
    axes[0].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))

    # 月別
    axes[1].bar(mo.index, mo.values, color="coral")
    axes[1].set_title("月別 購買金額合計")
    axes[1].set_ylabel("購買金額（円）")
    axes[1].yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))

    plt.tight_layout()
    out_path = os.path.join(output_dir, "timing_analysis.png")
    plt.savefig(out_path, dpi=150)
    print(f"[保存] {out_path}")


# ── エントリポイント ─────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="DM送付タイミング最適化")
    parser.add_argument("--input",  required=True, help="購買履歴CSVパス")
    parser.add_argument("--output", default="data/results/send_schedule.csv")
    args = parser.parse_args()

    df = load_purchase_history(args.input)
    print(f"[読込] {len(df):,} 件の購買データ")

    cycle = compute_purchase_cycle(df)
    schedule = recommend_send_date(cycle)
    plot_timing_analysis(df)

    print("\n📅 送付スケジュール（上位10件）")
    print(schedule.sort_values("推奨送付日").head(10).to_string(index=False))

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    schedule.to_csv(args.output, index=False, encoding="utf-8-sig")
    print(f"\n[保存] {args.output}")

    wd_top = analyze_best_weekday(df).index[0]
    mo_top = analyze_best_month(df).sort_values(ascending=False).index[0]
    print(f"\n💡 推奨送付曜日: {wd_top}曜日 | 推奨送付月: {mo_top}")


if __name__ == "__main__":
    main()
