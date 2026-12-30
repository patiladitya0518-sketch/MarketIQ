import unittest
import numpy as np
import pandas as pd
from regime_experiment import prepare_frame, evaluate

class ResearchBaselineTests(unittest.TestCase):
    def sample(self, n=260):
        rng = np.random.default_rng(42)
        returns = rng.normal(0.0004, 0.015, n)
        return pd.DataFrame({
            "date": pd.date_range("2020-01-01", periods=n, freq="B"),
            "close": 100 * np.exp(np.cumsum(returns)),
            "volume": rng.integers(1000, 10000, n)
        })

    def test_future_labels_are_excluded(self):
        data = self.sample()
        frame = prepare_frame(data, horizon=5)
        self.assertLess(frame["date"].max(), data["date"].max())
        self.assertEqual(frame["target"].isin([0, 1, 2]).all(), True)

    def test_holdout_has_embargo(self):
        result = evaluate(prepare_frame(self.sample()), horizon=5)
        self.assertEqual(set(result["results"]), {"majority_baseline", "ml_without_regime", "ml_with_regime"})
        self.assertLess(result["train_last_date"], result["test_first_date"])

    def test_duplicate_dates_rejected(self):
        data = self.sample()
        data.loc[1, "date"] = data.loc[0, "date"]
        with self.assertRaises(ValueError):
            prepare_frame(data)

if __name__ == "__main__":
    unittest.main()
