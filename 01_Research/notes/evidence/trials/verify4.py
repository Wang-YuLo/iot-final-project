"""Check the bulletin census by integer enumeration and an alternate digest calculation."""
import csv
from pathlib import Path
from hashlib import sha256
from collections import Counter, defaultdict
import json

folder = Path(__file__).resolve().parent
meta = json.loads((folder / 'R4.run.json').read_text())
for line in meta['platform_and_sha256'][1:]:
    file, reference = line.split()
    assert sha256((folder / Path(file).name).read_bytes()).hexdigest() == reference
rows = list(csv.DictReader((folder / 'R4.csv').read_text().splitlines()))
expected = {format(number, '05b') for number in range(32)}
assert len(rows) == 32 and {row['prefix'] + row['actual'] for row in rows} == expected


def digest_pair(number):
    a, b, c, d = [bytes([digit]) for digit in format(number, '04b').encode()]
    h = lambda x: sha256(x).digest()
    return h(a+b+c+d).hex(), h(h(h(h(a)+b)+c)+d).hex()


counts = Counter()
views = defaultdict(set)
changed = defaultdict(set)
for row in rows:
    n = int(row['prefix'], 2)
    refs = row['archive_ref'], row['linked_ref']
    views[n].add(refs)
    assert refs == digest_pair(n)
    edits = digest_pair(n ^ 4)
    for i, method in enumerate(['archive', 'linked']):
        observed = int(row[method+'_edit_detected'])
        assert observed == (refs[i] != edits[i])
        if observed:
            changed[method].add(n)
        answer = row[method+'_answer']
        assert int(answer) == n % 2
        counts[method] += answer == row['actual']
    counts['informed'] += row['informed'] == row['actual']
    counts['disagree'] += row['archive_answer'] != row['linked_answer']
assert len(views) == 16 and all(len(v) == 1 for v in views.values())
assert counts == dict(archive=16, linked=16, informed=32, disagree=0)
assert all(changed[m] == set(range(16)) for m in ['archive','linked'])
print('R4-T1 identical paired views:', len(views), '/16 per representation')
print('Out of 32 worlds:', sorted(counts.items()))
print('Distinct histories with edit detected:', {m:len(s) for m,s in changed.items()})
