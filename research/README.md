# MarketIQ Research Track — Regime-Aware Signal Classification

This directory adds an **offline experimental baseline** to the existing MarketIQ application. It does not change live signals, portfolios, paper trading, or the existing backtest engine.

## Research question

Do historical market-regime features improve out-of-sample three-class (SELL / HOLD / BUY) directional classification compared with an otherwise identical ML model without regime features?

**Hypothesis, not a claimed result:** regime-aware features may improve balanced accuracy or macro F1, but this must be established experimentally across multiple symbols and periods.

## Run

From the repository root, install the existing backend dependencies, then run:

```bash
python research/regime_experiment.py --csv path/to/daily_prices.csv --output research/results.json
python -m unittest discover -s research -p "test_*.py"
```

Input CSV columns: `date,close,volume`. Daily dates must be unique; data must be sorted by date internally. Prefer adjusted close and properly adjusted volume where available. Use legally obtained historical data and record the provider, retrieval date, and corporate-action handling.

## What is implemented

- Causal rolling returns, moving averages, volatility, and volume-ratio features.
- Trend and volatility regime indicators from historical observations.
- Three-class future-return labels using a configurable horizon and threshold.
- Chronological train/test split with an embargo equal to the forecast horizon.
- Majority-class, ML without regime, and ML with regime comparisons.
- Macro F1, balanced accuracy, accuracy, multiclass Brier score, and log loss.
- JSON experiment output. No trained model is promoted to the live app.

## What is NOT implemented yet

- Walk-forward cross-validation and nested hyperparameter tuning.
- Probability calibration, abstention/uncertainty policy, and SHAP.
- Realistic transaction costs, slippage, portfolio-level performance, and buy-and-hold comparison.
- Multi-stock / multi-regime robustness and statistical significance testing.
- Frontend experiment dashboard and API integration.
- Verified research novelty, completed experiments, or a published paper.

## Publication protocol

1. Review recent literature on market regime detection, temporal evaluation, and calibrated financial classification.
2. Freeze the research question and baselines before testing.
3. Use multiple stocks and chronological out-of-sample windows; avoid selecting only profitable symbols.
4. Tune hyperparameters only within training periods.
5. Compare the rule-based MarketIQ engine separately from the ML baselines.
6. Add transaction costs and walk-forward backtests before claiming trading benefits.
7. Publish actual results, negative findings, data limitations, and reproducible code.

**This is research software, not financial advice or a promise of returns.**
