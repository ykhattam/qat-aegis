"""Deterministic log-flood simulator for the telemetry overflow gate."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "telemetry"))

from overflow import QuarantineBuffer  # noqa: E402


def simulate_flood(
    noisy_events: int = 2000,
    normal_sources: int = 9,
    events_per_source: int = 10,
    rate_per_sec: float = 100.0,
    queue_size: int = 5000,
) -> QuarantineBuffer:
    clock = [0.0]
    buffer = QuarantineBuffer(
        rate_per_sec=rate_per_sec, queue_size=queue_size, now=lambda: clock[0]
    )
    for index in range(noisy_events):
        clock[0] += 0.001
        buffer.ingest("noisy-container", f"flood-{index}")
    for source in range(normal_sources):
        for index in range(events_per_source):
            clock[0] += 0.1
            buffer.ingest(f"normal-{source}", f"event-{index}")
    return buffer


def main() -> int:
    parser = argparse.ArgumentParser(description="Qat-Aegis telemetry flood simulation")
    parser.add_argument("--noisy-events", type=int, default=2000)
    parser.add_argument("--rate", type=float, default=100.0)
    parser.add_argument("--queue-size", type=int, default=5000)
    args = parser.parse_args()

    buffer = simulate_flood(
        noisy_events=args.noisy_events,
        rate_per_sec=args.rate,
        queue_size=args.queue_size,
    )
    stats = buffer.stats()
    for key, value in stats.items():
        print(f"{key}: {value}")
    print("GATE: PASS" if stats["drop_rate"] < 0.01 else "GATE: FAIL")
    return 0 if stats["drop_rate"] < 0.01 else 1


if __name__ == "__main__":
    raise SystemExit(main())
