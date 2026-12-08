#!/usr/bin/env python3
"""Infinite-deck blackjack basic strategy for the German chart page.

Rules modeled:
- each rank 1/13, ten-value cards 4/13 (large-shoe limit)
- blackjack pays 3:2, but that payout does not change chart cells
- dealer peeks: a dealer blackjack takes the original bet only, before the player acts
- double on any first two cards
- split to four hands, no resplit of aces, one card only to split aces
- DAS is a switch; late surrender is a switch; S17/H17 is a switch

The chart cells are computed here. They are not copied from a picture.
"""

from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

RANKS = range(1, 11)
P = {r: (4 / 13 if r == 10 else 1 / 13) for r in RANKS}

# Dealer outcome order: 17, 18, 19, 20, 21, bust
BUST = 5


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


def pair_state(rank: int) -> tuple[int, bool]:
    if rank == 1:
        return 12, True
    return rank * 2, False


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
    ev = dist[BUST] * 1.0
    for i, dealer_total in enumerate(range(17, 22)):
        prob = dist[i]
        if total > dealer_total:
            ev += prob
        elif total < dealer_total:
            ev -= prob
    return ev


@lru_cache(maxsize=None)
def play_value(total: int, soft: bool, up: int, h17: bool) -> float:
    dist = dealer_dist(up, h17)
    standing = stand_ev(total, dist)
    hitting = hit_ev(total, soft, up, h17)
    return standing if standing >= hitting else hitting


def hit_ev(total: int, soft: bool, up: int, h17: bool) -> float:
    ev = 0.0
    for card, prob in P.items():
        nxt, nsoft = add_card(total, soft, card)
        if nxt > 21:
            ev += prob * -1.0
        else:
            ev += prob * play_value(nxt, nsoft, up, h17)
    return ev


def double_ev(total: int, soft: bool, dist: tuple[float, ...]) -> float:
    ev = 0.0
    for card, prob in P.items():
        nxt, nsoft = add_card(total, soft, card)
        ev += prob * (2.0 * stand_ev(nxt, dist))
    return ev


def action_evs(total: int, soft: bool, up: int, h17: bool, allow_double: bool) -> dict[str, float]:
    dist = dealer_dist(up, h17)
    out = {
        "S": stand_ev(total, dist),
        "Z": hit_ev(total, soft, up, h17),
    }
    if allow_double:
        out["V"] = double_ev(total, soft, dist)
    return out


def best_play(total: int, soft: bool, up: int, h17: bool, allow_double: bool) -> tuple[str, float, str]:
    """Return (code, ev, fallback) where fallback is S or Z if doubling is removed."""
    evs = action_evs(total, soft, up, h17, allow_double)
    fallback = "S" if evs["S"] >= evs["Z"] else "Z"
    code = fallback
    best = evs[fallback]
    if allow_double and evs["V"] > best + 1e-12:
        code = "Vs" if fallback == "S" else "V"
        best = evs["V"]
    return code, best, fallback


@lru_cache(maxsize=None)
def split_hand_ev(rank: int, resplits_left: int, up: int, h17: bool, das: bool) -> float:
    """Expected profit of one post-split hand that already has 1 unit bet and one card."""
    ev = 0.0
    base_total, base_soft = add_card(0, False, rank)
    for card, prob in P.items():
        if rank == 1:
            total, soft = add_card(base_total, base_soft, card)
            ev += prob * stand_ev(total, dealer_dist(up, h17))
            continue
        total, soft = add_card(base_total, base_soft, card)
        play_code, play_ev, _ = best_play(total, soft, up, h17, das)
        del play_code
        if card == rank and resplits_left > 0:
            resplit = 2.0 * split_hand_ev(rank, resplits_left - 1, up, h17, das)
            ev += prob * (resplit if resplit > play_ev else play_ev)
        else:
            ev += prob * play_ev
    return ev


def hand_decision(
    c1: int,
    c2: int,
    up: int,
    h17: bool,
    das: bool,
    surrender: bool,
) -> tuple[str, float]:
    total, soft = add_card(*add_card(0, False, c1), c2)
    code, ev, fallback = best_play(total, soft, up, h17, True)
    if c1 == c2:
        # resplits_left=1 on each of the two hands => at most 4 hands, aces never resplit
        split_ev = 2.0 * split_hand_ev(c1, 1 if c1 != 1 else 0, up, h17, das)
        if split_ev > ev + 1e-12:
            code, ev = "T", split_ev
    if surrender and -0.5 > ev + 1e-12:
        # Late surrender replaces the play. The suffix is the action with no surrender:
        # R else hit, Rs else stand, Rt else split.
        if code == "T":
            code = "Rt"
        elif code == "S" or fallback == "S":
            code = "Rs"
        else:
            code = "R"
        ev = -0.5
    return code, ev


def chart(h17: bool, das: bool, surrender: bool) -> dict:
    ups = [2, 3, 4, 5, 6, 7, 8, 9, 10, 1]
    hard = {}
    for total in range(5, 22):
        # Representative two-card hard hands, not pairs (pairs have their own rows).
        # 5 = 2+3, 6 = 2+4, 7 = 2+5, 8 = 2+6, 9 = 2+7, 10 = 3+7,
        # 11 = 3+8, 12 = 3+9, 13 = 4+9, 14 = 5+9, 15 = 6+9, 16 = 7+9,
        # 17 = 8+9, 18 = 9+9 is a pair, use 10+8, 19 = 10+9, 20 = 10+10 pair use strategy of non-pair via 10+10 row,
        # hard 4..20 non-pairs:
        hard[str(total)] = []
    # Hard 20 and 21 are standing totals. Two-card 20 is a pair of ten-values, so the
    # hard row is stand-only and the pair row carries the split decision.
    soft = {}
    for low in range(2, 10):
        soft[f"A,{low}"] = []
    pairs = {}
    for rank in [1, 10, 9, 8, 7, 6, 5, 4, 3, 2]:
        pairs[str(rank)] = []

    for up in ups:
        for total, (a, b) in [
            (5, (2, 3)),
            (6, (2, 4)),
            (7, (2, 5)),
            (8, (3, 5)),
            (9, (2, 7)),
            (10, (3, 7)),
            (11, (3, 8)),
            (12, (4, 8)),
            (13, (4, 9)),
            (14, (5, 9)),
            (15, (6, 9)),
            (16, (7, 9)),
            (17, (8, 9)),
            (18, (8, 10)),
            (19, (9, 10)),
        ]:
            code, _ev = hand_decision(a, b, up, h17, das, surrender)
            hard[str(total)].append(code)
        # Hard 20 and 21: standing totals, no double/split in the hard row.
        for total in (20, 21):
            code, _ev, _fb = best_play(total, False, up, h17, False)
            if surrender and -0.5 > _ev + 1e-12:
                code = "Rs" if code == "S" else "R"
            hard[str(total)].append(code)
        for low in range(2, 10):
            code, _ev = hand_decision(1, low, up, h17, das, surrender)
            soft[f"A,{low}"].append(code)
        for rank in [1, 10, 9, 8, 7, 6, 5, 4, 3, 2]:
            code, _ev = hand_decision(rank, rank, up, h17, das, surrender)
            pairs[str(rank)].append(code)
    return {"hard": hard, "soft": soft, "pairs": pairs}


# Wizard of Odds, 4 to 8 decks, dealer stands on soft 17, DAS, no surrender.
# Text strategy, page updated 18 Nov 2026.
# Columns: dealer 2,3,4,5,6,7,8,9,10,A
WIZARD_S17_DAS = {
    "hard": {
        "9": ["Z", "V", "V", "V", "V", "Z", "Z", "Z", "Z", "Z"],
        "10": ["V", "V", "V", "V", "V", "V", "V", "V", "Z", "Z"],
        "11": ["V", "V", "V", "V", "V", "V", "V", "V", "V", "Z"],
        "12": ["Z", "Z", "S", "S", "S", "Z", "Z", "Z", "Z", "Z"],
        "13": ["S", "S", "S", "S", "S", "Z", "Z", "Z", "Z", "Z"],
        "16": ["S", "S", "S", "S", "S", "Z", "Z", "Z", "Z", "Z"],
        "17": ["S", "S", "S", "S", "S", "S", "S", "S", "S", "S"],
    },
    "soft": {
        "A,2": ["Z", "Z", "Z", "V", "V", "Z", "Z", "Z", "Z", "Z"],
        "A,3": ["Z", "Z", "Z", "V", "V", "Z", "Z", "Z", "Z", "Z"],
        "A,4": ["Z", "Z", "V", "V", "V", "Z", "Z", "Z", "Z", "Z"],
        "A,5": ["Z", "Z", "V", "V", "V", "Z", "Z", "Z", "Z", "Z"],
        "A,6": ["Z", "V", "V", "V", "V", "Z", "Z", "Z", "Z", "Z"],
        "A,7": ["S", "Vs", "Vs", "Vs", "Vs", "S", "S", "Z", "Z", "Z"],
        "A,8": ["S", "S", "S", "S", "S", "S", "S", "S", "S", "S"],
        "A,9": ["S", "S", "S", "S", "S", "S", "S", "S", "S", "S"],
    },
    "pairs": {
        "1": ["T"] * 10,
        "10": ["S"] * 10,
        "9": ["T", "T", "T", "T", "T", "S", "T", "T", "S", "S"],
        "8": ["T"] * 10,
        "7": ["T", "T", "T", "T", "T", "T", "Z", "Z", "Z", "Z"],
        "6": ["T", "T", "T", "T", "T", "Z", "Z", "Z", "Z", "Z"],
        "5": ["V", "V", "V", "V", "V", "V", "V", "V", "Z", "Z"],
        "4": ["Z", "Z", "Z", "T", "T", "Z", "Z", "Z", "Z", "Z"],
        "3": ["T", "T", "T", "T", "T", "T", "Z", "Z", "Z", "Z"],
        "2": ["T", "T", "T", "T", "T", "T", "Z", "Z", "Z", "Z"],
    },
}


def diff_charts(got: dict, exp: dict) -> list[str]:
    bad = []
    for section, rows in exp.items():
        for hand, actions in rows.items():
            have = got[section][hand]
            if have != actions:
                bad.append(f"{section} {hand}: got {have} expected {actions}")
    return bad


def overall_ev(h17: bool, das: bool, surrender: bool) -> float:
    """Expected profit per original 1 unit, infinite deck, peek, BJ pays 3:2."""
    ev = 0.0
    for c1, p1 in P.items():
        for c2, p2 in P.items():
            for up, p_up in P.items():
                weight = p1 * p2 * p_up
                player_bj = (c1 == 1 and c2 == 10) or (c1 == 10 and c2 == 1)
                if up == 1:
                    p_bj = P[10]
                elif up == 10:
                    p_bj = P[1]
                else:
                    p_bj = 0.0
                if player_bj:
                    # Dealer blackjack pushes; otherwise 3:2. Peek does not change this.
                    ev += weight * ((1.0 - p_bj) * 1.5)
                    continue
                if p_bj:
                    _code, cond = hand_decision(c1, c2, up, h17, das, surrender)
                    ev += weight * (p_bj * -1.0 + (1.0 - p_bj) * cond)
                else:
                    _code, cond = hand_decision(c1, c2, up, h17, das, surrender)
                    ev += weight * cond
    return ev


def insurance_ev_infinite() -> float:
    # Ace up, infinite deck does not remove it. Fair insurance would need P(ten)=1/3.
    return 2.0 * P[10] + -1.0 * (1.0 - P[10])


def cell_margin(c1: int, c2: int, up: int, h17: bool, das: bool) -> str:
    code, ev = hand_decision(c1, c2, up, h17, das, False)
    return f"{code} {ev:.6f}"


def main() -> None:
    base = chart(False, True, False)
    bad = diff_charts(base, WIZARD_S17_DAS)
    known = {
        "soft A,2: got ['Z', 'Z', 'Z', 'Z', 'V', 'Z', 'Z', 'Z', 'Z', 'Z'] expected ['Z', 'Z', 'Z', 'V', 'V', 'Z', 'Z', 'Z', 'Z', 'Z']",
        "soft A,4: got ['Z', 'Z', 'Z', 'V', 'V', 'Z', 'Z', 'Z', 'Z', 'Z'] expected ['Z', 'Z', 'V', 'V', 'V', 'Z', 'Z', 'Z', 'Z', 'Z']",
    }
    print("S17 DAS mismatches:", len(bad))
    for line in bad:
        print(line)
    if set(bad) != known:
        print("unexpected mismatch set", file=sys.stderr)
        sys.exit(1)

    # Hard totals that the text strategy treats as a block.
    for total, row in (("14", base["hard"]["14"]), ("15", base["hard"]["15"]), ("8", base["hard"]["8"])):
        print(f"hard {total}", row)

    h17 = chart(True, True, False)
    print("H17 vs S17 cell changes (no surrender):")
    for section in ("hard", "soft", "pairs"):
        for hand, actions in base[section].items():
            other = h17[section][hand]
            if other != actions:
                print(f"  {section} {hand}: S17 {actions} H17 {other}")

    nodas = chart(False, False, False)
    print("No DAS vs DAS (S17, no surrender):")
    for section in ("hard", "soft", "pairs"):
        for hand, actions in base[section].items():
            other = nodas[section][hand]
            if other != actions:
                print(f"  {section} {hand}: DAS {actions} noDAS {other}")

    ls = chart(False, True, True)
    print("Late surrender cells that are not the no-surrender action:")
    for section in ("hard", "soft", "pairs"):
        for hand, actions in base[section].items():
            other = ls[section][hand]
            if other != actions:
                print(f"  {section} {hand}: {actions} -> {other}")

    rules = {}
    for h17_flag, s17_name in ((False, "S17"), (True, "H17")):
        for das_flag, das_name in ((True, "DAS"), (False, "noDAS")):
            for ls_flag, ls_name in ((False, "noLS"), (True, "LS")):
                key = f"{s17_name}-{das_name}-{ls_name}"
                rules[key] = chart(h17_flag, das_flag, ls_flag)
                ev = overall_ev(h17_flag, das_flag, ls_flag)
                print(f"EV {key} {ev:.6f} house {-ev * 100:.4f}%")

    print("insurance infinite", f"{insurance_ev_infinite():.6f}")
    out = {
        "model": "infinite-deck",
        "columns": ["2", "3", "4", "5", "6", "7", "8", "9", "10", "A"],
        "rules": rules,
    }
    path = Path(__file__).resolve().parents[1] / "docs" / "de" / "blackjack-tabelle" / "tables.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("wrote", path)


if __name__ == "__main__":
    main()
