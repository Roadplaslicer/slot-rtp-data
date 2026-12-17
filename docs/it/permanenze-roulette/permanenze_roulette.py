import random, math, json, sys
from collections import Counter

SEED = 20261217
N = 10_000_000
RED = {1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36}

def col(n):
    return 'V' if n == 0 else ('R' if n in RED else 'N')

def gammq(a, x):
    # upper regularized incomplete gamma Q(a,x)
    if x < a + 1:
        s = t = 1.0 / a; ap = a
        for _ in range(1000):
            ap += 1; t *= x / ap; s += t
            if abs(t) < abs(s) * 1e-15: break
        return 1 - s * math.exp(-x + a * math.log(x) - math.lgamma(a))
    b = x + 1 - a; c = 1e300; d = 1 / b; h = d
    for i in range(1, 1000):
        an = -i * (i - a); b += 2
        d = an * d + b; d = d if abs(d) > 1e-300 else 1e-300
        c = b + an / c; c = c if abs(c) > 1e-300 else 1e-300
        d = 1 / d; de = d * c; h *= de
        if abs(de - 1) < 1e-15: break
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h

def pchi(x, df): return gammq(df / 2, x / 2)

rng = random.Random(SEED)
spins = [rng.randrange(37) for _ in range(N)]

out = {}
# CSV first 100k
with open('permanenze-100000.csv', 'w') as f:
    f.write('giro,numero,colore\n')
    for i, n in enumerate(spins[:100_000], 1):
        f.write(f'{i},{n},{col(n)}\n')

def num_test(seq):
    c = Counter(seq); n = len(seq); e = n / 37
    chi = sum((c[k] - e) ** 2 / e for k in range(37))
    return c, chi, pchi(chi, 36)

def col_test(seq):
    c = Counter(col(x) for x in seq); n = len(seq)
    ex = {'R': n*18/37, 'N': n*18/37, 'V': n/37}
    chi = sum((c[k]-ex[k])**2/ex[k] for k in ex)
    return c, chi, pchi(chi, 2)

for label, seq in (('100k', spins[:100_000]), ('10M', spins)):
    c, chi, p = num_test(seq)
    cc, chic, pc = col_test(seq)
    out[label] = {'min': min(c.values()), 'argmin': min(range(37), key=lambda k: c[k]),
                  'max': max(c.values()), 'argmax': max(range(37), key=lambda k: c[k]),
                  'chi_num': round(chi, 2), 'p_num': round(p, 4),
                  'col': dict(cc), 'chi_col': round(chic, 3), 'p_col': round(pc, 4)}
    if label == '10M':
        with open('frequenze-10M.csv', 'w') as f:
            f.write('numero,colore,uscite,atteso,scarto_percento\n')
            e = N / 37
            for k in range(37):
                f.write(f'{k},{col(k)},{c[k]},{e:.1f},{(c[k]-e)/e*100:+.3f}\n')

# chi-square on 1000 blocks of 10k: how often p<0.05
blocks = [pchi(num_test(spins[i:i+10000])[1], 36) for i in range(0, N, 10000)]
out['blocks10k_p_lt_005'] = sum(p < 0.05 for p in blocks) / len(blocks)
out['blocks10k_n'] = len(blocks)

# ritardi: gaps between consecutive occurrences of the same number
last = [None]*37; gaps = Counter(); maxgap = [0]*37
for i, n in enumerate(spins):
    if last[n] is not None:
        g = i - last[n]; gaps[g] += 1
        if g > maxgap[n]: maxgap[n] = g
    last[n] = i
tot = sum(gaps.values()); q = 36/37
bins = [(1,10),(11,37),(38,74),(75,111),(112,185),(186,10**9)]
rit = []
for a, b in bins:
    obs = sum(v for g, v in gaps.items() if a <= g <= b)
    th = q**(a-1) - (q**b if b < 10**9 else 0)
    rit.append([a, b, obs, round(obs/tot*100, 3), round(th*100, 3)])
out['ritardi'] = rit; out['gaps_total'] = tot
out['gap_mean'] = round(sum(g*v for g, v in gaps.items())/tot, 3)
out['maxgap_overall'] = max(maxgap); out['maxgap_min'] = min(maxgap)
# ritardatari: after a number has been absent >= R spins, prob it hits next spin
for R in (37, 74, 111, 185):
    hz_h = sum(v for g, v in gaps.items() if g > R)
    hz_t = sum(v*(g-R) for g, v in gaps.items() if g > R)
    out[f'hazard_after_{R}'] = round(hz_h/hz_t*100, 4)
# color runs (R or N; zero breaks run, zero not counted as run)
runs = Counter(); cur = None; L = 0
for n in spins:
    c = col(n)
    if c == cur and c != 'V': L += 1
    else:
        if cur in ('R','N'): runs[L] += 1
        cur, L = c, 1
if cur in ('R','N'): runs[L] += 1
rt = sum(runs.values()); pr = 18/37
out['runs_total'] = rt
out['runs'] = [[k, runs[k], round(runs[k]/rt*100, 3), round(pr**(k-1)*(19/37)*100, 3)] for k in range(1, 9)]
out['runs_ge'] = [[k, sum(v for g, v in runs.items() if g >= k), round(rt*pr**(k-1), 1)] for k in (10, 12, 15, 18)]
out['run_max'] = max(runs)
# hot/cold next block
hot = cold = 0; B = 1000; nb = 0
for i in range(0, N - 2*B + 1, B):
    c = Counter(spins[i:i+B]); nxt = Counter(spins[i+B:i+2*B])
    h = max(range(37), key=lambda k: c[k]); cl = min(range(37), key=lambda k: c[k])
    hot += nxt[h]; cold += nxt[cl]; nb += 1
out['hotcold'] = {'blocks': nb, 'hot_next_pct': round(hot/(nb*B)*100, 4), 'cold_next_pct': round(cold/(nb*B)*100, 4), 'expected_pct': round(100/37, 4)}
# after 10 same colour in a row, next colour
nxt = Counter(); streak = 0; cur = None
for n in spins:
    c = col(n)
    if streak >= 10 and cur in ('R','N'):
        nxt['same' if c == cur else ('zero' if c == 'V' else 'other')] += 1
    if c == cur and c != 'V': streak += 1
    else: cur, streak = c, 1
out['after10'] = dict(nxt)
json.dump(out, open('results.json', 'w'), indent=1)
print(json.dumps(out)[:3000])
# sanity: chi2 critical values
print('check', round(pchi(50.998, 36), 4), round(pchi(5.991, 2), 4), round(pchi(36, 36), 4))

# --- verifiche aggiuntive: estremi in 500 giri e potenza del test ---
r=random.Random(7)
# extremes in 500 spins
mins=[];maxs=[]
for _ in range(2000):
    c=[0]*37
    for _ in range(500): c[r.randrange(37)]+=1
    mins.append(min(c)); maxs.append(max(c))
mins.sort(); maxs.sort()
print('500: min median',mins[1000],'5-95',mins[100],mins[1900],' max median',maxs[1000],maxs[100],maxs[1900])
# power: number 17 has prob 1/35, others share rest
w=[1/35 if k==17 else (1-1/35)/36 for k in range(37)]
cum=[];s=0
for x in w: s+=x; cum.append(s)
import bisect
for N in (10000,50000,170000):
    det=0;T=60
    for _ in range(T):
        c=[0]*37
        for _ in range(N): c[min(bisect.bisect(cum,r.random()),36)]+=1
        e=N/37; chi=sum((v-e)**2/e for v in c)
        det+= pchi(chi,36)<0.05
    print(N,det/T)
