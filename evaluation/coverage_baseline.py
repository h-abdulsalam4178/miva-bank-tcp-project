import csv
import dis
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "demo_bank")))
import bank as bank_module
from tests_suite import TESTS, build_bank

BANK_FILE = os.path.normcase(os.path.abspath(bank_module.__file__))
MATRIX = os.path.join(HERE, "..", "demo_bank", "fault_matrix.csv")


def executable_lines(path):
    with open(path, encoding="utf-8") as file:
        code = compile(file.read(), path, "exec")
    lines, stack = set(), [code]
    while stack:
        c = stack.pop()
        lines.update(ln for _, ln in dis.findlinestarts(c) if ln)
        stack.extend(k for k in c.co_consts if isinstance(k, types.CodeType))
    return lines


def covered_by(test_function):
    bank = build_bank(())
    hit = set()

    def tracer(frame, event, arg):
        if os.path.normcase(os.path.abspath(frame.f_code.co_filename)) != BANK_FILE:
            return None
        if event in ("call", "line"):
            hit.add(frame.f_lineno)
        return tracer

    sys.settrace(tracer)
    try:
        test_function(bank)
    finally:
        sys.settrace(None)
    return hit


def load_matrix():
    with open(MATRIX, newline="", encoding="utf-8") as file:
        rows = list(csv.reader(file))
    return {r[0]: [int(x) for x in r[1:-1]] for r in rows[1:]}


def apfd(order, m):
    n, k, total = len(order), len(next(iter(m.values()))), 0
    for bug in range(k):
        for pos, test in enumerate(order, 1):
            if m[test][bug]:
                total += pos
                break
    return 1 - total / (n * k) + 1 / (2 * n)


def rate(order, m, k):
    bugs = len(next(iter(m.values())))
    return sum(any(m[t][b] for t in order[:k]) for b in range(bugs)) / bugs


exe = executable_lines(BANK_FILE)
cov = {tid: covered_by(fn) & exe for tid, _, _, fn in TESTS}
union = set().union(*cov.values())
print("Executable lines:", len(exe), "| covered by the whole suite:", len(union),
      "(%.1f%%)" % (100 * len(union) / len(exe)))

ids = sorted(cov)
total_order = sorted(ids, key=lambda t: (-len(cov[t]), t))

additional, remaining, seen = [], ids[:], set()
while remaining:
    best = max(remaining, key=lambda t: (len(cov[t] - seen), -ids.index(t)))
    if len(cov[best] - seen) == 0 and seen:
        seen = set()
        continue
    additional.append(best)
    seen |= cov[best]
    remaining.remove(best)

m = load_matrix()
for name, order in [("Total coverage", total_order), ("Additional coverage", additional)]:
    print()
    print(name, "| first 8:", order[:8])
    print("  APFD:", round(apfd(order, m), 3), "| faults found after 3, 6, 15 tests:",
          [round(rate(order, m, k), 2) for k in (3, 6, 15)])