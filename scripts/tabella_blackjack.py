#!/usr/bin/env python3
"""Tabella blackjack, regola europea senza carta coperta (ENHC).

Reuses the exact finite-shoe engine of blackjack_chart.py (dealer peek game)
and turns it into the no-hole-card game: the dealer takes the second card only
after the players, and a dealer blackjack takes every unit on the table
(original bet, doubles and split bets).

Peek-engine values are E[result * 1{no dealer BJ}] (unnormalised), so for one
hand that risks m units:  EV_enhc = raw - m * P(dealer BJ).
Inside a split each hand pays its own penalty (1 unit, 2 if doubled), so a
double after split is chosen against the real ENHC cost.

Options: doubles on any two cards or only on hard 9-11 (also after split).
Usage: python3 tabella_blackjack.py <decks> <S17|H17>  -> enhc-<decks>-<S17|H17>.json
"""
import json, sys
from functools import lru_cache
from blackjack_chart import Game, RANKS, UPS, shoe, remove, best_total, HARD_ROWS, SOFT_ROWS, PAIR_ROWS


def p_bj(deck, up):
    return 1 - Game.no_bj(deck, up)


class ENHC(Game):
    def split_enhc(self, deck, up, p, das, only911):
        total = sum(deck)
        if p == 1:
            w = 0.0
            for c in RANKS:
                if deck[c - 1]:
                    d2 = remove(deck, c)
                    w += deck[c - 1] / total * (self.stand(d2, up, 1 + c, True) - p_bj(d2, up))
            return 2 * w

        def hand(d, c):
            d2 = remove(d, c)
            h, a = p + c, (p == 1 or c == 1)
            pb = p_bj(d2, up)
            opts = [self.stand(d2, up, h, a) - pb, self.hit(d2, up, h, a) - pb]
            if das and (not only911 or (not a and 9 <= h <= 11)):
                opts.append(self.double(d2, up, h, a) - 2 * pb)
            return max(opts)

        def parts(m):
            d = deck
            for _ in range(min(m, d[p - 1])):
                d = remove(d, p)
            tot = sum(d)
            q = d[p - 1] / tot
            v = sum(d[c - 1] / tot * hand(d, c) for c in RANKS if c != p and d[c - 1])
            return q, v, (q * hand(d, p) if q else 0.0)

        P = [parts(0), parts(1), parts(2)]

        @lru_cache(maxsize=None)
        def ev(hands, pending, removed):
            if pending == 0:
                return 0.0
            q, v, pp = P[min(removed, 2)]
            r = v + (1 - q) * ev(hands, pending - 1, removed)
            if hands < 4:
                r += q * ev(hands + 1, pending + 1, removed + 1)
            else:
                r += pp + q * ev(hands, pending - 1, removed)
            return r
        return ev(2, 2, 0)

    def hand_enhc(self, up, a, b):
        full = shoe(self.decks)
        d0 = remove(full, up, a, b)
        pb = p_bj(d0, up)
        hard, ace = a + b, (a == 1 or b == 1)
        r = {'S': self.stand(d0, up, hard, ace) - pb,
             'H': self.hit(d0, up, hard, ace) - pb,
             'D': self.double(d0, up, hard, ace) - 2 * pb}
        if best_total(hard, ace) == 21:
            r['S'] = 1.5 * (1 - pb)
        if a == b:
            for das in (True, False):
                for o in (False, True):
                    r[f"P_{'das' if das else 'nodas'}_{'911' if o else 'any'}"] = self.split_enhc(d0, up, a, das, o)
        du = remove(full, up)
        n = sum(du)
        r['w'] = du[a - 1] / n * remove(du, a)[b - 1] / (n - 1) * (1 if a == b else 2)
        return r


def cell(ev, das, only911, total, soft, pair):
    opts = {'H': ev['H'], 'S': ev['S']}
    can_d = (not only911) or (not soft and 9 <= total <= 11)
    if can_d:
        opts['D'] = ev['D']
    if pair:
        opts['P'] = ev[f"P_{'das' if das else 'nodas'}_{'911' if only911 else 'any'}"]
    best = max(opts, key=opts.get)
    if best == 'D':
        return 'D' if ev['H'] >= ev['S'] else 'Ds'
    return best


def comb(evs):
    w = sum(e['w'] for e in evs)
    return {k: sum(e[k] * e['w'] for e in evs) / w for k in ('S', 'H', 'D')}


def build(evs):
    out = {}
    for das in (True, False):
        for o in (False, True):
            hard = []
            for label, totals in HARD_ROWS:
                cells = []
                for up in UPS:
                    per = []
                    for t in totals:
                        hs = [evs[(up, a, b)] for a in range(2, 11) for b in range(a + 1, 11) if a + b == t]
                        per.append(cell(comb(hs), das, o, t, False, False))
                    assert len(set(per)) == 1, (label, up, per)
                    cells.append(per[0])
                hard.append([label, cells])
            soft = [[l, [cell(evs[(up, 1, x)], das, o, 11 + x, True, False) for up in UPS]] for l, x in SOFT_ROWS]
            pairs = [[l, [cell(evs[(up, x, x)], das, o, 2 * x, x == 1, True) for up in UPS]] for l, x in PAIR_ROWS]
            out[f"{'DAS' if das else 'noDAS'}-{'911' if o else 'any'}"] = {'hard': hard, 'soft': soft, 'pairs': pairs}
    return out


def house_edge(evs, das, o):
    """Overall EV per initial unit with the chart's plays (weights over all starts)."""
    full = shoe(evs['_decks'])
    tot = 0.0
    n = sum(full)
    for up in UPS:
        pu = full[up - 1] / n
        du = remove(full, up)
        for a in RANKS:
            for b in RANKS:
                if a > b:
                    continue
                e = evs[(up, a, b)]
                m = len(du) and du
                p = du[a - 1] / sum(du) * remove(du, a)[b - 1] / (sum(du) - 1) * (1 if a == b else 2)
                hard, soft = a + b, (a == 1 or b == 1)
                if soft and hard == 11:
                    v = e['S']
                else:
                    opts = [e['H'], e['S']]
                    if not o or (not soft and 9 <= hard <= 11):
                        opts.append(e['D'])
                    if a == b:
                        opts.append(e[f"P_{'das' if das else 'nodas'}_{'911' if o else 'any'}"])
                    v = max(opts)
                tot += pu * p * v
    return tot


if __name__ == '__main__':
    decks, soft = int(sys.argv[1]), sys.argv[2]
    g = ENHC(decks, soft == 'H17')
    evs = {}
    for up in UPS:
        for a in RANKS:
            for b in RANKS:
                if a <= b:
                    evs[(up, a, b)] = g.hand_enhc(up, a, b)
        g.dealer.cache_clear(); g.play.cache_clear()
    charts = build(evs)
    evs['_decks'] = decks
    he = {f"{'DAS' if d else 'noDAS'}-{'911' if o else 'any'}": round(house_edge(evs, d, o), 6) for d in (True, False) for o in (False, True)}
    del evs['_decks']
    json.dump({'charts': charts, 'edge': he, 'ev': {f'{u},{a},{b}': {k: round(v, 9) for k, v in e.items()} for (u, a, b), e in evs.items()}},
              open(f'enhc-{decks}-{soft}.json', 'w'), separators=(',', ':'))
    print(decks, soft, he)
