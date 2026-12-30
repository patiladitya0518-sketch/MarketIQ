"""Expanding-window, embargoed evaluation for MarketIQ's offline research track.

This module does not place trades or modify production recommendations.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier

from regime_experiment import FEATURES, REGIME_FEATURES, _score, prepare_frame


def _model(name):
    if name == "majority_baseline":
        return DummyClassifier(strategy="prior")
    return HistGradientBoostingClassifier(
        max_iter=100, max_leaf_nodes=10, l2_regularization=1, random_state=42
    )


def _full_probabilities(model, features):
    raw = model.predict_proba(features)
    probabilities = np.zeros((len(features), 3), dtype=float)
    for j, cls in enumerate(model.classes_):
        probabilities[:, int(cls)] = raw[:, j]
    return probabilities


def walk_forward(df, horizon=5, min_train=180, test_size=40, abstain_below=0.0):
    """Non-overlapping test windows with expanding training and a horizon embargo.

    For a test starting at index s, last training index is s-horizon-1.
    This excludes any training label whose future-return endpoint falls
    on or after the test start.
    """
    if horizon < 1 or min_train < 60 or test_size < 10:
        raise ValueError("horizon >= 1, min_train >= 60 and test_size >= 10 required")
    if not 0 <= abstain_below < 1:
        raise ValueError("abstain_below must be in [0,1)")
    first_test = min_train + horizon
    if len(df) - first_test < test_size:
        raise ValueError("not enough observations for one full test window")

    experiments = {
        "majority_baseline": FEATURES,
        "ml_without_regime": FEATURES,
        "ml_with_regime": REGIME_FEATURES,
    }
    folds = []
    for start in range(first_test, len(df) - test_size + 1, test_size):
        train = df.iloc[:start - horizon]
        test = df.iloc[start:start + test_size]
        y_train = train["target"].astype(int).to_numpy()
        y_test = test["target"].astype(int).to_numpy()
        fold = {
            "train_start": str(train["date"].iloc[0].date()),
            "train_end": str(train["date"].iloc[-1].date()),
            "test_start": str(test["date"].iloc[0].date()),
            "test_end": str(test["date"].iloc[-1].date()),
            "train_rows": len(train), "test_rows": len(test),
            "models": {},
        }
        for name, cols in experiments.items():
            model = _model(name)
            model.fit(train[cols], y_train)
            probs = _full_probabilities(model, test[cols])
            metrics = _score(y_test, probs, [0, 1, 2])
            confidence = probs.max(axis=1)
            selected = confidence >= abstain_below
            metrics["coverage"] = round(float(selected.mean()), 4)
            metrics["selected_rows"] = int(selected.sum())
            metrics["selected_macro_f1"] = (
                round(float(_score(y_test[selected], probs[selected], [0, 1, 2])["macro_f1"]), 4)
                if selected.any() else None
            )
            fold["models"][name] = metrics
        folds.append(fold)

    summary = {}
    for name in experiments:
        # Macro-average across equally sized complete test folds.
        summary[name] = {
            metric: round(float(np.mean([f["models"][name][metric] for f in folds])), 4)
            for metric in ("accuracy", "balanced_accuracy", "macro_f1", "multiclass_brier", "log_loss", "coverage")
        }
        summary[name]["selected_macro_f1"] = (
            round(float(np.mean([
                f["models"][name]["selected_macro_f1"]
                for f in folds if f["models"][name]["selected_macro_f1"] is not None
            ])), 4)
            if any(f["models"][name]["selected_macro_f1"] is not None for f in folds) else None
        )
    return {
        "protocol": "expanding-window walk-forward, non-overlapping test windows, horizon embargo",
        "horizon": horizon,
        "test_size": test_size,
        "min_train": min_train,
        "abstain_below": abstain_below,
        "fold_count": len(folds),
        "summary": summary,
        "folds": folds,
        "caveats": [
            "No hyperparameter search; settings fixed in advance.",
            "Abstention threshold is fixed, not tuned on the test folds.",
            "Scores are classification metrics, not trading returns.",
            "No transaction costs, slippage, calibration or SHAP in this version.",
        ],
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", required=True)
    parser.add_argument("--horizon", type=int, default=5)
    parser.add_argument("--threshold", type=float, default=0.01)
    parser.add_argument("--min-train", type=int, default=180)
    parser.add_argument("--test-size", type=int, default=40)
    parser.add_argument("--abstain-below", type=float, default=0.0)
    parser.add_argument("--output", default="research/walk_forward_results.json")
    args = parser.parse_args()
    frame = prepare_frame(pd.read_csv(args.csv), horizon=args.horizon, threshold=args.threshold)
    results = walk_forward(frame, args.horizon, args.min_train, args.test_size, args.abstain_below)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps({"fold_count": results["fold_count"], "summary": results["summary"]}, indent=2))


if __name__ == "__main__":
    main()
