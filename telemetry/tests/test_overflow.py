"""Per-source quarantine buffer tests."""

from __future__ import annotations

import sys
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from overflow import QuarantineBuffer  # noqa: E402


class OverflowTests(unittest.TestCase):
    def test_noisy_source_does_not_starve_others(self):
        clock = [0.0]
        buffer = QuarantineBuffer(rate_per_sec=100, queue_size=5000, now=lambda: clock[0])
        for index in range(2000):
            clock[0] += 0.001
            buffer.ingest("noisy", index)
        for source in range(9):
            for index in range(10):
                clock[0] += 0.1
                buffer.ingest(f"normal-{source}", index)
        for source in range(9):
            self.assertEqual(buffer.drain(f"normal-{source}"), [])
        self.assertLess(buffer.drop_rate(), 0.01)

    def test_full_queue_discards_oldest(self):
        clock = [0.0]
        buffer = QuarantineBuffer(rate_per_sec=1, queue_size=2, now=lambda: clock[0])
        for index in range(5):
            buffer.ingest("noisy", index)
        self.assertEqual(buffer.dropped, 2)
        self.assertEqual(buffer.drain("noisy"), [3, 4])

    def test_drain_clears_queue(self):
        clock = [0.0]
        buffer = QuarantineBuffer(rate_per_sec=1, queue_size=5, now=lambda: clock[0])
        for index in range(3):
            buffer.ingest("noisy", index)
        self.assertEqual(len(buffer.drain("noisy")), 2)
        self.assertEqual(buffer.drain("noisy"), [])

    def test_stats_are_consistent(self):
        clock = [0.0]
        buffer = QuarantineBuffer(rate_per_sec=1, queue_size=2, now=lambda: clock[0])
        for index in range(4):
            buffer.ingest("noisy", index)
        stats = buffer.stats()
        self.assertEqual(stats["total"], 4)
        self.assertEqual(stats["accepted"] + stats["quarantined"], 4)
        self.assertLessEqual(stats["drop_rate"], 1.0)

    def test_vector_template_parses_and_has_required_parts(self):
        config = tomllib.loads((ROOT / "vector.toml.example").read_text())
        throttle = config["transforms"]["per_source_limit"]
        self.assertEqual(throttle["type"], "throttle")
        self.assertEqual(throttle["key_field"], "{{ source_ip }}")
        self.assertEqual(config["sinks"]["archive"]["buffer"]["type"], "disk")


if __name__ == "__main__":
    unittest.main()
