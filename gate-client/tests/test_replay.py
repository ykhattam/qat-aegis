"""Single-use cache tests."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from replay import ReplayCache  # noqa: E402


class ReplayCacheTests(unittest.TestCase):
    def test_first_use_true_second_false(self):
        cache = ReplayCache(now=lambda: 100.0)
        self.assertTrue(cache.consume("req-1"))
        self.assertFalse(cache.consume("req-1"))

    def test_different_keys_are_independent(self):
        cache = ReplayCache(now=lambda: 100.0)
        self.assertTrue(cache.consume("req-1"))
        self.assertTrue(cache.consume("req-2"))

    def test_expired_key_can_be_reused(self):
        clock = [100.0]
        cache = ReplayCache(ttl_seconds=10, now=lambda: clock[0])
        self.assertTrue(cache.consume("req-1"))
        clock[0] = 111.0
        self.assertTrue(cache.consume("req-1"))

    def test_bounded_entries_evict_oldest(self):
        cache = ReplayCache(max_entries=2, now=lambda: 100.0)
        for key in ("a", "b", "c"):
            cache.consume(key)
        self.assertEqual(len(cache), 2)
        self.assertTrue(cache.consume("a"))

    def test_invalid_configuration_rejected(self):
        with self.assertRaises(ValueError):
            ReplayCache(ttl_seconds=0)
        with self.assertRaises(ValueError):
            ReplayCache(max_entries=0)


if __name__ == "__main__":
    unittest.main()
