"""Alternate count, exact row checks, fixed Python commands in README."""
import csv
from collections import Counter
from itertools import product
from pathlib import Path
from math import comb
from hashlib import sha256
import json

folder = Path(__file__).resolve().parent
meta = json.loads((folder/'R3.run.json').read_text())
for line in meta['platform_and_sha256'][1:]:
    filename, value = line.split()
    assert sha256((folder/Path(filename).name).read_bytes()).hexdigest() == value
rows = list(csv.DictReader((folder/'R3.csv').read_text().splitlines()))
# Independent enumeration by restricted growth strings
domain = {''.join(v) for v in product('0123', repeat=4)
          if v[0]=='0' and all(int(v[i]) <= int(max(v[:i]))+1 for i in range(1, 4))}
assert len(domain) == 15
assert len(rows) == 60
assert {(r['partition'], int(r['affected'])) for r in rows} == set(product(domain, range(4)))
counts = Counter()
for row in rows:
    seq, i = row['partition'], int(row['affected'])
    s, u = int(row['spillover']), int(row['pair_correct'])
    # An equal observation must receive the same answer in both worlds.
    best = max(sum(guess == label for label in [0, 1]) for guess in [0, 1])
    assert seq.count(seq[i])-1 == s and u == best == 1
    counts[s] += 1
    if seq == '0000':
        assert s == 3
    if seq == '0123':
        assert s == 0
bell = [1, 1, 2, 5]
assert counts == {s: 4*comb(3, s)*bell[3-s] for s in range(4)}
print("R3-T1 controls 4/4 each. pair_correct=1 for all 60 pairs.")
print("S distribution", sorted(counts.items()))
print("Zero spillover and ambiguous origin:", counts[0], "of", len(rows))
