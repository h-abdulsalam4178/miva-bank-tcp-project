import csv
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from config import official_runs

MATRIX = os.path.join(HERE, "..", "demo_bank", "fault_matrix.csv")
W = [("business_criticality", 0.25), ("security_sensitivity", 0.20),
     ("transaction_impact", 0.25), ("change_relevance", 0.20),
     ("historical_defect_exposure", 0.10)]


def load():
    with open(MATRIX, newline="", encoding="utf-8") as file:
        rows = list(csv.reader(file))
    return {r[0]: [int(x) for x in r[1:-1]] for r in rows[1:]}


def apfd(order, m):
    n = len(order)
    k = len(next(iter(m.values())))
    total = 0
    for bug in range(k):
        for pos, test in enumerate(order, 1):
            if m[test][bug]:
                total += pos
                break
    return 1 - total / (n * k) + 1 / (2 * n)


def ranking(rows):
    scored = sorted(((round(sum(w * r[a] for a, w in W), 6), r["test_case_id"]) for r in rows),
                    key=lambda x: (-x[0], x[1]))
    return [t for _, t in scored]


def mean_sd(v):
    mu = sum(v) / len(v)
    return mu, math.sqrt(sum((x - mu) ** 2 for x in v) / (len(v) - 1))


m = load()
ids = list(m)
llm = [apfd(ranking(r), m) for r in official_runs()]
orig = apfd(ids, m)

random.seed(42)
rnd = []
for _ in range(100):
    o = ids[:]
    random.shuffle(o)
    rnd.append(apfd(o, m))

lm, ls = mean_sd(llm)
rm, rs = mean_sd(rnd)
half = 2.776 * ls / math.sqrt(len(llm))
print("LLM-assisted (5 runs): mean", round(lm, 3), "| SD", round(ls, 3),
      "| 95% CI", round(lm - half, 3), "to", round(lm + half, 3))
print("Random (100 orders):   mean", round(rm, 3), "| SD", round(rs, 3))
print("Original order:", round(orig, 3), "| share of random orders at or below it:",
      round(sum(x <= orig for x in rnd) / len(rnd), 2))
print("Share of random orders at or below each LLM run:",
      [round(sum(x <= v for x in rnd) / len(rnd), 2) for v in llm])

random.seed(2027)
ge = le = 0
trials = 10000
for _ in range(trials):
    vals = []
    for _ in range(len(llm)):
        o = ids[:]
        random.shuffle(o)
        vals.append(apfd(o, m))
    mu = sum(vals) / len(vals)
    ge += mu >= lm
    le += mu <= lm
print("Resampling test, mean of 5 random orders vs LLM mean:",
      "P(random >= LLM) =", round(ge / trials, 3), "| P(random <= LLM) =", round(le / trials, 3),
      "| two-sided p =", round(min(1.0, 2 * min(ge, le) / trials), 3))

gt = sum(a > b for a in llm for b in rnd)
lt = sum(a < b for a in llm for b in rnd)
print("Cliff's delta (LLM vs random):", round((gt - lt) / (len(llm) * len(rnd)), 3),
      "(0 = no difference, 1 = LLM always higher, -1 = always lower)")
print("Standardised difference (LLM mean - random mean) / random SD:", round((lm - rm) / rs, 3))