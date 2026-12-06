#!/usr/bin/env python3
"""Reconcile two company registers. stdlib only.  usage: match.py A.csv B.csv out.csv"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recon
from recon import *
recon.CAP.update(p=60, s=60, m=60)
M = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'model.json')))
W, B0 = M['w'], M['b']
TH = 0.5

def score(f):
    ns, eq, pref, jur, cf, d, rf, af = f
    x = (ns, ns**2, ns**3, eq, pref, jur, cf == 1, cf == 0.9, cf == 0.5, cf == -1, d == 1, d == 0.4, d == -1,
         rf == 1, rf == -1, af == 1, af == -1, (d == 1) * (cf > 0), (ns < 0.3) * (d == 1) * (cf > 0))
    z = B0 + sum(w * v for w, v in zip(W, x))
    return 1 / (1 + math.exp(-z)) if z > -30 else 0.0

def run(pa, pb, out):
    PA = prep(load(pa)); PB = prep(load(pb))
    cand = candidates(PA, PB)
    pairs = []
    for i, s in enumerate(cand):
        a = PA[i]; scored = []
        for j in s:
            b = PB[j]
            if a['jur'] and b['jur'] and a['jur'] != b['jur']: continue
            f = feats(a, b)
            p = score(f)
            if p >= TH: scored.append((p, j))
        if not scored: continue
        scored.sort(reverse=True)
        pairs.append((i, scored[0][1], scored[0][0]))
        for p, j in scored[1:]:
            if p >= 0.9 and p >= scored[0][0] - 0.05: pairs.append((i, j, p))
    with open(out, 'w', newline='') as f:
        for i, j, p in pairs: f.write(f"{PA[i]['id']},{PB[j]['id']}\n")
    return len(pairs)

if __name__ == '__main__':
    print(run(*sys.argv[1:4]), 'pairs written')
