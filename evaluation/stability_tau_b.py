import itertools
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import official_runs

WEIGHTS = [("business_criticality", 0.25), ("security_sensitivity", 0.20),
           ("transaction_impact", 0.25), ("change_relevance", 0.20),
           ("historical_defect_exposure", 0.10)]


def scores(rows):
    return {r["test_case_id"]: round(sum(w * r[n] for n, w in WEIGHTS), 6) for r in rows}


def tau_b(a, b):
    conc = disc = tied_a = tied_b = 0
    for x, y in itertools.combinations(sorted(a), 2):
        da, db = a[x] - a[y], b[x] - b[y]
        if da == 0 and db == 0:
            continue
        if da == 0:
            tied_a += 1
        elif db == 0:
            tied_b += 1
        elif da * db > 0:
            conc += 1
        else:
            disc += 1
    return (conc - disc) / math.sqrt((conc + disc + tied_a) * (conc + disc + tied_b))





runs = [scores(r) for r in official_runs()]
pairs = list(itertools.combinations(range(len(runs)), 2))
for name, fn in [("tau-b (standard)", tau_b)]:
    vals = [fn(runs[i], runs[j]) for i, j in pairs]
    mean = sum(vals) / len(vals)
    sd = math.sqrt(sum((v - mean) ** 2 for v in vals) / (len(vals) - 1))
    print(name, "| mean", round(mean, 3), "| SD", round(sd, 3),
          "| min", round(min(vals), 3), "| max", round(max(vals), 3))

print()
print("Pairwise tau-b matrix (rows and columns are runs 1 to 5)")
for i in range(len(runs)):
    print(" ".join("1.000" if i == j else f"{tau_b(runs[i], runs[j]):.3f}" for j in range(len(runs))))