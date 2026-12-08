#!/usr/bin/env python3
"""Blackjack basic strategy charts generated from exact finite-shoe arithmetic.

Rules: dealer peeks for blackjack (all values are conditional on no dealer
blackjack), blackjack pays 3:2, double on any first two cards, split up to
four hands (aces once, one card each), late surrender optional.
Variable: number of decks, S17/H17, double after split (DAS), late surrender.

Every two-card hand is evaluated exactly for stand, hit (best play on every
later card, with the exact cards left in the shoe), double and surrender.
Splits use the same exact hand values, with the simplification that a split
hand only "sees" the pair cards removed from the shoe, not the cards drawn to
the other split hands.

A chart cell for a hard or soft total is the play with the highest
probability-weighted expected value over all two-card hands with that total.

Usage:  python3 blackjack_chart.py <decks> <S17|H17>
        e.g. python3 blackjack_chart.py 6 S17 -> ev-6-S17.json and out-6-S17.json
        (charts for DAS / no DAS x surrender / no surrender, plus every hand's values)
"""
import json
import sys
from functools import lru_cache

RANKS = list(range(1, 11))          # 1 = ace, 10 = ten-value
UPS = [2, 3, 4, 5, 6, 7, 8, 9, 10, 1]  # column order of the chart


def shoe(decks):
    return tuple(4 * decks if r < 10 else 16 * decks for r in RANKS)


def remove(deck, *cards):
    d = list(deck)
    for c in cards:
        d[c - 1] -= 1
        assert d[c - 1] >= 0
    return tuple(d)


def best_total(hard, ace):
    return hard + 10 if ace and hard + 10 <= 21 else hard


class Game:
    def __init__(self, decks, h17):
        self.decks, self.h17 = decks, h17
        self.dealer = lru_cache(maxsize=None)(self._dealer)
        self.play = lru_cache(maxsize=None)(self._play)

    # ---- dealer -------------------------------------------------------
    def _dealer(self, deck, up, hard, ace, n):
        """Unnormalised dealer outcome distribution [17,18,19,20,21,bust].
        The hole card (n == 1) may not complete a blackjack (dealer peeked)."""
        t = best_total(hard, ace)
        soft = ace and hard + 10 <= 21
        if n >= 2:
            if hard > 21:
                return (0, 0, 0, 0, 0, 1.0)
            if t > 17 or (t == 17 and not (soft and self.h17)):
                out = [0.0] * 6
                out[t - 17] = 1.0
                return tuple(out)
        total = sum(deck)
        res = [0.0] * 6
        for c in RANKS:
            k = deck[c - 1]
            if not k:
                continue
            if n == 1 and ((up == 1 and c == 10) or (up == 10 and c == 1)):
                continue
            sub = self.dealer(remove(deck, c), up, hard + c, ace or c == 1, 2)
            p = k / total
            for i in range(6):
                res[i] += p * sub[i]
        return tuple(res)

    def dealer_dist(self, deck, up):
        return self.dealer(deck, up, up, up == 1, 1)

    @staticmethod
    def no_bj(deck, up):
        """Probability that the hole card does not give the dealer blackjack."""
        if up == 1:
            return 1 - deck[9] / sum(deck)
        if up == 10:
            return 1 - deck[0] / sum(deck)
        return 1.0

    # ---- player -------------------------------------------------------
    def stand(self, deck, up, hard, ace):
        t = best_total(hard, ace)
        if t > 21:
            return -self.no_bj(deck, up)
        dd = self.dealer_dist(deck, up)
        w = dd[5]
        for i, d in enumerate(range(17, 22)):
            w += dd[i] * (1 if t > d else -1 if t < d else 0)
        return w

    def hit(self, deck, up, hard, ace):
        total = sum(deck)
        w = 0.0
        for c in RANKS:
            k = deck[c - 1]
            if k:
                w += k / total * self.play(remove(deck, c), up, hard + c, ace or c == 1)
        return w

    def _play(self, deck, up, hard, ace):
        """Best of stand / hit after the first decision (no double, no split)."""
        if hard > 21:
            return -self.no_bj(deck, up)
        s = self.stand(deck, up, hard, ace)
        if best_total(hard, ace) == 21:
            return s
        return max(s, self.hit(deck, up, hard, ace))

    def double(self, deck, up, hard, ace):
        total = sum(deck)
        w = 0.0
        for c in RANKS:
            k = deck[c - 1]
            if k:
                w += k / total * self.stand(remove(deck, c), up, hard + c, ace or c == 1)
        return 2 * w

    # ---- splits -------------------------------------------------------
    def split(self, deck, up, p, das):
        """deck: shoe after the upcard and both pair cards are removed."""
        total = sum(deck)
        if p == 1:  # aces: one card each, no resplit, A+10 is 21 not blackjack
            w = sum(deck[c - 1] / total * self.stand(remove(deck, c), up, 1 + c, True)
                    for c in RANKS if deck[c - 1])
            return 2 * w

        def hand(d, c):
            d2 = remove(d, c)
            h, a = p + c, (p == 1 or c == 1)
            opts = [self.stand(d2, up, h, a), self.hit(d2, up, h, a)]
            if das:
                opts.append(self.double(d2, up, h, a))
            return max(opts)

        # value of one split hand whose second card is not p, with m extra
        # pair cards gone from the shoe; and of a p,p hand that may not split again
        def parts(m):
            d = deck
            for _ in range(min(m, d[p - 1])):
                d = remove(d, p)
            tot = sum(d)
            q = d[p - 1] / tot
            v = sum(d[c - 1] / tot * hand(d, c) for c in RANKS if c != p and d[c - 1])
            return q, v, (q * hand(d, p) if q else 0.0)

        # expected value of the split: walk the resplit tree (max four hands)
        q0, v0, pp0 = parts(0)
        q1, v1, pp1 = parts(1)
        q2, v2, pp2 = parts(2)
        # hands = number of hands, pending = hands still waiting for a 2nd card
        @lru_cache(maxsize=None)
        def ev(hands, pending, removed):
            if pending == 0:
                return 0.0
            q, v, pp = [(q0, v0, pp0), (q1, v1, pp1), (q2, v2, pp2)][min(removed, 2)]
            r = v + (1 - q) * ev(hands, pending - 1, removed)  # non-pair card
            if hands < 4:
                r += q * ev(hands + 1, pending + 1, removed + 1)  # resplit
            else:
                r += pp + q * ev(hands, pending - 1, removed)   # keep the pair
            return r

        return ev(2, 2, 0)

    # ---- one starting hand ---------------------------------------------
    def hand_ev(self, up, a, b):
        full = shoe(self.decks)
        d0 = remove(full, up, a, b)
        nobj = self.no_bj(d0, up)
        hard, ace = a + b, (a == 1 or b == 1)
        r = {'S': self.stand(d0, up, hard, ace) / nobj,
             'H': self.hit(d0, up, hard, ace) / nobj,
             'D': self.double(d0, up, hard, ace) / nobj,
             'R': -0.5}
        if best_total(hard, ace) == 21:
            r['S'] = 1.5
        if a == b:
            dp = remove(full, up, a, b)
            r['P_das'] = self.split(dp, up, a, True) / nobj
            r['P_nodas'] = self.split(dp, up, a, False) / nobj
        # probability of this hand and no dealer blackjack (weight for totals)
        du = remove(full, up)
        n = sum(du)
        pa = du[a - 1] / n
        pb = remove(du, a)[b - 1] / (n - 1)
        r['w'] = pa * pb * (1 if a == b else 2) * nobj
        return r


# ---- chart building ----------------------------------------------------
HARD_ROWS = [('5–7', [5, 6, 7]), ('8', [8]), ('9', [9]), ('10', [10]), ('11', [11]),
             ('12', [12]), ('13', [13]), ('14', [14]), ('15', [15]), ('16', [16]),
             ('17', [17]), ('18+', [18, 19])]
SOFT_ROWS = [(f'A,{x}', x) for x in range(2, 10)]
PAIR_ROWS = [('A,A', 1)] + [(f'{x},{x}', x) for x in range(10, 1, -1)]


# Cells where the split shortcut is not precise enough to call the play.
# 2 decks, H17, no DAS, late surrender, 8,8 v A: exact split value -0.500197
# (Wizard of Odds, appendix 9) vs surrender -0.5, so surrender wins by 0.0002;
# the shortcut gives -0.499832 and would say split.
OVERRIDES = {(2, True, 'noDAS-LS', '8,8', 'A'): 'Rp'}
UP_NAME = {1: 'A', 10: '10'}


def code(ev, das, ls, can_split):
    """Chart letter for one cell from the expected values of each play."""
    opts = {'H': ev['H'], 'S': ev['S'], 'D': ev['D']}
    if can_split:
        opts['P'] = ev['P_das' if das else 'P_nodas']
    if ls:
        opts['R'] = -0.5
    best = max(opts, key=opts.get)
    if best == 'D':
        return 'D' if ev['H'] >= ev['S'] else 'Ds'
    if best == 'R':
        rest = {k: v for k, v in opts.items() if k != 'R'}
        nxt = max(rest, key=rest.get)
        return 'Rp' if nxt == 'P' else ('Rs' if nxt == 'S' else 'Rh')
    return best


def combine(evs):
    w = sum(e['w'] for e in evs)
    out = {}
    for k in ('S', 'H', 'D'):
        out[k] = sum(e[k] * e['w'] for e in evs) / w
    return out


def compute(decks, h17):
    g = Game(decks, h17)
    evs = {}
    for up in UPS:
        for a in RANKS:
            for b in RANKS:
                if a <= b:
                    evs[(up, a, b)] = g.hand_ev(up, a, b)
        g.dealer.cache_clear()
        g.play.cache_clear()
    return evs


def build(evs, decks=None, h17=None):
    charts = {}
    for das in (True, False):
        for ls in (False, True):
            hard = []
            for label, totals in HARD_ROWS:
                cells = []
                for up in UPS:
                    per_total = []
                    for t in totals:
                        hands = [evs[(up, a, b)] for a in range(2, 11) for b in range(a + 1, 11) if a + b == t]
                        per_total.append(code(combine(hands), das, ls, False))
                    assert len(set(per_total)) == 1, (decks, h17, label, up, per_total)
                    cells.append(per_total[0])
                hard.append([label, cells])
            soft = [[label, [code(evs[(up, 1, x)], das, ls, False) for up in UPS]] for label, x in SOFT_ROWS]
            combo = f"{'DAS' if das else 'noDAS'}-{'LS' if ls else 'noLS'}"
            pairs = [[label, [OVERRIDES.get((decks, h17, combo, label, UP_NAME.get(up, str(up))),
                                            code(evs[(up, x, x)], das, ls, True)) for up in UPS]]
                     for label, x in PAIR_ROWS]
            charts[combo] = {'hard': hard, 'soft': soft, 'pairs': pairs}
    return charts, evs


def ev_table(evs):
    return {f'{up},{a},{b}': {k: round(v, 9) for k, v in e.items()} for (up, a, b), e in evs.items()}


if __name__ == '__main__':
    # one rule set per process:  python3 blackjack_chart.py 6 S17
    decks, soft = int(sys.argv[1]), sys.argv[2]
    try:  # reuse saved values if this rule set was already computed
        raw = json.load(open(f'ev-{decks}-{soft}.json'))
        evs = {tuple(int(x) for x in k.split(',')): v for k, v in raw.items()}
    except FileNotFoundError:
        evs = compute(decks, soft == 'H17')
        json.dump(ev_table(evs), open(f'ev-{decks}-{soft}.json', 'w'), separators=(',', ':'))
    charts, evs = build(evs, decks, soft == 'H17')
    json.dump({'charts': charts, 'ev': ev_table(evs)},
              open(f'out-{decks}-{soft}.json', 'w'), separators=(',', ':'))
