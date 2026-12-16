import random, statistics
def greedy_min(q,nmem,design):
    if design=='line':
        pool=[(a,b) for a in range(q) for b in range(q)][:nmem]
        cells={i:frozenset((x,(i[0]+i[1]*x)%q) for x in range(q)) for i in pool}
    else:
        pool=list(range(nmem))
        cells={i:frozenset((x,random.randrange(q)) for x in range(q)) for i in pool}
    best=99
    for v in pool:
        need=set(cells[v]); used=0; ok=True
        others=[o for o in pool if o!=v]
        while need:
            o=max(others,key=lambda o:len(cells[o]&need))
            g=cells[o]&need
            if not g: ok=False;break
            need-=g; used+=1
        if ok: best=min(best,used)
    return best
for q,n in ((7,49),(11,121)):
    for d in ('line','rand'):
        r=[greedy_min(q,n,d) for _ in range(30)]
        print(f"q={q} members={n} {d}: min captures to fool some verifier (greedy upper bound): min={min(r)} median={statistics.median(r)}")
