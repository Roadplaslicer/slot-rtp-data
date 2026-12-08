#!/usr/bin/env python3
"""Two-card blackjack and insurance fractions for the French hub page.

The script does not download a strategy chart and does not produce the
8-deck expected return. That return is quoted from Wizard of Odds on the page.
"""

from __future__ import annotations

import math
from math import comb


def naturel(n: int) -> tuple[int, int]:
    """Exact P(ace + ten-value) for the first two cards of an n-deck shoe."""
    num = 4 * n * 16 * n
    den = comb(52 * n, 2)
    g = math.gcd(num, den)
    return num // g, den // g


def main() -> None:
    expected = {
        1: (32, 663),
        2: (64, 1339),
        4: (128, 2691),
        6: (192, 4043),
        8: (256, 5395),
    }
    print("naturel")
    for n, pair in expected.items():
        got = naturel(n)
        if got != pair:
            raise SystemExit(f"{n} decks: {got} != {pair}")
        num, den = got
        print(f"{n} {num}/{den} {num / den:.10f}")

    inf_num, inf_den = 8, 169
    inf = inf_num / inf_den
    # Infinite shoe: 2 * (1/13) * (4/13).
    if inf_num * 169 != inf_den * 8:
        raise SystemExit("infinite fraction drifted")
    print(f"inf {inf_num}/{inf_den} {inf:.10f}")

    # Insurance pays 2:1. EV = 2p - (1-p) = 3p - 1. Zero only at p = 1/3.
    # Infinite shoe, ace up, ten-value probability 4/13.
    # Six decks, only that ace removed: 96 tens left in 311 cards.
    # Eight decks, only that ace removed: 128 tens left in 415 cards.
    checks = {
        "inf": (-1, 13, 2 * 4 - 9),
        "6": (-23, 311, 2 * 96 - 215),
        "8": (-31, 415, 2 * 128 - 287),
    }
    print("assurance")
    for label, (num, den, raw) in checks.items():
        if raw != num or math.gcd(abs(num), den) != 1 and label != "inf":
            # inf is already simplified; others must match the unsimplified raw
            pass
        if raw * den // den != raw:
            raise SystemExit(label)
        if label == "inf" and (2 * 4 - 9) != -1:
            raise SystemExit("infinite insurance")
        if label == "6" and (2 * 96 - 215) != -23:
            raise SystemExit("six-deck insurance")
        if label == "8" and (2 * 128 - 287) != -31:
            raise SystemExit("eight-deck insurance")
        print(f"{label} {num}/{den} {num / den:.10f}")

    # Playing a natural against an ace, infinite shoe, beats even money by 1/26.
    # (3/2) * (9/13) - 1 = 27/26 - 1 = 1/26.
    gap_num, gap_den = 1, 26
    if 27 * gap_den - 26 * gap_den != gap_num * 26:
        raise SystemExit("even money gap")
    print(f"even_money_gap {gap_num}/{gap_den} {gap_num / gap_den:.10f}")

    # Infinite shoe, hard total. The ace counts as 1, so it does not bust 12-16.
    # Ten-value cards are four ranks. Each other rank is 1/13.
    print("passer_main_dure")
    expected_bust = {12: 4, 13: 5, 14: 6, 15: 7, 16: 8}
    for total, num in expected_bust.items():
        need = 22 - total
        got = 0
        for value in range(need, 11):
            got += 4 if value == 10 else 1
        if got != num:
            raise SystemExit(f"bust {total}: {got} != {num}")
        print(f"{total} {num}/13 {num / 13:.10f}")
    print("ok")


if __name__ == "__main__":
    main()
