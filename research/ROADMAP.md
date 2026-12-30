# MarketIQ X — Research development checklist

## Delivered in research branch
- [x] Preserve existing MarketIQ production signal engine and UI.
- [x] Causal daily-price features and market-regime indicators.
- [x] Three-class future-return labelling.
- [x] Chronological holdout and embargo.
- [x] Expanding-window, non-overlapping walk-forward folds.
- [x] Baseline comparison and classification reliability metrics.
- [x] Experimental abstention coverage metric (uncalibrated).

## Remaining work before a research submission
- [ ] Run tests and experiments with sourced, reproducible historical NSE data.
- [ ] Validate split and label logic on several tickers, time periods and market regimes.
- [ ] Add probability calibration with strictly nested chronological validation.
- [ ] Add transaction-cost-aware strategy simulation, benchmark comparisons and drawdown.
- [ ] Compare existing MarketIQ rule-based signals against ML on identical dates.
- [ ] Add feature attribution (e.g. SHAP), ablations and robustness analysis.
- [ ] Add research dashboard and optional authenticated backend integration.
- [ ] Conduct literature review and verify novelty against current publications.
- [ ] Write paper with real measured results and limitations; seek supervisor approval.

## Important distinctions
ML predictions are **not** profitable trade guarantees. Confidence from an uncalibrated model is not a trustworthy probability of correctness. Walk-forward classification performance alone cannot establish financial utility.
