"""R3-T1. Synthetic library record equivalence classes. Outputs CSV."""
from collections import Counter
from itertools import product


def canonical(values):
    names = {}
    return tuple(names.setdefault(v, len(names)) for v in values)


def correct_count(observations):
    by_evidence = {}
    for symbol, truth in observations:
        by_evidence.setdefault(symbol, Counter())[truth] += 1
    return sum(max(counts.values()) for counts in by_evidence.values())


if __name__ == "__main__":
    partitions = {canonical(v) for v in product(range(4), repeat=4)}
    print("partition,affected,spillover,pair_correct")
    for members in sorted(partitions):
        for i, symbol in enumerate(members):
            spill = sum(x == symbol for j, x in enumerate(members) if i != j)
            sources = [(symbol, "original"), (symbol, "duplicate")]
            print("".join(map(str, members)), i, spill, correct_count(sources), sep=",")
