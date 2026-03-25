"""ユニットテスト"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pandas as pd
import numpy as np
import pytest
from src.response_analysis.analyze import compute_metrics
from src.ab_testing.run_test import run_proportion_test


# ── レスポンス率分析テスト ──────────────────────────────────
def test_compute_metrics_response_rate():
    df = pd.DataFrame([{"dm_sent": 1000, "dm_responded": 80,
                        "dm_cost_per_unit": 100, "avg_order_value": 5000}])
    result = compute_metrics(df)
    assert abs(result["response_rate"].iloc[0] - 0.08) < 1e-9

def test_compute_metrics_roi():
    df = pd.DataFrame([{"dm_sent": 100, "dm_responded": 10,
                        "dm_cost_per_unit": 100, "avg_order_value": 5000}])
    result = compute_metrics(df)
    # revenue=50000, cost=10000 → roi=4.0
    assert abs(result["roi"].iloc[0] - 4.0) < 1e-6


# ── A/Bテストテスト ─────────────────────────────────────────
def test_ab_significant():
    """明らかに有意差がある場合"""
    res = run_proportion_test(1000, 80, 1000, 150)
    assert res["significant"] is True
    assert res["winner"] == "B"

def test_ab_not_significant():
    """差が小さく有意でない場合"""
    res = run_proportion_test(1000, 100, 1000, 102)
    assert res["significant"] is False
    assert res["winner"] == "引き分け"

def test_ab_lift_calculation():
    res = run_proportion_test(1000, 100, 1000, 200)
    assert abs(res["lift"] - 1.0) < 1e-6  # 100%リフト
