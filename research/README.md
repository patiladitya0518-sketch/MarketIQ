# MarketIQ X research experiments

## Research question
Does adding causal trend/volatility regime features improve out-of-sample three-class (SELL/HOLD/BUY) classification over an otherwise identical ML baseline?

The research code is experimental and separate from the existing live signal engine. **No accuracy or profitability claims are made without running actual experiments.**

## Offline experiments
Install backend dependencies (including pandas, numpy, scikit-learn), then from the repository root:

```bash
python research/regime_experiment.py --csv data/daily_prices.csv
python research/walk_forward.py --csv data/daily_prices.csv --min-train 180 --test-size 40
python -m unittest discover -s research -p "test_*.py"
```

CSV columns: `date,close,volume`. Use unique daily dates and adjusted historical prices. Results JSON files are experiment outputs, not trained models deployed to the app.

## Website
Run the existing FastAPI backend and Next.js frontend, sign in, and visit `/research`. The authenticated endpoint `GET /research/walk-forward/{symbol}` fetches adjusted Yahoo Finance daily history and runs expanding-window evaluation. Valid periods: `2y`, `5y`. Long requests may take time. Network/data-provider availability is not guaranteed.

## Evaluation
- Causal historical indicators; forward-return labels and a horizon embargo.
- Majority-class vs ML without regime vs ML with regime.
- Chronological expanding-window evaluation and non-overlapping test folds.
- Macro F1, balanced accuracy, multiclass Brier, log loss, coverage, selected-prediction F1.
- The confidence threshold is **not calibrated**; abstention is exploratory only.

## Remaining research requirements
- Probability calibration with a separate chronological validation set.
- SHAP/feature explanations and feature ablations.
- Transaction costs, slippage, benchmark buy-and-hold, max drawdown and Sharpe.
- Multi-symbol comparisons and statistical uncertainty estimates.
- Independent literature review, reproducibility metadata, publication manuscript.
- Real-data test run, frontend build, backend integration test and security review.

Do not claim a research result, a published paper, or guaranteed returns based solely on the presence of these features.
