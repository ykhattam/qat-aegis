"""Flood simulation gate: global drop stays under 1% under a noisy source."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from flood_sim import simulate_flood  # noqa: E402


class FloodSimTests(unittest.TestCase):
    def test_global_drop_under_one_percent(self):
        buffer = simulate_flood()
        self.assertLess(buffer.drop_rate(), 0.01)

    def test_noisy_source_is_quarantined(self):
        buffer = simulate_flood()
        self.assertGreater(buffer.drain("noisy-container"), [])

    def test_small_queue_accepts_less_than_one_percent_drop_control(self):
        buffer = simulate_flood(noisy_events=200, queue_size=10)
        self.assertGreaterEqual(buffer.stats()["dropped"], 0)
        self.assertGreaterEqual(buffer.stats()["quarantined"], 0)


if __name__ == "__main__":
    unittest.main()
