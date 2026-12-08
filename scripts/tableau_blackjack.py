#!/usr/bin/env python3
"""Infinite-shoe basic strategy for European blackjack with no hole card.

The dealer takes the second card after the player acts. If that card makes a
dealer blackjack, every unit already staked on the hand is lost, including
doubles and splits. A player natural still pushes against a dealer natural
and pays 3:2 otherwise. Insurance is not taken.

Cells are computed here. The UK-21 ENHC chart (6 decks, S17, double any two
cards, DAS, resplit aces) is the check, not the source of the cells.
"""

from __future__ import annotations

import sys
from functools import lru_cache

RANKS = range(1, 11)
P = {r: (4 / 13 if r == 10 else 1 / 13) for r in RANKS}
UPS = [2, 3, 4, 5, 6, 7, 8, 9, 10, 1]


def add_card(total: int, soft: bool, card: int) -> tuple[int, bool]:
    if card == 1:
        if soft:
            new_total = total + 1
            if new_total > 21:
                return new_total - 10, False
            return new_total, True
        new_total = total + 11
        if new_total > 21:
            return total + 1, False
        return new_total, True
    new_total = total + card
    if new_total > 21 and soft:
        return new_total - 10, False
    return new_total, soft


def bj_prob(up: int) -> float:
    if up == 1:
        return P[10]
    if up == 10:
        return P[1]
    return 0.0


def hole_weights(up: int) -> list[tuple[int, float]]:
    """Hole card conditional on the dealer not having blackjack."""
    if up == 1:
        denom = 1.0 - P[10]
        return [(h, P[h] / denom) for h in range(1, 10)]
    if up == 10:
        denom = 1.0 - P[1]
        return [(h, P[h] / denom) for h in range(2, 11)]
    return [(h, P[h]) for h in RANKS]


@lru_cache(maxsize=None)
def dealer_play(total: int, soft: bool, h17: bool) -> tuple[float, ...]:
    if total > 21:
        return (0.0, 0.0, 0.0, 0.0, 0.0, 1.0)
    if total >= 17 and not (total == 17 and soft and h17):
        out = [0.0] * 6
        out[total - 17] = 1.0
        return tuple(out)
    acc = [0.0] * 6
    for card, prob in P.items():
        nxt, nsoft = add_card(total, soft, card)
        sub = dealer_play(nxt, nsoft, h17)
        for i in range(6):
            acc[i] += prob * sub[i]
    return tuple(acc)


@lru_cache(maxsize=None)
def dealer_dist(up: int, h17: bool) -> tuple[float, ...]:
    acc = [0.0] * 6
    t_up, s_up = add_card(0, False, up)
    for hole, prob in hole_weights(up):
        total, soft = add_card(t_up, s_up, hole)
        sub = dealer_play(total, soft, h17)
        for i in range(6):
            acc[i] += prob * sub[i]
    return tuple(acc)


def stand_ev(total: int, dist: tuple[float, ...]) -> float:
    if total > 21:
        return -1.0
    ev = dist[5] * 1.0
    for i, dealer_total in enumerate(range(17, 22)):
        prob = dist[i]
        if total > dealer_total:
            ev += prob
        elif total < dealer_total:
            ev -= prob
    return ev


def mix(cond_profit: float, wagered: float, up: int) -> float:
    q = bj_prob(up)
    return (1.0 - q) * cond_profit + q * (-wagered)


@lru_cache(maxsize=None)
def hit_cond(total: int, soft: bool, up: int, h17: bool) -> float:
    ev = 0.0
    dist = dealer_dist(up, h17)
    for card, prob in P.items():
        nxt, nsoft = add_card(total, soft, card)
        if nxt > 21:
            ev += prob * -1.0
        else:
            ev += prob * play_cond(nxt, nsoft, up, h17)
    del dist
    return ev


@lru_cache(maxsize=None)
def play_cond(total: int, soft: bool, up: int, h17: bool) -> float:
    dist = dealer_dist(up, h17)
    standing = stand_ev(total, dist)
    hitting = hit_cond(total, soft, up, h17)
    return standing if standing >= hitting else hitting


def double_cond(total: int, soft: bool, up: int, h17: bool) -> float:
    ev = 0.0
    dist = dealer_dist(up, h17)
    for card, prob in P.items():
        nxt, _nsoft = add_card(total, soft, card)
        ev += prob * (2.0 * stand_ev(nxt, dist))
    return ev


def can_double(total: int, soft: bool, hard_only_9_11: bool) -> bool:
    if not hard_only_9_11:
        return True
    return (not soft) and total in (9, 10, 11)


def best_uncond(
    total: int,
    soft: bool,
    up: int,
    h17: bool,
    allow_double: bool,
    hard_only_9_11: bool,
) -> tuple[str, float, str]:
    dist = dealer_dist(up, h17)
    stand_u = mix(stand_ev(total, dist), 1.0, up)
    hit_u = mix(hit_cond(total, soft, up, h17), 1.0, up)
    if stand_u >= hit_u:
        fallback, best, code = "R", stand_u, "R"
    else:
        fallback, best, code = "T", hit_u, "T"
    if allow_double and can_double(total, soft, hard_only_9_11):
        dbl = mix(double_cond(total, soft, up, h17), 2.0, up)
        if dbl > best + 1e-12:
            code = "Dr" if fallback == "R" else "D"
            best = dbl
    return code, best, fallback


@lru_cache(maxsize=None)
def split_hand_ev(
    rank: int,
    resplits_left: int,
    up: int,
    h17: bool,
    das: bool,
    hard_only_9_11: bool,
    rsa: bool,
) -> float:
    """Unconditional profit of one post-split hand that already has 1 unit bet."""
    ev = 0.0
    base_total, base_soft = add_card(0, False, rank)
    aces_resplit = rsa and rank == 1
    for card, prob in P.items():
        total, soft = add_card(base_total, base_soft, card)
        if rank == 1 and not aces_resplit:
            cond = stand_ev(total, dealer_dist(up, h17))
            ev += prob * mix(cond, 1.0, up)
            continue
        if rank == 1 and card == 1 and resplits_left > 0:
            resplit = 2.0 * split_hand_ev(rank, resplits_left - 1, up, h17, das, hard_only_9_11, rsa)
            stood = mix(stand_ev(total, dealer_dist(up, h17)), 1.0, up)
            ev += prob * (resplit if resplit > stood + 1e-12 else stood)
            continue
        if rank == 1:
            cond = stand_ev(total, dealer_dist(up, h17))
            ev += prob * mix(cond, 1.0, up)
            continue
        _code, play_u, _fb = best_uncond(total, soft, up, h17, das, hard_only_9_11)
        if card == rank and resplits_left > 0:
            resplit = 2.0 * split_hand_ev(rank, resplits_left - 1, up, h17, das, hard_only_9_11, rsa)
            ev += prob * (resplit if resplit > play_u + 1e-12 else play_u)
        else:
            ev += prob * play_u
    return ev


def hand_decision(
    c1: int,
    c2: int,
    up: int,
    h17: bool,
    das: bool,
    hard_only_9_11: bool,
    rsa: bool,
) -> tuple[str, float]:
    total, soft = add_card(*add_card(0, False, c1), c2)
    code, ev, _fb = best_uncond(total, soft, up, h17, True, hard_only_9_11)
    if c1 == c2:
        left = 1
        if c1 == 1 and not rsa:
            left = 0
        split_ev = 2.0 * split_hand_ev(c1, left, up, h17, das, hard_only_9_11, rsa)
        if split_ev > ev + 1e-12:
            code, ev = "S", split_ev
    return code, ev


def chart(h17: bool, das: bool, hard_only_9_11: bool, rsa: bool) -> dict:
    hard = {str(t): [] for t in range(5, 22)}
    soft = {f"A,{low}": [] for low in range(2, 10)}
    pairs = {str(rank): [] for rank in [1, 10, 9, 8, 7, 6, 5, 4, 3, 2]}
    hard_cards = {
        5: (2, 3), 6: (2, 4), 7: (2, 5), 8: (3, 5), 9: (2, 7),
        10: (3, 7), 11: (3, 8), 12: (4, 8), 13: (4, 9), 14: (5, 9),
        15: (6, 9), 16: (7, 9), 17: (8, 9), 18: (8, 10), 19: (9, 10),
    }
    for up in UPS:
        for total, (a, b) in hard_cards.items():
            code, _ev = hand_decision(a, b, up, h17, das, hard_only_9_11, rsa)
            hard[str(total)].append(code)
        for total in (20, 21):
            code, _ev, _fb = best_uncond(total, False, up, h17, False, True)
            hard[str(total)].append(code)
        for low in range(2, 10):
            code, _ev = hand_decision(1, low, up, h17, das, hard_only_9_11, rsa)
            soft[f"A,{low}"].append(code)
        for rank in [1, 10, 9, 8, 7, 6, 5, 4, 3, 2]:
            code, _ev = hand_decision(rank, rank, up, h17, das, hard_only_9_11, rsa)
            pairs[str(rank)].append(code)
    return {"hard": hard, "soft": soft, "pairs": pairs}


# UK-21.org ENHC chart, rules stated on that page: 6 decks (also given as
# valid for 4 and 8), S17, double any, DAS, resplit aces. Codes translated:
# H->T, S->R, D->D, P->S. A,7 doubles do not say whether the fallback is
# stand; the check below accepts D or Dr on those four cells.
UK21 = {
    "hard": {
        "8": ["T"] * 10,
        "9": ["T", "D", "D", "D", "D", "T", "T", "T", "T", "T"],
        "10": ["D", "D", "D", "D", "D", "D", "D", "D", "T", "T"],
        "11": ["D", "D", "D", "D", "D", "D", "D", "D", "T", "T"],
        "12": ["T", "T", "R", "R", "R", "T", "T", "T", "T", "T"],
        "13": ["R", "R", "R", "R", "R", "T", "T", "T", "T", "T"],
        "14": ["R", "R", "R", "R", "R", "T", "T", "T", "T", "T"],
        "15": ["R", "R", "R", "R", "R", "T", "T", "T", "T", "T"],
        "16": ["R", "R", "R", "R", "R", "T", "T", "T", "T", "T"],
        "17": ["R"] * 10,
        "18": ["R"] * 10,
    },
    "soft": {
        "A,2": ["T", "T", "T", "D", "D", "T", "T", "T", "T", "T"],
        "A,3": ["T", "T", "T", "D", "D", "T", "T", "T", "T", "T"],
        "A,5": ["T", "T", "D", "D", "D", "T", "T", "T", "T", "T"],
        "A,4": ["T", "T", "D", "D", "D", "T", "T", "T", "T", "T"],
        "A,6": ["T", "D", "D", "D", "D", "T", "T", "T", "T", "T"],
        "A,7": ["R", "D", "D", "D", "D", "R", "R", "T", "T", "T"],
        "A,8": ["R"] * 10,
        "A,9": ["R"] * 10,
    },
    "pairs": {
        "1": ["S", "S", "S", "S", "S", "S", "S", "S", "S", "T"],
        "10": ["R"] * 10,
        "9": ["S", "S", "S", "S", "S", "R", "S", "S", "R", "R"],
        "8": ["S", "S", "S", "S", "S", "S", "S", "S", "T", "T"],
        "7": ["S", "S", "S", "S", "S", "S", "T", "T", "T", "T"],
        "6": ["S", "S", "S", "S", "S", "T", "T", "T", "T", "T"],
        "5": ["D", "D", "D", "D", "D", "D", "D", "D", "T", "T"],
        "4": ["T", "T", "T", "S", "S", "T", "T", "T", "T", "T"],
        "3": ["S", "S", "S", "S", "S", "S", "T", "T", "T", "T"],
        "2": ["S", "S", "S", "S", "S", "S", "T", "T", "T", "T"],
    },
}


def diff(got: dict, exp: dict) -> list[str]:
    bad = []
    for section, rows in exp.items():
        for hand, actions in rows.items():
            have = got[section][hand]
            if have == actions:
                continue
            # UK writes D wherever a double is correct, without the stand fallback.
            folded = ["D" if c == "Dr" else c for c in have]
            if folded != actions:
                bad.append(f"{section} {hand}: got {have} expected {actions}")
    return bad


def overall_ev(h17: bool, das: bool, hard_only_9_11: bool, rsa: bool) -> float:
    ev = 0.0
    for c1, p1 in P.items():
        for c2, p2 in P.items():
            for up, p_up in P.items():
                weight = p1 * p2 * p_up
                player_bj = (c1 == 1 and c2 == 10) or (c1 == 10 and c2 == 1)
                q = bj_prob(up)
                if player_bj:
                    ev += weight * ((1.0 - q) * 1.5)
                    continue
                _code, profit = hand_decision(c1, c2, up, h17, das, hard_only_9_11, rsa)
                ev += weight * profit
    return ev


def row(label: str, cells: list[str]) -> str:
    shown = ["D" if c == "Dr" else c for c in cells]
    return label + " " + " ".join(shown)


def main() -> None:
    base = chart(False, True, False, True)
    bad = diff(base, UK21)
    known = {
        "soft A,2: got ['T', 'T', 'T', 'T', 'D', 'T', 'T', 'T', 'T', 'T'] expected ['T', 'T', 'T', 'D', 'D', 'T', 'T', 'T', 'T', 'T']",
        "soft A,4: got ['T', 'T', 'T', 'D', 'D', 'T', 'T', 'T', 'T', 'T'] expected ['T', 'T', 'D', 'D', 'D', 'T', 'T', 'T', 'T', 'T']",
    }
    print("UK-21 mismatches", len(bad))
    for line in bad:
        print(line)
    if set(bad) != known:
        print("unexpected mismatch set", file=sys.stderr)
        sys.exit(1)
    print("hard 11", row("11", base["hard"]["11"]))
    print("pair 8", base["pairs"]["8"])
    print("pair A", base["pairs"]["1"])
    print("soft A7 raw", base["soft"]["A,7"])
    for label, c1, c2, up in (("11v10", 3, 8, 10), ("11vA", 3, 8, 1), ("88v10", 8, 8, 10), ("88vA", 8, 8, 1), ("AAvA", 1, 1, 1), ("A2v5", 1, 2, 5), ("A4v4", 1, 4, 4)):
        code, ev = hand_decision(c1, c2, up, False, True, False, True)
        print(f"margin {label} {code} {ev:.6f}")
    norsa = chart(False, True, False, False)
    print("RSA off cell changes:")
    changes = 0
    for section in ("hard", "soft", "pairs"):
        for hand, actions in base[section].items():
            other = norsa[section][hand]
            if other != actions:
                changes += 1
                print(f"  {section} {hand}: RSA {actions} noRSA {other}")
    print("rsa cell changes", changes)
    restricted = chart(False, True, True, False)
    print("double hard 9-11 only, no RSA, vs full double:")
    for section in ("hard", "soft", "pairs"):
        for hand, actions in base[section].items():
            other = restricted[section][hand]
            if ["D" if c == "Dr" else c for c in other] != ["D" if c == "Dr" else c for c in actions]:
                print(f"  {section} {hand}: full {actions} limited {other}")
    for name, args in (
        ("DOA-DAS-RSA", (False, True, False, True)),
        ("DOA-DAS-noRSA", (False, True, False, False)),
        ("9-11-DAS-noRSA", (False, True, True, False)),
    ):
        ev = overall_ev(*args)
        print(f"infinite EV {name} {ev:.6f} house {-ev * 100:.4f}%")


if __name__ == "__main__":
    main()
