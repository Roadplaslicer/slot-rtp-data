#!/usr/bin/env python3
"""Show why 100 spins do not land on a theoretical RTP.

Toy model, not a commercial slot and not a stake plan.
Each spin stakes 10 tenths (1 credit).
A hit (exactly 1 in 5) returns 48 tenths, which is 4.8 credits, stake included.
Otherwise the spin returns 0.
Theoretical RTP = 48 / 50 = 96%. House edge per credit staked = 4%.

One extra hit in a 100-spin session moves the sample by 4.8 points,
so the sample prints 96.00% only when the hit count is exactly 20.

The double-after-loss block uses the same hit chance.
It is a measurement of the edge, not a way to play.
It cannot turn a 96% return into a gain.
"""

from __future__ import annotations

import random
from fractions import Fraction

SEED = 20261207
HIT_DEN = 5
STAKE = 10
PAY = 48
SESSIONS = 10_000
MARTINGALE_SESSIONS = 100_000
SPINS = 100
LONG_SPINS = 1_000_000
START = 1_000  # tenths = 100 credits
BASE = 10


def hit(rng: random.Random) -> bool:
    return rng.randrange(HIT_DEN) == 0


def spin_return(rng: random.Random, stake: int) -> int:
    if hit(rng):
        return PAY * stake // STAKE
    return 0


def percent(returned: int, staked: int) -> str:
    if staked <= 0:
        raise SystemExit("no stakes")
    hundredths = (returned * 10_000 + staked // 2) // staked
    return f"{hundredths // 100}.{hundredths % 100:02d}%"


def credits(tenths: int) -> str:
    sign = "-" if tenths < 0 else ""
    tenths = abs(tenths)
    return f"{sign}{tenths // 10}.{tenths % 10:01d}"


def rounded_div(total: int, divisor: int) -> int:
    if total >= 0:
        return (total + divisor // 2) // divisor
    return -((-total + divisor // 2) // divisor)


def nearest_rank(sorted_values: list[int], numer: int, denom: int) -> int:
    """Nearest rank on a sorted list. numer/denom is the percentile, e.g. 5/100."""
    index = (numer * len(sorted_values) + denom - 1) // denom - 1
    return sorted_values[index]


def theoretical() -> None:
    rtp = Fraction(PAY, STAKE * HIT_DEN)
    if rtp >= 1:
        raise SystemExit("toy RTP must stay below 1")
    edge = 1 - rtp
    pay = Fraction(PAY, STAKE)
    chance = Fraction(1, HIT_DEN)
    mean = chance * pay
    var = chance * pay * pay - mean * mean
    print(f"theoretical_rtp {float(rtp) * 100:.2f}%")
    print(f"house_edge {float(edge) * 100:.2f}")
    print(f"pay_credits {float(pay):.1f} hit_chance 1/{HIT_DEN}")
    print(f"step_per_hit_in_{SPINS}_spins_points {float(pay):.1f}")
    for spins in (SPINS, LONG_SPINS):
        sd_mean = (var / spins) ** Fraction(1, 2)
        print(f"sd_of_{spins}_spin_mean_points {float(sd_mean * 100):.2f}")


def flat_block(rng: random.Random) -> None:
    ratios: list[int] = []
    exact = under = over = 0
    returned_all = 0
    staked_all = 0
    example_hits = 0
    for session in range(SESSIONS):
        returned = 0
        hits = 0
        for _ in range(SPINS):
            got = spin_return(rng, STAKE)
            returned += got
            if got:
                hits += 1
        staked = SPINS * STAKE
        returned_all += returned
        staked_all += staked
        ratios.append(returned)
        if hits == 20:
            exact += 1
        elif hits < 20:
            under += 1
        else:
            over += 1
        if session == 0:
            example_hits = hits
            print(
                f"example_session hits {hits} "
                f"sample_rtp {percent(returned, staked)}"
            )
    ratios.sort()
    print(f"flat_sessions {SESSIONS} spins {SPINS}")
    print(f"pooled_rtp {percent(returned_all, staked_all)}")
    print(f"min {percent(ratios[0], SPINS * STAKE)}")
    print(f"p05 {percent(nearest_rank(ratios, 5, 100), SPINS * STAKE)}")
    print(f"p50 {percent(nearest_rank(ratios, 50, 100), SPINS * STAKE)}")
    print(f"p95 {percent(nearest_rank(ratios, 95, 100), SPINS * STAKE)}")
    print(f"max {percent(ratios[-1], SPINS * STAKE)}")
    print(f"exact_96 {exact}")
    print(f"below_96 {under}")
    print(f"above_96 {over}")
    print(f"example_hits {example_hits}")


def long_block(rng: random.Random) -> None:
    returned = 0
    hits = 0
    for _ in range(LONG_SPINS):
        got = spin_return(rng, STAKE)
        returned += got
        if got:
            hits += 1
    print(
        f"long_spins {LONG_SPINS} hits {hits} "
        f"sample_rtp {percent(returned, LONG_SPINS * STAKE)}"
    )


def martingale_block(rng: random.Random) -> None:
    stopped = 0
    wins = 0
    bets = 0
    end_sum = 0
    staked_sum = 0
    returned_sum = 0
    for _ in range(MARTINGALE_SESSIONS):
        bank = START
        stake = BASE
        staked = 0
        returned = 0
        early = False
        for _spin in range(SPINS):
            if stake > bank:
                early = True
                break
            bank -= stake
            staked += stake
            bets += 1
            got = spin_return(rng, stake)
            if got:
                wins += 1
            returned += got
            bank += got
            stake = BASE if got else stake * 2
        if early:
            stopped += 1
        end_sum += bank
        staked_sum += staked
        returned_sum += returned
    profit = end_sum - MARTINGALE_SESSIONS * START
    mean_staked = rounded_div(staked_sum, MARTINGALE_SESSIONS)
    edge_on_stake = rounded_div(staked_sum, MARTINGALE_SESSIONS * 25)
    print(
        f"martingale_sessions {MARTINGALE_SESSIONS} "
        "start_credits 100 base_credits 1"
    )
    print(f"placed_spin_hit_rate {percent(wins, bets)}")
    print(f"stopped_before_{SPINS}_spins {stopped}")
    print(f"pooled_rtp {percent(returned_sum, staked_sum)}")
    print(f"mean_end_credits {credits(rounded_div(end_sum, MARTINGALE_SESSIONS))}")
    print(f"mean_staked_credits {credits(mean_staked)}")
    print(f"mean_profit_credits {credits(rounded_div(profit, MARTINGALE_SESSIONS))}")
    print(f"four_percent_of_mean_stake {credits(edge_on_stake)}")


def main() -> None:
    print(f"seed {SEED}")
    theoretical()
    flat_block(random.Random(SEED))
    print(f"long_seed {SEED + 1}")
    long_block(random.Random(SEED + 1))
    print(f"martingale_seed {SEED + 2}")
    martingale_block(random.Random(SEED + 2))


if __name__ == "__main__":
    main()
