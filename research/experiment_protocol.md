# MarketIQ X — Research protocol and publication checklist

## Proposed title
**Regime-Aware Classification of Indian Equity Returns with Chronological Validation and Uncertainty Analysis**

## Research question
Can trend and volatility regime indicators improve out-of-sample classification of five-day equity returns relative to an identical model trained without regime indicators?

## Hypotheses
H0: The regime-aware model has no improvement in mean out-of-sample macro F1.
H1: The regime-aware model improves mean out-of-sample macro F1.

This is a hypothesis, **not an established contribution or result**.

## Current methods
Three-class labels based on future five-session returns: SELL below -1%, HOLD between -1% and +1%, BUY above +1%. Historical features: 1-day and 5-day return, 10-day volatility, 10/30 moving-average gap, volume ratio, historical trend and volatility regime flags. Expanding-window test folds and a 5-session embargo.

## Required additional experiments before submitting a paper
1. Repeat experiments on a predeclared list of NSE symbols, including different sectors and market capitalizations.
2. Freeze datasets, adjusted-price policy, sample dates, model hyperparameters and fold boundaries.
3. Compare identical dates and horizons against the original rule-based MarketIQ engine.
4. Perform ablations (remove trend regime, volatility regime, volume feature), report per-class precision/recall and confusion matrices.
5. Implement probability calibration on separate past-only validation data, then evaluate Brier score, reliability plots and abstention coverage.
6. Evaluate trading impact separately with next-session execution, brokerage, spread/slippage, turnover, maximum drawdown, Sharpe, and buy-and-hold.
7. Quantify uncertainty across symbols and windows (confidence intervals, statistical tests), report negative results.
8. Check current peer-reviewed papers to ensure the proposed approach is not already established.
9. Prepare abstract, related work, method, dataset, experimental setup, results, limitations, ethics, references, and reproducibility appendix.

## Publication ethics
Do not fabricate measurements, claim guaranteed profitable trading, present rule-based scores as trained model probabilities, or call a submitted paper published. Supervisor must confirm whether submission, acceptance, or publication is required for the MCA assessment.

## Project delivery checklist
- [x] Existing full-stack MarketIQ application.
- [x] Separate ML research experiments and walk-forward evaluation.
- [x] Authenticated research endpoint and frontend research page.
- [x] GitHub CI workflow for offline research tests.
- [ ] Confirm CI and real NSE-data experiment success.
- [ ] Calibrated probabilities and explainability.
- [ ] Financially realistic backtesting.
- [ ] Verified literature gap and publication manuscript.
