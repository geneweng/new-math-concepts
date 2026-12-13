"""Search a finite proof language for one reusable counting lemma (Python 3.10+)."""

# An atom asserts that its linear form is nonnegative. Equalities are oriented
# in advance. The trusted side conditions are described in PROOFS.md.
VARIABLES = "n m s e f b h c p d k 1".split()
ZERO = (0,) * len(VARIABLES)


def form(**coefficients):
    assert coefficients.keys() <= set(VARIABLES)
    return tuple(coefficients.get(x, 0) for x in VARIABLES)


def plus(a, b):
    return tuple(x + y for x, y in zip(a, b))


def show(v):
    parts = []
    for x, a in zip(VARIABLES, v):
        if a:
            parts.append(("+ " if a > 0 else "- ") + (str(abs(a)) if abs(a) > 1 else "") + x)
    return " ".join(parts).removeprefix("+ ") + " >= 0"


ONE = form(**{"1": 1})
ATOMS = {
    "edges": form(e=1, f=1, b=1, m=-1),
    "degrees": form(s=2, d=-1, e=-2, b=-1),
    "forest": form(n=1, s=-1, f=-1, h=-1),
    "paths": form(p=1, n=-1, m=1),
    "spanning": form(h=1, c=-1),
    "internal": form(e=1),
    "deficit": form(d=1),
    "two_ends": form(d=1, **{"1": -2}),
    "cycle": form(p=-1),
    "path": plus(ONE, form(p=-1)),
    "cover": form(k=1, p=-1),
    "tight0": form(c=1, s=-1),
    "tight1": form(c=1, s=-1, **{"1": -1}),
}

# Only goals and applicable facts, no supplied proof traces or target lemma.
GENERAL = "edges degrees forest paths spanning internal deficit".split()
TASKS = {
    "cycle": ("cycle", form(s=1, c=-1)),
    "path": ("path", plus(ONE, form(s=1, c=-1))),
    "both endpoints": ("path two_ends", form(s=1, c=-1, **{"1": -1})),
    "path cover": ("cover", form(s=1, k=1, c=-1)),
    "tight cycle": ("cycle tight0", form(e=-1)),
    "tight path": ("path tight1", form(e=-1)),
}


def subsets(names):
    """Enumerate sums, with each source usable once."""
    if not names:
        yield frozenset(), ZERO
        return
    head, *tail = names
    for chosen, value in subsets(tail):
        yield chosen, value
        yield chosen | {head}, plus(ATOMS[head], value)


def search():
    proofs = {}
    for title, (specific, goal) in TASKS.items():
        valid = [p for p, v in subsets(GENERAL + specific.split()) if v == goal]
        proofs[title] = min(valid, key=lambda p: (len(p), sorted(p)))
    return proofs


def price(proofs, lemma=frozenset()):
    # One byte per fact/reference and one terminator per definition or proof.
    return (len(lemma) + 1 if lemma else 0) + sum(
        1 + len(p) - (len(lemma) - 1 if lemma and lemma <= p else 0)
        for p in proofs.values()
    )


def rank(proofs):
    results = []
    # Search all subproofs of the flat proofs, including special-case lemmas.
    seen = set()
    for proof in proofs.values():
        for lemma, v in subsets(sorted(proof)):
            if len(lemma) < 2 or lemma in seen or v == ZERO:
                continue
            seen.add(lemma)
            uses = sum(lemma <= p for p in proofs.values())
            if uses >= 2:
                results.append((price(proofs, lemma), -uses, sorted(lemma), v))
    return sorted(results)


def learned_lemma():
    return rank(search())[0][-1]


if __name__ == "__main__":
    proofs = search()
    for name, p in proofs.items():
        print(f"{name:16} {len(p)}   {' '.join(sorted(p))}")
    candidates = rank(proofs)
    print(f"\n{len(candidates)} reusable subproofs. Top 5 (bytes, uses, lemma)")
    for size, neg_uses, names, value in candidates[:5]:
        print(size, -neg_uses, show(value), sorted(names))
    classical = frozenset(GENERAL)
    print("flat / drop e,d / best:", price(proofs), price(proofs, classical), candidates[0][0])
    print("Leave one out (learned without that proof, then applied to it)")
    for title, proof in proofs.items():
        rest = {n: p for n, p in proofs.items() if n != title}
        _, _, atoms, lemma = rank(rest)[0]
        print(f"{title:16} {show(lemma):24} applicable={set(atoms) <= proof}")
    print("Ablation: remove both tight-set tasks")
    base = {name: p for name, p in proofs.items() if not name.startswith("tight")}
    size, _, _, lemma = rank(base)[0]
    print(price(base), "->", size, show(lemma))
