"""Exhaustive small graph checks. Run from the repository root, without -O."""
from mine import VARIABLES, learned_lemma

INF = float("inf")


def read_graph(code):
    """Decode the order < 63 form of graph6, in column order."""
    n = ord(code[0]) - 63
    stream = iter("".join(format(ord(c) - 63, "06b") for c in code[1:]))
    assert 3 <= n <= 8 and len(code) == 1 + (n*(n-1) + 11)//12
    return n, [(i, j) for j in range(n) for i in range(j) if next(stream) == "1"]


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask -= bit


def components(adj, remaining):
    count = 0
    while remaining:
        frontier = remaining & -remaining
        count += 1
        while frontier:
            remaining ^= frontier
            neighbors = 0
            for b in bits(frontier):
                neighbors |= adj[b.bit_length() - 1]
            frontier = neighbors & remaining
    return count


def cycles(adj, ids):
    """Edge masks of all unoriented Hamilton cycles, started at vertex 0."""
    def extend(last, remaining, used, first):
        if not remaining:
            if last > first and adj[last] & 1:
                yield used | ids[last, 0]
            return
        for bit in bits(adj[last] & remaining):
            v = bit.bit_length() - 1
            yield from extend(v, remaining ^ bit, used | ids[last, v], first or v)

    yield from extend(0, (1 << len(adj)) - 2, 0, 0)


def exact_cover(n, m, tours):
    """Search by increasing size, independent of the proposed cut bound."""
    choices = {1 << i: [] for i in range(m)}
    for tour in tours:
        for bit in bits(tour):
            choices[bit].append(tour)
    if not all(choices.values()):
        return INF
    failed = {}

    def feasible(left, k):
        if not left:
            return True
        if left.bit_count() > k*n or failed.get(left, -1) >= k:
            return False
        pivot = min(bits(left), key=lambda b: len(choices[b]))
        children = {left & ~tour for tour in choices[pivot]}
        for rest in sorted(children, key=int.bit_count):
            if feasible(rest, k - 1):
                return True
        failed[left] = k
        return False

    return next(k for k in range(1, m + 1) if feasible((1 << m) - 1, k))


def ceiling(a, b):
    return (a + b - 1) // b


def needed(demand, capacity):
    if capacity < 0 or (capacity == 0 and demand > 0):
        return INF
    return ceiling(demand, capacity) if capacity else 0


def evaluate(code, lemma):
    n, edges = read_graph(code)
    return evaluate_graph(n, edges, lemma)


def evaluate_graph(n, edges, lemma):
    """Compare the counting bounds with the exact cover on a connected graph."""
    full = (1 << n) - 1
    adj = [0] * n
    ids = {}
    for i, (u, v) in enumerate(edges):
        adj[u] |= 1 << v
        adj[v] |= 1 << u
        ids[u, v] = ids[v, u] = 1 << i
    assert components(adj, full) == 1
    tours = list(cycles(adj, ids))
    optimum = exact_cover(n, len(edges), tours)
    degree = ceiling(max(a.bit_count() for a in adj), 2)
    bound = repeat = degree
    forced = sum(1 << i for i, (u, v) in enumerate(edges)
                 if 2 in (adj[u].bit_count(), adj[v].bit_count()))
    refined = degree
    for v in range(n):
        incident = sum(1 << i for i, edge in enumerate(edges) if v in edge)
        count = (incident & forced).bit_count()
        refined = max(refined, needed(adj[v].bit_count() - count, 2 - count))
    # On a cycle p = d = 0. Only coefficients of s,c,e may remain.
    assert all(lemma[x] == 0 for x in VARIABLES if x not in ("s", "c", "e", "p", "d"))
    assert lemma["e"] == -1
    split = False
    for subset in range(1, full):
        s = subset.bit_count()
        c = components(adj, full ^ subset)
        cap = lemma["s"]*s + lemma["c"]*c
        inside = sum(1 << i for i, (u, v) in enumerate(edges)
                     if subset & (1 << u) and subset & (1 << v))
        m = inside.bit_count()
        assert all((tour & inside).bit_count() <= cap for tour in tours)
        bound = max(bound, needed(m, cap))
        count = (inside & forced).bit_count()
        refined = max(refined, needed(m - count, cap - count))
        t = n - s
        if c == t:
            # The complement T is independent. Every extra incidence at T
            # must be paired with an extra incidence at its neighbors.
            neighbors = 0
            for bit in bits(full ^ subset):
                neighbors |= adj[bit.bit_length() - 1]
            gap = neighbors.bit_count() - t
            diff = sum(adj[b.bit_length() - 1].bit_count() for b in bits(neighbors)) - (len(edges) - m)
            repeat = max(repeat, needed(diff, 2 * gap))
        if c == t and len(edges) == m + s*t and m == s*(s-1)//2:
            split = True
            assert optimum == (ceiling(m, s - t) if s > t else INF)
    assert degree <= bound <= refined <= optimum and degree <= repeat <= optimum
    multipartite = all(adj[i] == adj[j] or adj[i] & (1 << j)
                       for i in range(n) for j in range(i))
    return n, degree, bound, optimum, repeat, refined, split, multipartite


def main():
    lemma = dict(zip(VARIABLES, learned_lemma()))
    results = []
    for path, expected in [("data/connected.g6", 994), ("data/test8.g6", 11117)]:
        with open(path, encoding="ascii") as f:
            codes = f.read().splitlines()
        assert len(codes) == len(set(codes)) == expected
        results.extend((code, *evaluate(code, lemma)) for code in codes)
    print("n total finite degree_exact improved bound_exact ruled_out split multipartite mp_gaps")
    print("  repeat_exact bound_wins repeat_wins joint_exact refined_exact refined_joint_exact [finite only]")
    for n in [3, 4, 5, 6, 7, 8, None]:
        rows = [row[2:] for row in results if n in (row[1], None)]
        indicators = [
            (o < INF, o == d, d < b and o < INF, b == o < INF, b == INF,
             sp, mp, mp and b != o, r == o < INF, r < b and o < INF,
             b < r and o < INF, max(r, b) == o < INF, f == o < INF, max(r, f) == o < INF)
            for d, b, o, r, f, sp, mp in rows
        ]
        counts = [sum(col) for col in zip(*indicators)]
        print(n or "all", len(rows), *counts[:8])
        print("  ", *counts[8:])
    print("First examples (graph6, degree, bound, optimum, repeat, refined, edges)")
    for message, predicate in [
        ("strict improvement", lambda d, b, o, r, f: d < b <= o < INF),
        ("finite gap", lambda d, b, o, r, f: b < o < INF),
        ("missed impossibility", lambda d, b, o, r, f: b < o == INF),
        ("stronger than repeat", lambda d, b, o, r, f: r < b <= o < INF),
        ("weaker than repeat", lambda d, b, o, r, f: b < r <= o < INF),
        ("remaining gap", lambda d, b, o, r, f: max(r, f) < o < INF),
    ]:
        examples = ((code, d, b, o, r, f, read_graph(code)[1])
                    for code, _, d, b, o, r, f, _, _ in results if predicate(d, b, o, r, f))
        print(message, next(examples, None))


if __name__ == "__main__":
    main()
