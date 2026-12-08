#!/usr/bin/env python3
"""Roulette wheel model and a seeded series. No money, no network.

Payouts follow the table on the English Wikipedia page "Roulette"
as read on 7 December 2026: a winning set of k pockets pays 36/k - 1
to 1 on a single-zero or double-zero wheel, except the American
five-number bet (0, 00, 1, 2, 3), which pays 6 to 1.

The draw is an exact uniform pocket. The LCG step is
state = (1664525 * state + 1013904223) mod 2**32.
A candidate is rejected when it is >= floor(2**32 / n) * n,
so the pocket is state % n with no modulo bias.
"""

from fractions import Fraction


RED = frozenset(
    {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}
)
BLACK = frozenset(
    {2, 4, 6, 8, 10, 11, 13, 15, 17, 20, 22, 24, 26, 28, 29, 31, 33, 35}
)
COLUMNS = (
    frozenset({1, 4, 7, 10, 13, 16, 19, 22, 25, 28, 31, 34}),
    frozenset({2, 5, 8, 11, 14, 17, 20, 23, 26, 29, 32, 35}),
    frozenset({3, 6, 9, 12, 15, 18, 21, 24, 27, 30, 33, 36}),
)


def lcg(state):
    return (1664525 * state + 1013904223) & 0xFFFFFFFF


def draw(state, n):
    limit = (2**32 // n) * n
    while True:
        state = lcg(state)
        if state < limit:
            return state, state % n


def pocket_label(index, n):
    if n == 38 and index == 37:
        return "00"
    return str(index)


def profit_unit(index, n, winners, payout_net, partage):
    """Profit on a 1-unit stake. Zero on a 1:1 partage bet loses 1/2."""
    if index in winners:
        return Fraction(payout_net)
    if partage and payout_net == 1 and (index == 0 or (n == 38 and index == 37)):
        return Fraction(-1, 2)
    return Fraction(-1)


def expected_unit(n, winners, payout_net, partage):
    total = Fraction(0)
    for index in range(n):
        total += profit_unit(index, n, winners, payout_net, partage)
    return total / n


def series(seed, n, spins, winners, payout_net, partage, stake=1):
    state = seed
    profit = Fraction(0)
    hits = 0
    zeros = 0
    for _ in range(spins):
        state, index = draw(state, n)
        step = profit_unit(index, n, winners, payout_net, partage)
        if step > 0:
            hits += 1
        if index == 0 or (n == 38 and index == 37):
            zeros += 1
        profit += stake * step
    return {
        "profit": profit,
        "hits": hits,
        "zeros": zeros,
        "staked": stake * spins,
    }


def color_counts(seed, n, spins):
    state = seed
    red = black = green = 0
    for _ in range(spins):
        state, index = draw(state, n)
        if index in RED:
            red += 1
        elif index in BLACK:
            black += 1
        else:
            green += 1
    return red, black, green


def first_pockets(seed, n, count):
    state = seed
    out = []
    for _ in range(count):
        state, index = draw(state, n)
        out.append(pocket_label(index, n))
    return out


def pockets(state, n, spins):
    drawn = []
    for _ in range(spins):
        state, index = draw(state, n)
        drawn.append(index)
    return state, drawn


def apply_flat(drawn, bankroll):
    staked = 0
    placed = 0
    for index in drawn:
        if bankroll < 1:
            break
        staked += 1
        placed += 1
        bankroll += 1 if index in RED else -1
    return bankroll, staked, placed


def apply_capped_double(drawn, bankroll, cap):
    bet = 1
    staked = 0
    placed = 0
    for index in drawn:
        if bankroll < bet:
            break
        staked += bet
        placed += 1
        if index in RED:
            bankroll += bet
            bet = 1
        else:
            bankroll -= bet
            bet = min(cap, bet * 2)
    return bankroll, staked, placed


def many(seed, paths, spins, bankroll, cap):
    """One continuing stream. Path i and the flat rule see the same pockets."""
    state = seed
    flat_profit = 0
    flat_staked = 0
    flat_down = 0
    dbl_profit = 0
    dbl_staked = 0
    dbl_short = 0
    for _ in range(paths):
        state, drawn = pockets(state, 37, spins)
        end_f, st_f, _ = apply_flat(drawn, bankroll)
        end_d, st_d, placed = apply_capped_double(drawn, bankroll, cap)
        flat_profit += end_f - bankroll
        flat_staked += st_f
        if end_f < bankroll:
            flat_down += 1
        dbl_profit += end_d - bankroll
        dbl_staked += st_d
        if placed < spins:
            dbl_short += 1
    return {
        "flat_profit": flat_profit,
        "flat_staked": flat_staked,
        "flat_down": flat_down,
        "double_profit": dbl_profit,
        "double_staked": dbl_staked,
        "double_short": dbl_short,
    }


def pct(fr):
    """Percent rounded half up to 2 decimal places, Polish comma."""
    scaled = Fraction(fr) * 10000
    # half up on a positive number
    whole = scaled.numerator // scaled.denominator
    rem = scaled.numerator % scaled.denominator
    if rem * 2 >= scaled.denominator:
        whole += 1
    return f"{whole // 100},{whole % 100:02d}"


def main():
    assert RED.isdisjoint(BLACK)
    assert len(RED) == 18 and len(BLACK) == 18
    assert 0 not in RED and 0 not in BLACK

    euro_even = expected_unit(37, RED, 1, False)
    amer_even = expected_unit(38, RED, 1, False)
    partage = expected_unit(37, RED, 1, True)
    straight = expected_unit(37, frozenset({17}), 35, False)
    dozen = expected_unit(37, frozenset(range(1, 13)), 2, False)
    basket = expected_unit(38, frozenset({0, 37, 1, 2, 3}), 6, False)
    split = expected_unit(38, frozenset({0, 37}), 17, False)

    assert euro_even == Fraction(-1, 37)
    assert amer_even == Fraction(-1, 19)
    assert partage == Fraction(-1, 74)
    assert straight == Fraction(-1, 37)
    assert dozen == Fraction(-1, 37)
    assert basket == Fraction(-3, 38)
    assert split == Fraction(-1, 19)

    seed = 20261207
    euro = series(seed, 37, 10000, RED, 1, False)
    amer = series(seed, 38, 10000, RED, 1, False)
    part = series(seed, 37, 10000, RED, 1, True)
    euro_colors = color_counts(seed, 37, 10000)
    short = series(seed, 37, 37, RED, 1, False)
    short_colors = color_counts(seed, 37, 37)
    paths = many(seed, 2000, 100, 100, 32)

    print(f"first20_eu {' '.join(first_pockets(seed, 37, 20))}")
    print(f"first20_us {' '.join(first_pockets(seed, 38, 20))}")
    print(
        "euro_red",
        euro["hits"],
        euro_colors[0],
        euro_colors[1],
        euro_colors[2],
        euro["profit"],
        euro["staked"],
    )
    print(
        "amer_red",
        amer["hits"],
        amer["zeros"],
        amer["profit"],
        amer["staked"],
    )
    print("part_red", part["hits"], part["zeros"], part["profit"], part["staked"])
    print("short37", short["hits"], short_colors, short["profit"])
    print(
        "paths",
        paths["flat_profit"],
        paths["flat_staked"],
        paths["flat_down"],
        paths["double_profit"],
        paths["double_staked"],
        paths["double_short"],
    )
    print("pct_edge_eu", pct(Fraction(1, 37)))
    print("pct_edge_us", pct(Fraction(1, 19)))
    print("pct_edge_part", pct(Fraction(1, 74)))
    print("pct_edge_basket", pct(Fraction(3, 38)))
    print("pct_rtp_eu", pct(Fraction(36, 37)))
    print("pct_rtp_us", pct(Fraction(18, 19)))
    print("pct_rtp_part", pct(Fraction(73, 74)))
    print("pct_rtp_basket", pct(Fraction(35, 38)))
    mean_flat = Fraction(paths["flat_profit"], 2000)
    mean_dbl = Fraction(paths["double_profit"], 2000)
    print("mean_flat", mean_flat)
    print("theory_flat_mean", Fraction(-100, 37))
    print("mean_double", mean_dbl)
    print("mean_double_staked", Fraction(paths["double_staked"], 2000))
    print("theory_double_mean", Fraction(-paths["double_staked"], 37 * 2000))


if __name__ == "__main__":
    main()
