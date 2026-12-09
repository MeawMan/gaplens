import unittest

import pandas as pd

from gaplens.compare import CompareConfig, CompareResult


def comparison(rows):
    long = pd.DataFrame(rows, columns=["method", "rep", "cls", "metric", "value"])
    return CompareResult(long, pd.DataFrame(), pd.DataFrame(), {}, CompareConfig(), "streamflow")


class RecommendationTests(unittest.TestCase):
    def test_only_methods_scored_for_the_preset_are_recommended(self):
        result = comparison([
            ("linear", 0, 0, "pointwise.rmse", 2.0),
            ("other", 0, 0, "fill.share", 1.0),
        ])
        self.assertEqual(result.best({"pointwise": 1}), ["linear"])
        self.assertEqual(result.best("drought"), [])

    def test_unavailable_confidence_interval_has_stable_columns(self):
        result = comparison([("linear", 0, 0, "pointwise.rmse", float("nan"))])
        for metric in ("pointwise.rmse", "pointwise.mae"):
            with self.subTest(metric=metric):
                ci = result.ci(metric)
                self.assertTrue(ci.empty)
                self.assertEqual(ci.index.name, "method")
                self.assertEqual(list(ci.columns), ["mean", "lo", "hi", "n"])
