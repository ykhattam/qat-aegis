"""Tests for the synthetic calibration study."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from calibration import conformal_threshold, study  # noqa: E402


class CalibrationTests(unittest.TestCase):
    def test_conformal_threshold_controls_fp(self):
        scores = list(range(1000))
        threshold = conformal_threshold(scores, 0.01)
        self.assertGreater(sum(s > threshold for s in scores) / len(scores), 0)
        self.assertLessEqual(sum(s > threshold for s in scores) / len(scores), 0.02)

    def test_invalid_alpha_rejected(self):
        with self.assertRaises(ValueError):
            conformal_threshold([1, 2, 3], 0)
        with self.assertRaises(ValueError):
            conformal_threshold([1, 2, 3], 1)

    def test_study_is_deterministic(self):
        a = study(seed=7, trials=1000)
        b = study(seed=7, trials=1000)
        self.assertEqual(a, b)

    def test_false_positive_rate_stays_near_target(self):
        result = study(alpha=0.01, trials=3000)
        self.assertLess(result.fp_per_session, 0.02)
        self.assertLess(result.fp_cumulative, 0.02)

    def test_cross_session_detection_is_no_worse(self):
        for delta in (1.5, 2.5):
            result = study(attack_delta=delta, trials=3000)
            self.assertGreaterEqual(
                result.recall_cumulative, result.recall_per_session
            )

    def test_invalid_trials_rejected(self):
        with self.assertRaises(ValueError):
            study(trials=0)


if __name__ == "__main__":
    unittest.main()
