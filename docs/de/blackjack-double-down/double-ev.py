"""Exakte EV-Rechnung Verdoppeln / Ziehen / Stehen, 6 Decks.
Schuh ohne deine zwei Karten und die offene Dealerkarte. Die verdeckte Karte des Dealers
ist unbekannt: Ziehentscheidungen kennen sie nicht (sie wird am Ende aus dem Restschuh gezogen).
Peek: Dealer prueft auf Blackjack, alle Werte bedingt auf "kein Dealer-Blackjack".
ENHC: keine verdeckte Karte, bei Dealer-Blackjack verlierst du auch die Verdopplung.
Karten 1..10 (1 = Ass, 10 = alle Zehnerwerte)."""
import sys
from functools import lru_cache

DECKS = 6
H17 = False
PEEK = True

def add(t, soft, card):
    t += card
    if card == 1 and t + 10 <= 21:
        t += 10; soft = True
    if t > 21 and soft:
        t -= 10; soft = False
    return t, soft

@lru_cache(maxsize=None)
def dealer(t, soft, shoe):
    if t > 21: return {22: 1.0}
    if t > 17 or (t == 17 and not (soft and H17)): return {t: 1.0}
    n = sum(shoe); out = {}
    for c in range(1, 11):
        if not shoe[c]: continue
        s = list(shoe); s[c] -= 1
        t2, so2 = add(t, soft, c)
        for k, v in dealer(t2, so2, tuple(s)).items():
            out[k] = out.get(k, 0) + shoe[c] / n * v
    return out

@lru_cache(maxsize=None)
def dealer_full(up, shoe):
    """Verteilung inkl. verdeckter Karte; 23 = Dealer-Blackjack. Bei Peek ohne BJ-Faelle (Summe = P(kein BJ))."""
    n = sum(shoe); out = {}
    for h in range(1, 11):
        if not shoe[h]: continue
        p = shoe[h] / n
        if (up == 1 and h == 10) or (up == 10 and h == 1):
            if not PEEK: out[23] = out.get(23, 0) + p
            continue
        s = list(shoe); s[h] -= 1
        t, so = add(0, False, up); t, so = add(t, so, h)
        for k, v in dealer(t, so, tuple(s)).items():
            out[k] = out.get(k, 0) + p * v
    return out

def stand_u(pt, up, shoe):
    d = dealer_full(up, shoe)
    if pt > 21: return -sum(d.values())
    ev = 0.0
    for k, v in d.items():
        if k == 23 or (k != 22 and k > pt): ev -= v
        elif k == 22 or k < pt: ev += v
    return ev

@lru_cache(maxsize=None)
def best_u(pt, soft, up, shoe):
    s = stand_u(pt, up, shoe)
    if pt >= 21: return s
    return max(s, hit_u(pt, soft, up, shoe))

def hit_u(pt, soft, up, shoe):
    n = sum(shoe); ev = 0.0
    for c in range(1, 11):
        if not shoe[c]: continue
        sh = list(shoe); sh[c] -= 1
        t2, so2 = add(pt, soft, c)
        ev += shoe[c] / n * best_u(t2, so2, up, tuple(sh))
    return ev

def double_u(pt, soft, up, shoe):
    n = sum(shoe); ev = 0.0
    for c in range(1, 11):
        if not shoe[c]: continue
        sh = list(shoe); sh[c] -= 1
        t2, so2 = add(pt, soft, c)
        ev += shoe[c] / n * stand_u(t2, up, tuple(sh))
    return 2 * ev

def setrules(h17, peek):
    global H17, PEEK
    if (h17, peek) != (H17, PEEK):
        H17, PEEK = h17, peek
        for f in (dealer, dealer_full, best_u): f.cache_clear()

def evs(p1, p2, up, h17=False, enhc=False, decks=6):
    setrules(h17, not enhc)
    shoe = [0] + [4 * decks] * 9 + [16 * decks]
    for c in (p1, p2, up): shoe[c] -= 1
    shoe = tuple(shoe)
    pt, ps = add(0, False, p1); pt, ps = add(pt, ps, p2)
    norm = sum(dealer_full(up, shoe).values()) if not enhc else 1.0
    return [x / norm for x in (stand_u(pt, up, shoe), hit_u(pt, ps, up, shoe), double_u(pt, ps, up, shoe))]


import json

UPS = [2,3,4,5,6,7,8,9,10,1]
def comps(total):
    return [(a, total-a) for a in range(2, 10) if a < total-a <= 10 and a != total-a] if total > 0 else []
def w(a, b):  # Gewicht einer Zwei-Karten-Kombination (ungeordnet), Zehner 4x
    f = lambda c: 4 if c == 10 else 1
    return f(a) * f(b)
if __name__ == '__main__':
  res = {}
  for h17 in (False, True):
      for enhc in (False, True):
          key = ('H17' if h17 else 'S17') + ('-ENHC' if enhc else '-peek')
          rows = {}
          hands = [('hart %d' % t, comps(t)) for t in (8, 9, 10, 11)] + [('A,%d' % k, [(1, k)]) for k in range(2, 10)]
          for name, cs in hands:
              row = []
              for up in UPS:
                  W = S = H = D = 0
                  for a, b in cs:
                      s, h, d = evs(a, b, up, h17, enhc); ww = w(a, b)
                      W += ww; S += ww * s; H += ww * h; D += ww * d
                  S, H, D = S / W, H / W, D / W
                  alt = max(S, H)
                  row.append({'d': round(D, 4), 'alt': round(alt, 4), 'altm': 'S' if S >= H else 'H', 'dbl': D > alt})
              rows[name] = row
          res[key] = rows
          print(key)
          for name, row in rows.items():
              print('%-8s' % name, ' '.join(('V' if c['dbl'] else c['altm'].lower()) for c in row))
  json.dump(res, open('chart.json', 'w'), indent=0)
