#!/usr/bin/env python3
"""Kelly fraction for one binary bet, and the zero stake when the edge is not positive.

A binary bet pays net odds b (profit per 1 unit staked) with probability p
and otherwise loses the stake. q = 1 - p.

    f* = (b*p - q) / b = p - q/b

Decimal odds k = b + 1, so the same fraction is (p*k - 1) / (k - 1).
The edge per unit staked is b*p - q. If that edge is not positive, this
script's stake is 0. It does not size a slot spin: a slot is not this bet.

The objective being maximised is the expected log growth
G(f) = p*ln(1 + b*f) + q*ln(1 - f), the criterion in Kelly (1956).
The closed form is the critical point of that G for this binary bet.
"""

from __future__ import annotations

import math
from fractions import Fraction

# Illustration only: a typed probability, not a casino game.
P55 = Fraction(55, 100)
P45 = Fraction(45, 100)
P60 = Fraction(60, 100)
# Defined wheel: 37 equally likely pockets, 18 of them win, even money.
WHEEL_P = Fraction(18, 37)


def binary_kelly(p: Fraction, b: Fraction) -> tuple[Fraction, Fraction, Fraction]:
    """Return (q, edge per unit, f*)."""
    if not (0 < p < 1):
        raise ValueError("p must sit strictly between 0 and 1")
    if b <= 0:
        raise ValueError("net odds b must be positive")
    q = 1 - p
    edge = b * p - q
    return q, edge, edge / b


def growth(p: Fraction, b: Fraction, f: Fraction) -> float:
    """Expected change in ln(wealth) for one bet. Stake fraction f in (0, 1)."""
    if not (0 <= f < 1):
        raise ValueError("f must sit in [0, 1)")
    if f == 0:
        return 0.0
    pf = float(p)
    bf = float(b)
    ff = float(f)
    return pf * math.log(1 + bf * ff) + (1 - pf) * math.log(1 - ff)


def pct(x: Fraction) -> str:
    """Percent with up to 4 decimal places, trailing zeros removed."""
    points = (x * 100).limit_denominator()
    text = f"{float(points):.4f}".rstrip("0").rstrip(".")
    return text + "%"


def show(name: str, p: Fraction, b: Fraction) -> Fraction:
    q, edge, f_star = binary_kelly(p, b)
    k = b + 1
    implied = 1 / k
    stake = f_star if f_star > 0 else Fraction(0)
    # Decimal-odds form must match.
    alt = (p * k - 1) / (k - 1)
    if alt != f_star:
        raise SystemExit(f"{name}: decimal-odds form disagrees")
    print(f"{name}")
    print(f"  p={p}  q={q}  b={b}  decimal={k}  implied={implied}")
    print(f"  edge={edge} ({pct(edge)} of stake)")
    print(f"  f*={f_star} ({pct(f_star)})")
    print(f"  stake_fraction={stake} ({pct(stake)})")
    return f_star


def main() -> None:
    print("binary Kelly — exact fractions")
    f55 = show("even_55", P55, Fraction(1))
    show("longshot_45_at_3", P45, Fraction(2))  # decimal odds 3
    show("even_45", P45, Fraction(1))
    show("short_60_at_1_5", P60, Fraction(1, 2))  # decimal odds 1.5
    f_wheel = show("wheel_18_of_37", WHEEL_P, Fraction(1))

    if f55 != Fraction(1, 10):
        raise SystemExit("55% even money should be 1/10")
    if f_wheel != Fraction(-1, 37):
        raise SystemExit("18/37 even money should be -1/37")

    print("growth even_55")
    print("  G is the expected change in ln(wealth) per bet, in nats")
    print("  arithmetic factor is E[wealth after]/wealth before = 1 + f*edge")
    _, edge55, _ = binary_kelly(P55, Fraction(1))
    for label, f in (
        ("zero", Fraction(0)),
        ("quarter", f55 / 4),
        ("half", f55 / 2),
        ("full", f55),
        ("double", f55 * 2),
    ):
        g = growth(P55, Fraction(1), f)
        factor = 1 + f * edge55
        print(f"  {label} f={f} G={g:.10f} arithmetic={factor}")

    g_half = growth(P55, Fraction(1), f55 / 2)
    g_full = growth(P55, Fraction(1), f55)
    g_double = growth(P55, Fraction(1), f55 * 2)
    print(f"  half_over_full={g_half / g_full:.10f}")
    if not (g_full > g_half > 0 > g_double):
        raise SystemExit("expected full > half > 0 > double on even_55")

    print("growth wheel_18_of_37, any positive f loses on both measures")
    _, edge_wheel, _ = binary_kelly(WHEEL_P, Fraction(1))
    for f in (Fraction(1, 37), Fraction(1, 20), Fraction(1, 10)):
        g = growth(WHEEL_P, Fraction(1), f)
        factor = 1 + f * edge_wheel
        print(f"  f={f} G={g:.10f} arithmetic={factor}")
        if g >= 0 or factor >= 1:
            raise SystemExit("wheel growth should be negative")

    # Derivative of G at f=0 equals the edge. Negative edge => do not bet.
    _, edge, _ = binary_kelly(WHEEL_P, Fraction(1))
    if edge != Fraction(-1, 37):
        raise SystemExit("wheel edge should be -1/37")
    print("checks ok")


if __name__ == "__main__":
    main()
