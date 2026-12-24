import numpy as np
import pandas as pd

FILE = "JSP_dataset.xlsx"
POP, GENERATIONS = 50, 500
CROSSOVER, MUTATION = 0.8, 0.01
SEED_WITH_RULES = True          # False = random start, as in the thesis
rng = np.random.default_rng(1)

# 1) data: one row per item
times = pd.read_excel(FILE, sheet_name="Processing Time", index_col=0).values.tolist()
weight, due = pd.read_excel(FILE, sheet_name="Priority and Due date", index_col=0).values.T.tolist()
N, M = len(times), len(times[0])


# 2) score a sequence: each item appears M times, once per step
def score(seq):
    item_free, machine_free, step = [0] * N, [0] * M, [0] * N
    for i in seq:
        m = step[i]
        end = max(item_free[i], machine_free[m]) + times[i][m]
        item_free[i] = machine_free[m] = end
        step[i] += 1
    twet = sum(max(d - c, 0) / w + max(c - d, 0) * w
               for c, w, d in zip(item_free, weight, due))
    return twet, max(item_free)


# 3) genetic operators
def repair(seq):
    """Swap surplus items for missing ones, so each appears exactly M times."""
    count = np.bincount(seq, minlength=N)
    missing = [i for i in range(N) for _ in range(M - count[i])]
    for pos, i in enumerate(seq):
        if count[i] > M:
            count[i] -= 1
            seq[pos] = missing.pop()
    return seq


def crossover(a, b):
    a, b = a.copy(), b.copy()
    if rng.random() < CROSSOVER:
        lo, hi = sorted(rng.choice(N * M, 2, replace=False))
        a[lo:hi], b[lo:hi] = b[lo:hi].copy(), a[lo:hi].copy()
    return repair(a), repair(b)


def mutate(seq):
    if rng.random() < MUTATION:
        pos = rng.choice(N * M, round(N * M * 0.01), replace=False)
        seq[pos] = np.roll(seq[pos], -1)
    return seq


# 4) selection: best fronts first, then the most spread-out solutions
def select(scores, size):
    f = np.array(scores)
    left, chosen = np.arange(len(f)), []
    while len(chosen) < size:
        g = f[left]
        no_worse = (g[:, None] <= g[None]).all(2)
        better = (g[:, None] < g[None]).any(2)
        front = left[~(no_worse & better).any(0)]
        crowd = np.zeros(len(front))
        for k in range(2):
            order = np.argsort(f[front, k])
            v = f[front, k][order]
            crowd[order[[0, -1]]] = np.inf
            if v[-1] > v[0]:
                crowd[order[1:-1]] += (v[2:] - v[:-2]) / (v[-1] - v[0])
        chosen += front[np.argsort(-crowd)].tolist()
        left = np.setdiff1d(left, front)
    return chosen[:size]


# 5) run
pop = [rng.permutation(N * M) % N for _ in range(POP)]
if SEED_WITH_RULES:
    rules = [lambda i: (due[i], times[i][2]),       # earliest due date
             lambda i: times[i][2],                 # shortest time at step 3
             lambda i: times[i][2] / weight[i]]     # the same, weighted by priority
    for k, rule in enumerate(rules):
        pop[k] = np.repeat(sorted(range(N), key=rule), M)
        print("rule", k + 1, "TWET %.0f, makespan %.0f" % score(pop[k].tolist()))
scores = [score(s.tolist()) for s in pop]

for _ in range(GENERATIONS):
    children = []
    for a, b in zip(pop[::2], pop[1::2]):
        children += [mutate(c) for c in crossover(a, b)]
    pop += children
    scores += [score(s.tolist()) for s in children]
    keep = select(scores, POP)
    pop, scores = [pop[i] for i in keep], [scores[i] for i in keep]

for twet, makespan in sorted({(round(t), round(c)) for t, c in scores}):
    print(f"TWET {twet:,}  makespan {makespan:,}")
