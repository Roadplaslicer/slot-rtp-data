#!/usr/bin/env python3
"""First coup of punto banco, counted from a full shoe with no burn.

Deal order is Player, Banker, Player, Banker. A third card is dealt only
when the punto banco tableau says so. Tens and face cards count as 0.
The 8-deck integers are checked against a previous full run of this file.
"""

from __future__ import annotations


def banker_draws(total: int, third: int) -> bool:
    if total <= 2:
        return True
    if total == 3:
        return third != 8
    if total == 4:
        return 2 <= third <= 7
    if total == 5:
        return 4 <= third <= 7
    if total == 6:
        return third in (6, 7)
    return False


def enumerate_shoe(decks: int) -> dict[str, int]:
    if decks < 1:
        raise SystemExit("decks must be positive")
    counts = [4 * decks] * 10
    counts[0] = 16 * decks
    n = 52 * decks
    c = counts[:]
    player = banker = tie = 0
    natural = banker_six = 0

    def add(ways: int, player_total: int, banker_total: int) -> None:
        nonlocal player, banker, tie, banker_six
        if player_total > banker_total:
            player += ways
        elif banker_total > player_total:
            banker += ways
            if banker_total == 6:
                banker_six += ways
        else:
            tie += ways

    for p1 in range(10):
        w1 = c[p1]
        if w1 == 0:
            continue
        c[p1] -= 1
        for b1 in range(10):
            if c[b1] == 0:
                continue
            w2 = w1 * c[b1]
            c[b1] -= 1
            for p2 in range(10):
                if c[p2] == 0:
                    continue
                w3 = w2 * c[p2]
                c[p2] -= 1
                for b2 in range(10):
                    if c[b2] == 0:
                        continue
                    w4 = w3 * c[b2]
                    c[b2] -= 1
                    left = n - 4
                    pt = (p1 + p2) % 10
                    bt = (b1 + b2) % 10
                    if pt >= 8 or bt >= 8:
                        ways = w4 * left * (left - 1)
                        natural += ways
                        add(ways, pt, bt)
                    elif pt >= 6:
                        if bt <= 5:
                            for b3 in range(10):
                                if c[b3] == 0:
                                    continue
                                add(w4 * c[b3] * (left - 1), pt, (bt + b3) % 10)
                        else:
                            add(w4 * left * (left - 1), pt, bt)
                    else:
                        for p3 in range(10):
                            if c[p3] == 0:
                                continue
                            w5 = w4 * c[p3]
                            c[p3] -= 1
                            ptf = (pt + p3) % 10
                            if banker_draws(bt, p3):
                                for b3 in range(10):
                                    if c[b3] == 0:
                                        continue
                                    add(w5 * c[b3], ptf, (bt + b3) % 10)
                            else:
                                add(w5 * (n - 5), ptf, bt)
                            c[p3] += 1
                    c[b2] += 1
                c[p2] += 1
            c[b1] += 1
        c[p1] += 1

    denom = 1
    for i in range(6):
        denom *= n - i
    if player + banker + tie != denom:
        raise SystemExit(f"{decks} decks do not sum to P({n}, 6)")
    return {
        "cards": n,
        "denom": denom,
        "player": player,
        "banker": banker,
        "tie": tie,
        "natural": natural,
        "banker_six": banker_six,
    }


def edges(row: dict[str, int]) -> dict[str, float]:
    d = row["denom"]
    pw, bw, tw, b6 = row["player"], row["banker"], row["tie"], row["banker_six"]
    ev_super = (bw - b6 / 2 - pw) / d
    return {
        "player": (bw - pw) / d,
        "banker5": (20 * pw - 19 * bw) / (20 * d),
        "tie8": (d - 9 * tw) / d,
        "tie9": (d - 10 * tw) / d,
        "super6": -ev_super,
    }


def main() -> None:
    for total, third, draws in (
        (0, 9, True),
        (2, 0, True),
        (3, 8, False),
        (3, 9, True),
        (4, 1, False),
        (4, 2, True),
        (4, 7, True),
        (5, 3, False),
        (5, 4, True),
        (6, 5, False),
        (6, 6, True),
        (7, 7, False),
    ):
        if banker_draws(total, third) != draws:
            raise SystemExit(f"tableau {total} vs {third}")

    expected = {
        8: {
            "cards": 416,
            "denom": 4998398275503360,
            "player": 2230518282592256,
            "banker": 2292252566437888,
            "tie": 475627426473216,
            "natural": 1714696016515584,
            "banker_six": 269232304455680,
        },
        6: {
            "cards": 312,
            "denom": 878869206895680,
            "player": 392220492728832,
            "banker": 403095751234560,
            "tie": 83552962932288,
            "natural": 301554615390336,
            "banker_six": 47322230031360,
        },
    }
    for decks, want in expected.items():
        got = enumerate_shoe(decks)
        if got != want:
            raise SystemExit(f"{decks} decks {got} != {want}")
        he = edges(got)
        print(f"decks {decks}")
        for key in ("cards", "denom", "player", "banker", "tie", "natural", "banker_six"):
            print(f"  {key} {got[key]}")
        for key in ("player", "banker5", "tie8", "tie9", "super6"):
            print(f"  edge_{key} {he[key]:.10f}")
    print("OK")


if __name__ == "__main__":
    main()
