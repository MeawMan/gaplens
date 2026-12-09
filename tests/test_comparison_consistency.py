import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from gaplens import service, webapp
from gaplens.compare import _run_task
from gaplens.methods import Ctx


class ComparisonConsistencyTests(unittest.TestCase):
    def test_spline_score_matches_the_exported_fill_cascade(self):
        dates = pd.date_range("2020-01-01", periods=40)
        truth = pd.Series(np.linspace(10, 200, len(dates)) ** 1.5, index=dates)
        hidden = np.zeros(len(dates), dtype=bool)
        hidden[4] = True
        hidden[15:25] = True
        ctx = Ctx(variable="streamflow")
        _, _, result = _run_task("spline", 0, truth, None, ctx, hidden,
                                 hidden.astype(int), ["pointwise"], {})
        self.assertIsNone(result["error"])
        actual = service.run_fill(truth.mask(hidden), None, ctx, ["spline", "linear"])
        self.assertEqual(actual.loc[hidden, "method"].value_counts().to_dict(), {"linear": 10, "spline": 1})
        error = actual.loc[hidden, "value"] - truth[hidden]
        metrics = {metric: value for _, _, group, metric, value in result["rows"] if group == 0}
        self.assertAlmostEqual(metrics["pointwise.rmse"], np.sqrt(np.mean(error ** 2)))
        self.assertAlmostEqual(metrics["fill.share"], 1 / 11)

    def test_report_uses_requested_preset_without_changing_original_job(self):
        job = {"settings": {"id": "data", "preset": "balanced"}, "res": object()}
        with patch.dict(webapp.JOBS, {"job": job}), patch.dict(webapp.DATASETS, {"data": {}}), \
                patch("gaplens.report.make_report", return_value="report") as render:
            for query, expected in [({"preset": "flood_frequency"}, "flood_frequency"), ({}, "balanced")]:
                code, _, _, _ = webapp.dispatch("GET", "/api/report", {"job": "job", **query}, b"")
                self.assertEqual(code, 200)
                self.assertEqual(render.call_args.args[0]["preset"], expected)
            self.assertEqual(webapp.dispatch("GET", "/api/report", {"job": "job", "preset": "invalid"}, b"")[0], 400)
            self.assertEqual(render.call_count, 2)
