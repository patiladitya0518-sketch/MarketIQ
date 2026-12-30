import unittest

import numpy as np
import pandas as pd

from regime_experiment import prepare_frame
from walk_forward import walk_forward


class WalkForwardTests(unittest.TestCase):
    @staticmethod
    def frame(n=340):
        rng = np.random.default_rng(2026)
        close = 100 * np.exp(np.cumsum(rng.normal(0, 0.012, n)))
        raw = pd.DataFrame({
            "date": pd.date_range("2020-01-01", periods=n, freq="B"),
            "close": close,
            "volume": rng.integers(500, 10000, n),
        })
        return prepare_frame(raw, horizon=5)

    def test_no_overlap_and_embargo(self):
        result = walk_forward(self.frame(), horizon=5, min_train=120, test_size=30)
        self.assertGreaterEqual(result["fold_count"], 2)
        previous_end = None
        for fold in result["folds"]:
            train_end = pd.Timestamp(fold["train_end"])
            test_start = pd.Timestamp(fold["test_start"])
            self.assertLess(train_end, test_start)
            self.assertEqual(fold["test_rows"], 30)
            if previous_end is not None:
                self.assertLess(previous_end, test_start)
            previous_end = pd.Timestamp(fold["test_end"])

    def test_abstention_reports_coverage(self):
        result = walk_forward(self.frame(), min_train=120, test_size=30, abstain_below=0.95)
        for model in result["summary"].values():
            self.assertGreaterEqual(model["coverage"], 0)
            self.assertLessEqual(model["coverage"], 1)

    def test_insufficient_data_rejected(self):
        with self.assertRaises(ValueError):
            walk_forward(self.frame(130), min_train=120, test_size=30)


if __name__ == "__main__":
    unittest.main()
