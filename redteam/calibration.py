"""Synthetic two-sided calibration study for deception tripwires.

This is a *model* study, not deployment evidence. It compares a per-session
canary detector with a cumulative cross-session detector under split-conformal
thresholds at a target false-positive rate. No network, containers or real
canaries are involved.
"""

from __future__ import annotations

import argparse
import json
import math
import random
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class CalibrationResult:
    alpha_target: float
    sessions: int
    attack_delta: float
    trials: int
    threshold_per_session: float
    threshold_cumulative: float
    fp_per_session: float
    fp_cumulative: float
    recall_per_session: float
    recall_cumulative: float


def conformal_threshold(scores: list[float], alpha: float) -> float:
    """Split-conformal threshold: (n+1)(1-alpha) order statistic."""
    if not 0 < alpha < 1:
        raise ValueError("alpha must be between 0 and 1")
    if not scores:
        raise ValueError("scores must not be empty")
    ordered = sorted(scores)
    rank = math.ceil((len(ordered) + 1) * (1 - alpha))
    return ordered[min(rank, len(ordered)) - 1]


def study(
    *,
    alpha: float = 0.01,
    sessions: int = 3,
    attack_delta: float = 1.5,
    trials: int = 5000,
    seed: int = 7,
) -> CalibrationResult:
    if sessions < 1 or trials < 1:
        raise ValueError("sessions and trials must be positive")

    rng = random.Random(seed)
    calib_single = [rng.gauss(0.0, 1.0) for _ in range(trials)]
    calib_cumulative = [
        sum(rng.gauss(0.0, 1.0) for _ in range(sessions)) for _ in range(trials)
    ]
    t_single = conformal_threshold(calib_single, alpha)
    t_cumulative = conformal_threshold(calib_cumulative, alpha)

    held_single = [rng.gauss(0.0, 1.0) for _ in range(trials)]
    held_cumulative = [
        sum(rng.gauss(0.0, 1.0) for _ in range(sessions)) for _ in range(trials)
    ]
    fp_single = sum(value > t_single for value in held_single) / trials
    fp_cumulative = sum(value > t_cumulative for value in held_cumulative) / trials

    detected_single = 0
    detected_cumulative = 0
    for _ in range(trials):
        attack = [attack_delta + rng.gauss(0.0, 1.0) for _ in range(sessions)]
        if any(value > t_single for value in attack):
            detected_single += 1
        if sum(attack) > t_cumulative:
            detected_cumulative += 1

    return CalibrationResult(
        alpha_target=alpha,
        sessions=sessions,
        attack_delta=attack_delta,
        trials=trials,
        threshold_per_session=t_single,
        threshold_cumulative=t_cumulative,
        fp_per_session=fp_single,
        fp_cumulative=fp_cumulative,
        recall_per_session=detected_single / trials,
        recall_cumulative=detected_cumulative / trials,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Qat-Aegis synthetic calibration study")
    parser.add_argument("--alpha", type=float, default=0.01)
    parser.add_argument("--sessions", type=int, default=3)
    parser.add_argument("--delta", type=float, default=1.5)
    parser.add_argument("--trials", type=int, default=5000)
    args = parser.parse_args()
    result = study(
        alpha=args.alpha,
        sessions=args.sessions,
        attack_delta=args.delta,
        trials=args.trials,
    )
    print(json.dumps(asdict(result), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
