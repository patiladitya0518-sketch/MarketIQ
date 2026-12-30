"""Leakage-conscious research baseline. Offline CSV experiment; not a live trading signal."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.dummy import DummyClassifier
from sklearn.metrics import accuracy_score, balanced_accuracy_score, brier_score_loss, f1_score, log_loss

FEATURES = ["return_1", "return_5", "volatility_10", "ma_gap", "volume_ratio"]
REGIME_FEATURES = FEATURES + ["regime_trend", "regime_volatility"]

def prepare_frame(raw: pd.DataFrame, horizon: int = 5, threshold: float = 0.01) -> pd.DataFrame:
    """Features use present/past observations; target uses future close only."""
    if horizon < 1 or threshold < 0:
        raise ValueError("horizon must be positive and threshold nonnegative")
    required = {"date", "close", "volume"}
    if not required.issubset(raw.columns):
        raise ValueError("CSV needs date, close, volume columns")
    df = raw.copy()
    df["date"] = pd.to_datetime(df["date"], errors="raise")
    if df["date"].duplicated().any():
        raise ValueError("duplicate dates must be resolved before evaluation")
    df = df.sort_values("date").reset_index(drop=True)
    if (df["close"] <= 0).any() or (df["volume"] < 0).any():
        raise ValueError("close must be positive and volume nonnegative")
    close = df["close"].astype(float)
    volume = df["volume"].astype(float)
    ret = close.pct_change()
    df["return_1"] = ret
    df["return_5"] = close.pct_change(5)
    df["volatility_10"] = ret.rolling(10).std()
    ma10 = close.rolling(10).mean()
    ma30 = close.rolling(30).mean()
    df["ma_gap"] = ma10 / ma30 - 1
    df["volume_ratio"] = volume / volume.rolling(10).mean().replace(0, np.nan)
    # Regime indicators depend only on historical data at prediction time.
    df["regime_trend"] = (ma10 > ma30).astype(int)
    df["regime_volatility"] = (df["volatility_10"] > df["volatility_10"].rolling(30).median()).astype(int)
    future_return = close.shift(-horizon) / close - 1
    df["target"] = np.where(future_return > threshold, 2, np.where(future_return < -threshold, 0, 1))
    df.loc[future_return.isna(), "target"] = np.nan
    return df.replace([np.inf, -np.inf], np.nan).dropna(subset=REGIME_FEATURES + ["target"]).reset_index(drop=True)

def _score(y_true, probability, classes):
    full = np.zeros((len(y_true), 3))
    for index, cls in enumerate(classes):
        full[:, int(cls)] = probability[:, index]
    predicted = np.argmax(full, axis=1)
    return {
        "accuracy": round(float(accuracy_score(y_true, predicted)), 4),
        "balanced_accuracy": round(float(balanced_accuracy_score(y_true, predicted)), 4),
        "macro_f1": round(float(f1_score(y_true, predicted, average="macro", zero_division=0)), 4),
        "multiclass_brier": round(float(np.mean(np.sum((full - np.eye(3)[y_true]) ** 2, axis=1))), 4),
        "log_loss": round(float(log_loss(y_true, np.clip(full, 1e-12, 1), labels=[0, 1, 2])), 4),
    }

def evaluate(df: pd.DataFrame, horizon: int = 5, train_ratio: float = 0.7):
    """Single chronological holdout with an embargo preventing label overlap."""
    if not 0.5 <= train_ratio <= 0.85:
        raise ValueError("train_ratio must be between 0.5 and 0.85")
    split = int(len(df) * train_ratio)
    train = df.iloc[:max(0, split - horizon)]
    test = df.iloc[split:]
    if len(train) < 60 or len(test) < 20:
        raise ValueError("insufficient data: provide at least ~150 daily rows")
    y_train = train["target"].astype(int).to_numpy()
    y_test = test["target"].astype(int).to_numpy()
    results = {}
    for name, cols in [("majority_baseline", FEATURES), ("ml_without_regime", FEATURES), ("ml_with_regime", REGIME_FEATURES)]:
        model = (DummyClassifier(strategy="prior") if name == "majority_baseline" else
                 HistGradientBoostingClassifier(max_iter=100, max_leaf_nodes=10, l2_regularization=1, random_state=42))
        model.fit(train[cols], y_train)
        results[name] = _score(y_test, model.predict_proba(test[cols]), model.classes_)
    return {
        "protocol": "chronological holdout, no shuffling, training embargo equal to target horizon",
        "train_rows": len(train), "test_rows": len(test),
        "train_last_date": str(train["date"].iloc[-1].date()),
        "test_first_date": str(test["date"].iloc[0].date()),
        "horizon_days": horizon, "results": results,
        "limitations": "Research baseline only; no transaction costs, corporate-action validation, walk-forward tuning or confidence calibration."
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", required=True, help="CSV with date,close,volume; daily adjusted prices recommended")
    parser.add_argument("--horizon", type=int, default=5)
    parser.add_argument("--threshold", type=float, default=0.01)
    parser.add_argument("--output", default="research/results.json")
    args = parser.parse_args()
    data = prepare_frame(pd.read_csv(args.csv), args.horizon, args.threshold)
    result = evaluate(data, args.horizon)
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
