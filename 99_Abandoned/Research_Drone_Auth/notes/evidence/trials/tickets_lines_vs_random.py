import random
def trial(q, m_cap, design, nmem=None):
    # member = choice of one cell per column
    if design=='line':
        pool=[(a,b) for a in range(q) for b in range(q)]
        mem=lambda ab:[(x,(ab[0]+ab[1]*x)%q) for x in range(q)]
        ids=random.sample(pool,min(len(pool),nmem or len(pool)))
        cells={i:mem(i) for i in ids}
    else:
        ids=list(range(nmem))
        cells={i:[(x,random.randrange(q)) for x in range(q)] for i in ids}
    cap=random.sample(ids,m_cap); covered=set()
    for c in cap: covered.update(cells[c])
    honest=[i for i in ids if i not in cap]
    f=sum(1 for i in honest if all(c in covered for c in cells[i]))
    return f/len(honest), f>0
def run(q,nmem,trials=20000):
    print(f"q={q}, members={nmem}")
    print("captured | lines: frac / P(any) | random SKIT-style: frac / P(any)")
    for m in (2,3,4,5,6,7,8,10):
        r={}
        for d in ('line','rand'):
            s=0;a=0
            for _ in range(trials):
                fr,an=trial(q,m,d,nmem); s+=fr; a+=an
            r[d]=(100*s/trials,100*a/trials)
        print(f"{m:8d} | {r['line'][0]:5.1f}% / {r['line'][1]:5.1f}% | {r['rand'][0]:5.1f}% / {r['rand'][1]:5.1f}%")
run(7,49)
