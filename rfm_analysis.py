"""
顧客セグメンテーション - RFM分析 + K-meansクラスタリング

RFM指標:
  R (Recency)   : 最終購買からの経過日数（小さいほど良い）
  F (Frequency) : 購買回数（多いほど良い）
  M (Monetary)  : 累計購買金額（多いほど良い）
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, date
import argparse
import os

# ── セグメント定義 ───────────────────────────────────────────
SEGMENT_LABELS = {
    0: "休眠顧客",       # R高・F低・M低
    1: "優良顧客",       # R低・F高・M高
    2: "見込み顧客",     # R中・F中・M中
    3: "離反リスク顧客", # R高・F中・M中
}

DM_PRIORITY = {
    "優良顧客":       "最優先 - 新商品・限定オファー",
    "見込み顧客":     "優先   - アップセル・ポイント訴求",
    "離反リスク顧客": "要対応 - 特別割引・呼び戻し",
    "休眠顧客":       "低優先 - 大型セール時のみ",
}

# ── データ読み込み & RFM計算 ─────────────────────────────────
def load_and_compute_rfm(filepath: str, reference_date: date = None) -> pd.DataFrame:
    """CSVを読み込み、RFMスコアを計算する"""
    df = pd.read_csv(filepath, parse_dates=["last_purchase_date"])
    if reference_date is None:
        reference_date = datetime.today().date()

    df["recency"] = (pd.Timestamp(reference_date) - df["last_purchase_date"]).dt.days
    df = df.rename(columns={
        "purchase_count": "frequency",
        "total_amount":   "monetary",
    })
    return df[["customer_id", "recency", "frequency", "monetary"]]


# ── クラスタリング ───────────────────────────────────────────
def cluster_customers(rfm: pd.DataFrame, n_clusters: int = 4, random_state: int = 42) -> pd.DataFrame:
    """RFM値を正規化してK-meansクラスタリングを実施"""
    features = rfm[["recency", "frequency", "monetary"]].copy()

    scaler = StandardScaler()
    scaled = scaler.fit_transform(features)

    km = KMeans(n_clusters=n_clusters, random_state=random_state, n_init=10)
    rfm = rfm.copy()
    rfm["cluster"] = km.fit_predict(scaled)

    # クラスタ重心のrecency平均でラベルを割り当て（昇順 = 優良顧客）
    centers = rfm.groupby("cluster")[["recency", "frequency", "monetary"]].mean()
    rank = centers.assign(score=lambda x: -x["recency"] + x["frequency"] + x["monetary"] / 1000)
    rank_sorted = rank["score"].rank(ascending=False).astype(int) - 1
    label_map = {cluster: list(SEGMENT_LABELS.values())[rank] for cluster, rank in rank_sorted.items()}

    rfm["segment"] = rfm["cluster"].map(label_map)
    rfm["dm_priority"] = rfm["segment"].map(DM_PRIORITY)
    return rfm


# ── 可視化 ───────────────────────────────────────────────────
def plot_segments(rfm: pd.DataFrame, output_dir: str = "reports") -> None:
    os.makedirs(output_dir, exist_ok=True)

    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    fig.suptitle("顧客セグメント分布（RFM分析）", fontsize=14, fontweight="bold")

    pairs = [("recency", "frequency"), ("frequency", "monetary"), ("recency", "monetary")]
    labels_jp = {"recency": "直近購買（日）", "frequency": "購買回数", "monetary": "購買金額（円）"}

    for ax, (x, y) in zip(axes, pairs):
        for seg in rfm["segment"].unique():
            sub = rfm[rfm["segment"] == seg]
            ax.scatter(sub[x], sub[y], label=seg, alpha=0.6, s=30)
        ax.set_xlabel(labels_jp[x])
        ax.set_ylabel(labels_jp[y])
        ax.legend(fontsize=8)

    plt.tight_layout()
    out_path = os.path.join(output_dir, "segment_plot.png")
    plt.savefig(out_path, dpi=150)
    print(f"[保存] {out_path}")


def print_summary(rfm: pd.DataFrame) -> None:
    """セグメント別集計を表示"""
    summary = (
        rfm.groupby("segment")
        .agg(
            顧客数=("customer_id", "count"),
            平均直近購買日数=("recency", "mean"),
            平均購買回数=("frequency", "mean"),
            平均購買金額=("monetary", "mean"),
        )
        .round(1)
    )
    summary["DM方針"] = summary.index.map(DM_PRIORITY)
    print("\n📊 セグメント別サマリー")
    print(summary.to_string())


# ── エントリポイント ─────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="RFM分析 & 顧客セグメンテーション")
    parser.add_argument("--input",  required=True, help="顧客CSVファイルパス")
    parser.add_argument("--output", default="data/results/segments.csv", help="出力CSVパス")
    parser.add_argument("--n_clusters", type=int, default=4, help="クラスタ数")
    args = parser.parse_args()

    print(f"[読込] {args.input}")
    rfm = load_and_compute_rfm(args.input)

    print("[実行] クラスタリング...")
    result = cluster_customers(rfm, n_clusters=args.n_clusters)

    print_summary(result)
    plot_segments(result)

    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    result.to_csv(args.output, index=False, encoding="utf-8-sig")
    print(f"\n[保存] セグメント結果: {args.output}")


if __name__ == "__main__":
    main()
