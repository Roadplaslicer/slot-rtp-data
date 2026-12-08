#!/usr/bin/env python3
"""Show that one RTP can hide three very different win distributions.

Toy models, not commercial slots and not a stake plan.
Each spin stakes 10 tenths (1 credit).
Every model returns 9.6 tenths on average, which is 96.00%.
House edge per credit staked = 4%.

Low: 12/25 of spins return 20 tenths (2 credits). The rest return 0.
High: 1/25 of spins return 240 tenths (24 credits). The rest return 0.
Dense: 20/25 return 8 tenths (0.8 credits, under the stake),
        1/25 return 80 tenths (8 credits), and 4/25 return 0.
A prize under the stake still counts as a hit.

Changing the stake is not simulated. The percentages are per credit.
A larger stake scales credits. It does not move the 96% or the shape.
"""

from __future__ import annotations

import math
import random
from fractions import Fraction

SESSIONS = 10_000
SPINS = 100
STAKE = 10
SEEDS = {"low": 20261207, "high": 20261208, "dense": 20261209}


def percent(returned: int, staked: int) -> str:
    if staked <= 0:
        raise SystemExit("no stakes")
    hundredths = (returned * 10_000 + staked // 2) // staked
    return f"{hundredths // 100}.{hundredths % 100:02d}%"


def credits(tenths: int) -> str:
    sign = "-" if tenths < 0 else ""
    tenths = abs(tenths)
    return f"{sign}{tenths // 10}.{tenths % 10:01d}"


def nearest_rank(sorted_values: list[int], numer: int, denom: int) -> int:
    index = (numer * len(sorted_values) + denom - 1) // denom - 1
    return sorted_values[index]


def spin_low(rng: random.Random) -> int:
    return 20 if rng.randrange(25) < 12 else 0


def spin_high(rng: random.Random) -> int:
    return 240 if rng.randrange(25) == 0 else 0


def spin_dense(rng: random.Random) -> int:
    roll = rng.randrange(25)
    if roll < 20:
        return 8
    if roll == 20:
        return 80
    return 0


MODELS = {
    "low": spin_low,
    "high": spin_high,
    "dense": spin_dense,
}

# (probability, return in tenths) for the theoretical block.
OUTCOMES = {
    "low": ((Fraction(12, 25), 20), (Fraction(13, 25), 0)),
    "high": ((Fraction(1, 25), 240), (Fraction(24, 25), 0)),
    "dense": (
        (Fraction(20, 25), 8),
        (Fraction(1, 25), 80),
        (Fraction(4, 25), 0),
    ),
}


def theoretical(name: str) -> None:
    mean = Fraction(0)
    second = Fraction(0)
    hit = Fraction(0)
    under = Fraction(0)
    for prob, pay in OUTCOMES[name]:
        mean += prob * pay
        second += prob * pay * pay
        if pay > 0:
            hit += prob
        if 0 < pay < STAKE:
            under += prob
    if mean / STAKE != Fraction(96, 100):
        raise SystemExit(f"{name} RTP is not 96%")
    var = second - mean * mean
    sd = math.sqrt(float(var))
    sd_points = sd / STAKE * 100 / math.sqrt(SPINS)
    print(f"model {name}")
    print(f"theoretical_rtp {float(mean / STAKE) * 100:.2f}%")
    print(f"hit_frequency {float(hit) * 100:.2f}%")
    print(f"hits_under_stake {float(under) * 100:.2f}%")
    print(f"sd_one_spin_tenths {sd:.4f}")
    print(f"sd_of_{SPINS}_spin_mean_points {sd_points:.2f}")


def bucket(returned: int, staked: int) -> str:
    if returned == 0:
        return "rtp_0"
    ratio = returned / staked
    if ratio < 0.50:
        return "rtp_under_50"
    if ratio < 0.80:
        return "rtp_50_to_80"
    if ratio < 0.96:
        return "rtp_80_to_96"
    if ratio < 1:
        return "rtp_96_to_100"
    if ratio < 1.20:
        return "rtp_100_to_120"
    return "rtp_120_plus"


def run_model(name: str) -> None:
    theoretical(name)
    rng = random.Random(SEEDS[name])
    spin = MODELS[name]
    totals: list[int] = []
    counts = {
        "rtp_0": 0,
        "rtp_under_50": 0,
        "rtp_50_to_80": 0,
        "rtp_80_to_96": 0,
        "rtp_96_to_100": 0,
        "rtp_100_to_120": 0,
        "rtp_120_plus": 0,
    }
    returned_all = 0
    hits = 0
    under_hits = 0
    zero_sessions = 0
    ahead = 0
    even = 0
    down = 0
    spins_all = SESSIONS * SPINS
    staked_session = SPINS * STAKE
    for _ in range(SESSIONS):
        returned = 0
        session_hits = 0
        for _spin in range(SPINS):
            got = spin(rng)
            returned += got
            if got:
                hits += 1
                session_hits += 1
            if 0 < got < STAKE:
                under_hits += 1
        if session_hits == 0:
            zero_sessions += 1
        if returned > staked_session:
            ahead += 1
        elif returned == staked_session:
            even += 1
        else:
            down += 1
        returned_all += returned
        totals.append(returned)
        counts[bucket(returned, staked_session)] += 1
    totals.sort()
    print(f"seed {SEEDS[name]}")
    print(f"sessions {SESSIONS} spins {SPINS}")
    print(f"pooled_rtp {percent(returned_all, spins_all * STAKE)}")
    print(f"spin_hit_rate {percent(hits, spins_all)}")
    print(f"spins_under_stake {under_hits}")
    print(f"zero_hit_sessions {zero_sessions}")
    print(f"ahead {ahead}")
    print(f"even {even}")
    print(f"down {down}")
    print(f"min {percent(totals[0], staked_session)}")
    print(f"p05 {percent(nearest_rank(totals, 5, 100), staked_session)}")
    print(f"p50 {percent(nearest_rank(totals, 50, 100), staked_session)}")
    print(f"p95 {percent(nearest_rank(totals, 95, 100), staked_session)}")
    print(f"max {percent(totals[-1], staked_session)}")
    for key in (
        "rtp_0",
        "rtp_under_50",
        "rtp_50_to_80",
        "rtp_80_to_96",
        "rtp_96_to_100",
        "rtp_100_to_120",
        "rtp_120_plus",
    ):
        print(f"{key} {counts[key]}")
    print()


def main() -> None:
    for name in ("low", "high", "dense"):
        run_model(name)


if __name__ == "__main__":
    main()
