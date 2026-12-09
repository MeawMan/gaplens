import unittest

from gaplens.profile import mechanism_verdict


class ProfileVerdictTests(unittest.TestCase):
    def test_skipped_auc_provides_no_evidence(self):
        skipped = {"test": "mar_auc", "scope": "network", "note": "not run"}
        self.assertEqual(mechanism_verdict([], [skipped], None), mechanism_verdict([], [], None))

    def test_single_station_can_supply_seasonal_evidence(self):
        seasonal = {"test": "mar_auc", "auc_season": 0.8, "auc_series": None}
        self.assertIn("depends on season", mechanism_verdict([], [seasonal], None))

    def test_other_station_evidence_is_preserved(self):
        paired = {"test": "mar_auc", "auc_season": 0.55, "auc_series": 0.8}
        self.assertIn("values of other series", mechanism_verdict([], [paired], None))
