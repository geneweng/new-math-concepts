"""Check Hamilton cover substitution distance. Run python3 -B substitution.py."""

from mine import VARIABLES, learned_lemma
from verify import bits, cycles, evaluate_graph, exact_cover, read_graph


def routes(n, edges):
    """Start at vertex zero and list spanning cycles as edge masks."""
    adjacency = [0] * n
    ids = {}
    for i, (u, v) in enumerate(edges):
        adjacency[u] |= 1 << v
        adjacency[v] |= 1 << u
        ids[u, v] = ids[v, u] = 1 << i
    return list(cycles(adjacency, ids))


def leq(p, q):
    return all(x <= y for x, y in zip(p, q))


def profile(piece):
    """Compute minimal feasible triples. Return () outside the admissible class."""
    n, edges, ports = piece
    # Closing the piece with a fresh degree-three vertex turns each terminal
    # path into a cycle. The last three bits record its two terminal edges.
    capped = edges + [(n, v) for v in ports]
    full = (1 << len(capped)) - 1
    modes = {}
    for tour in routes(n + 1, capped):
        missing = (full ^ tour) >> len(edges)
        assert missing in (1, 2, 4)
        modes[tour] = missing.bit_length() - 1
    if len(set(modes.values())) < 3:
        return ()
    options = {bit: [tour for tour in modes if tour & bit] for bit in bits(full)}
    if not all(options.values()):
        return ()

    # Edges available in only one mode give inexpensive necessary conditions.
    # The cap's three edges can each be used in two modes.
    exclusive = [0, 0, 0]
    for bit, tours in options.items():
        usable = {modes[t] for t in tours}
        if len(usable) == 1:
            exclusive[usable.pop()] |= bit
    capacity = [max(1, max((t & group).bit_count() for t in modes))
                for group in exclusive]
    minimal = []

    def extend(left, counts):
        lower = tuple(c + ((left & mask).bit_count() + limit - 1) // limit
                      for c, mask, limit in zip(counts, exclusive, capacity))
        if any(leq(p, lower) for p in minimal):
            return
        if not left:
            minimal[:] = [p for p in minimal if not leq(counts, p)]
            minimal.append(counts)
            return
        # Cover all three joining edges early, then branch on the rarest edge.
        pivot = min(bits(left & (7 << len(edges)) or left), key=lambda b: len(options[b]))
        for tour in sorted(options[pivot], key=lambda t: -(left & t).bit_count()):
            new = list(counts)
            new[modes[tour]] += 1
            extend(left & ~tour, tuple(new))

    extend(full, (0, 0, 0))
    return tuple(sorted(minimal))


def glue(pieces, links, boundary):
    """Join disjoint pieces. A port is addressed by (piece index, port index)."""
    n, edges, ends = 0, [], {}
    for i, (size, internal, ports) in enumerate(pieces):
        edges.extend((u + n, v + n) for u, v in internal)
        ends.update({(i, j): n + v for j, v in enumerate(ports)})
        n += size
    edges.extend((ends.pop(a), ends.pop(b)) for a, b in links)
    ports = tuple(ends.pop(a) for a in boundary)
    assert not ends
    return n, edges, ports


def join(left, right):
    links = [((0, i), (1, i)) for i in range(3)]
    n, edges, _ = glue([left, right], links, [])
    return n, edges


def direct(left, right):
    """Solve on the entire joined graph without using either profile."""
    n, edges = join(left, right)
    return exact_cover(n, len(edges), routes(n, edges))


def cost(P, Q):
    return min(sum(map(max, p, q)) for p in P for q in Q)


def penalty(P, Q):
    """Largest increase over admissible partners when replacing P by Q."""
    return max(min(sum(max(0, y-x) for x, y in zip(p, q)) for q in Q) for p in P)


def distance(P, Q):
    return max(penalty(P, Q), penalty(Q, P))


def block(d):
    """Force at least d omissions of port 0, subject to two modes being used."""
    if d == 0:
        return 3, [(0, 1), (1, 2), (0, 2)], (0, 1, 2)
    r = 2
    while r * (r-1) // 2 < d:
        r += 1
    # X = 0..r-1, Y = r..2r-1. List the cycle edges first for d >= 3.
    pairs = [(i, i+1) for i in range(r-1)]
    if r >= 3:
        pairs.append((0, r-1))
    pairs += [(i, j) for j in range(r) for i in range(j) if (i, j) not in pairs]
    cross = [(i, j) for i in range(r) for j in range(r, 2*r)]
    return 2*r, pairs[:d] + cross, (0, r, r+1)


def probe(vector):
    # At each triangle vertex, port 0 points to the exterior.
    return glue([block(d) for d in vector],
                [((i, 1), ((i+1) % 3, 2)) for i in range(3)],
                [(i, 0) for i in range(3)])


def catalogue():
    """One actual representative per distinct profile on 3 to 5 vertices."""
    reps = {}
    admissible = 0
    with open("data/connected.g6", encoding="ascii") as f:
        for code in f.read().splitlines():
            n, edges = read_graph(code)
            if n > 5:
                continue
            for a in range(n):
                for b in range(n):
                    for c in range(n):
                        if len({a, b, c}) != 3:
                            continue
                        piece = n, edges, (a, b, c)
                        P = profile(piece)
                        if P:
                            admissible += 1
                            reps.setdefault(P, piece)
    print("Admissible ordered terminal assignments:", admissible)
    assert admissible == 312
    return reps


def check_paths(piece, strings, expected):
    """Check the explicit unordered path certificates in Section 6 (single-digit vertices)."""
    n, edges, ports = piece
    required = {frozenset(edge) for edge in edges}
    covered = set()
    counts = [0, 0, 0]
    for string in strings:
        path = list(map(int, string))
        assert sorted(path) == list(range(n))
        ends = {path[0], path[-1]}
        assert ends <= set(ports)
        omitted, = set(ports) - ends
        counts[ports.index(omitted)] += 1
        covered.update(frozenset(pair) for pair in zip(path, path[1:]))
    assert covered == required and tuple(counts) == expected


def main():
    if not __debug__:
        raise RuntimeError("Run without -O to enable the checks.")
    F = (*read_graph("DU{"), (0, 1, 2))
    G = (*read_graph("DU{"), (1, 0, 2))
    R = (*read_graph("DV{"), (0, 1, 3))
    P, Q, T = map(profile, (F, G, R))
    print("F, G, R:", P, Q, T)
    assert P == ((1, 1, 0), (2, 0, 1))
    assert Q == ((0, 2, 1), (1, 1, 0))
    assert T == ((0, 1, 3), (1, 0, 2), (2, 0, 1))
    assert direct(F, R) == cost(P, T) == 3
    assert direct(G, R) == cost(Q, T) == 4
    assert penalty(P, Q) == penalty(Q, P) == 1

    # With this alternative partner even the original numerical bounds agree.
    S = (*read_graph("ETzw"), (3, 1, 4))
    check_paths(F, ["13402", "03142"], (1, 1, 0))
    check_paths(F, ["13402", "14302", "02431"], (2, 0, 1))
    check_paths(G, ["13402", "03142", "03142", "02431"], (2, 1, 1))
    paths = ["150324", "153204", "302541"]
    check_paths(S, paths, (2, 0, 1))
    check_paths(S, paths + ["302514"], (2, 1, 1))
    assert profile(S) == ((0, 1, 2), (1, 0, 2), (1, 2, 1), (2, 0, 1))
    lemma = dict(zip(VARIABLES, learned_lemma()))
    for piece, expected in [(F, 3), (G, 4)]:
        result = evaluate_graph(*join(piece, S), lemma)
        n, degree, bound, optimum, repeat, refined, _, _ = result
        print(n, "vertices. Bounds:", degree, bound, repeat, refined, "Exact:", optimum)
        assert degree == bound == repeat == refined == 3
        assert optimum == cost(profile(piece), profile(S)) == expected

    for d in range(1, 7):
        assert profile(block(d)) == ((d, 0, 1), (d, 1, 0))

    reps = catalogue()
    profiles = list(reps)
    assert len(profiles) == 45
    print("Distinct profiles:", len(profiles))
    checked = 0
    for i, left in enumerate(profiles):
        for right in profiles[i:]:
            assert direct(reps[left], reps[right]) == cost(left, right)
            checked += 1
    print("Direct whole-graph checks:", checked)

    # Independently enumerate paths in actual probe graphs, not only their blocks.
    vectors = {p for P in reps for p in P}
    assert len(vectors) == 19
    for p in sorted(vectors):
        assert profile(probe(p)) == (p,), p
    print("Singleton probe profiles:", len(vectors))
    for left in reps:
        for right in reps:
            worst = max(cost(right, (p,)) - cost(left, (p,)) for p in vectors)
            assert worst == penalty(left, right)
    print("Ordered substitution checks:", len(reps)**2)


if __name__ == "__main__":
    main()
