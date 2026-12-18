import random, sys
def run(q, trials=20000):
    lines = [(a,b) for a in range(q) for b in range(q)]
    pts = {L: frozenset((x,(L[0]+L[1]*x)%q) for x in range(q)) for L in lines}
    out = {}
    for m in [1,2,3,4,5,6,7,8,10,12,15,20,25,30]:
        if m >= len(lines): break
        tot = 0.0; anyf = 0
        for _ in range(trials):
            cap = random.sample(lines, m)
            cov = set().union(*(pts[c] for c in cap))
            capset = set(cap)
            f = sum(1 for L in lines if L not in capset and pts[L] <= cov)
            tot += f/(len(lines)-m); anyf += (f>0)
        out[m] = (tot/trials, anyf/trials)
    return out
for q in (5,7):
    print("q=%d members=%d letters/device=%d keys/member=%d" % (q, q*q, q*q, q))
    for m,(frac,p) in run(q).items():
        print("  captured=%2d  avg forgeable honest members=%5.1f%%  P(any forgeable)=%5.1f%%" % (m, 100*frac, 100*p))
