"""
サンプルデータ生成スクリプト

テスト・デモ用のダミーデータを生成します。
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

np.random.seed(42)
N = 500
TODAY = datetime.today()

def generate_customers():
    last_purchase = [TODAY - timedelta(days=int(d)) for d in np.random.exponential(90, N)]
    return pd.DataFrame({
        "customer_id":     [f"C{i:05d}" for i in range(N)],
        "last_purchase_date": [d.strftime("%Y-%m-%d") for d in last_purchase],
        "purchase_count":  np.random.poisson(5, N) + 1,
        "total_amount":    (np.random.lognormal(10, 1, N)).round(-2),
        "dm_received":     np.random.randint(0, 20, N),
        "dm_responded":    np.random.randint(0, 5, N),
    })

def generate_purchase_history():
    rows = []
    for i in range(N // 2):
        cid = f"C{i:05d}"
        n_purchases = np.random.randint(2, 12)
        dates = sorted([TODAY - timedelta(days=int(d)) for d in np.random.uniform(0, 365, n_purchases)])
        for d in dates:
            rows.append({"customer_id": cid, "purchase_date": d.strftime("%Y-%m-%d"),
                         "amount": round(np.random.lognormal(9, 0.8))})
    return pd.DataFrame(rows)

def generate_campaigns():
    segs = ["優良顧客", "見込み顧客", "離反リスク顧客", "休眠顧客"]
    rows = []
    for i, seg in enumerate(segs):
        sent = np.random.randint(500, 2000)
        rate = {"優良顧客": 0.15, "見込み顧客": 0.08, "離反リスク顧客": 0.05, "休眠顧客": 0.02}[seg]
        rows.append({
            "campaign_id": f"CAMP_{i+1:03d}", "segment": seg,
            "dm_sent": sent, "dm_responded": int(sent * rate * np.random.uniform(0.8, 1.2)),
            "dm_cost_per_unit": 120, "avg_order_value": 4500,
        })
    return pd.DataFrame(rows)

def generate_ab_data():
    tests = [
        ("TEST_001", "デザインA vs B", 0.08, 0.11, 800),
        ("TEST_002", "割引5% vs 10%",  0.10, 0.105, 600),
        ("TEST_003", "件名パターン",    0.06, 0.09, 1000),
    ]
    rows = []
    for tid, name, ra, rb, base in tests:
        for variant, rate in [("A", ra), ("B", rb)]:
            sent = base + np.random.randint(-50, 50)
            rows.append({"test_id": tid, "campaign_name": name, "variant": variant,
                         "sent": sent, "responded": int(sent * rate)})
    return pd.DataFrame(rows)

if __name__ == "__main__":
    os.makedirs("data/raw", exist_ok=True)
    generate_customers().to_csv("data/raw/customers.csv", index=False, encoding="utf-8-sig")
    generate_purchase_history().to_csv("data/raw/purchase_history.csv", index=False, encoding="utf-8-sig")
    generate_campaigns().to_csv("data/raw/campaigns.csv", index=False, encoding="utf-8-sig")
    generate_ab_data().to_csv("data/raw/ab_tests.csv", index=False, encoding="utf-8-sig")
    print("✅ サンプルデータを data/raw/ に生成しました")
