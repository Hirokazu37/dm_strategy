# 通販DM戦略最適化プロジェクト

通販事業のダイレクトメール（DM）施策を科学的に最適化するための分析リポジトリです。

## 概要

| モジュール | 内容 |
|---|---|
| 顧客セグメンテーション | RFM分析・クラスタリングで顧客を分類 |
| 送付タイミング最適化 | 購買履歴から最適な送付時期を算出 |
| レスポンス率分析 | DM施策の効果測定・可視化 |
| A/Bテスト管理 | 仮説検定による施策比較 |

## ディレクトリ構成

```
dm_strategy/
├── data/
│   ├── raw/          # 生データ（顧客情報・購買履歴など）
│   ├── processed/    # 前処理済みデータ
│   └── results/      # 分析結果出力
├── notebooks/        # 探索的分析・レポート用Jupyter Notebook
├── src/
│   ├── segmentation/ # 顧客セグメンテーション
│   ├── timing/       # 送付タイミング最適化
│   ├── response_analysis/ # レスポンス率分析
│   └── ab_testing/   # A/Bテスト管理
├── reports/          # 自動生成レポート（HTML/PDF）
├── tests/            # ユニットテスト
└── docs/             # ドキュメント
```

## セットアップ

```bash
# リポジトリのクローン
git clone https://github.com/your-org/dm_strategy.git
cd dm_strategy

# 仮想環境の作成
python -m venv venv
source venv/bin/activate  # Windowsは: venv\Scripts\activate

# 依存パッケージのインストール
pip install -r requirements.txt
```

## 使い方

### 1. 顧客セグメンテーション
```bash
python src/segmentation/rfm_analysis.py --input data/raw/customers.csv
```

### 2. 送付タイミング最適化
```bash
python src/timing/optimize_timing.py --input data/processed/purchase_history.csv
```

### 3. レスポンス率分析
```bash
python src/response_analysis/analyze.py --campaign_id CAMP_001
```

### 4. A/Bテスト
```bash
python src/ab_testing/run_test.py --config configs/ab_test_config.yaml
```

## データ形式

### 顧客データ（customers.csv）
| カラム | 型 | 説明 |
|---|---|---|
| customer_id | str | 顧客ID |
| last_purchase_date | date | 最終購買日 |
| purchase_count | int | 購買回数 |
| total_amount | float | 累計購買金額 |
| dm_received | int | DM受領回数 |
| dm_responded | int | DM反応回数 |

## ライセンス
MIT License
