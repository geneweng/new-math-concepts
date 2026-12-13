# What does it cost to replace part of a graph?

**Hamilton Cover Substitution Distance (HCSD)** · [Read the preprint](output/pdf/hamilton-cover-substitution-distance.pdf) · [Source and build instructions](paper/)

Two pieces of a graph can agree on every cheapest way to cover their edges and still behave differently when attached to the same partner. The difference can come from a locally more expensive option. It may be the only option that lets both sides finish at the same time.

I propose measuring the largest change in the minimum number of Hamilton cycles needed to cover all edges when one piece replaces another. The main result below turns a comparison over infinitely many partners into a calculation on two finite lists. Its key step is a construction of actual simple graphs that test each entry in a list. The [literature comparison](#related-work-and-novelty) identifies the parts with clear precedents.

**中文摘要。** 两块图单独覆盖时，最优代价和全部最优连接方式都可能相同。接到同一块外部图上，一块却需要多用一个哈密顿圈。这里提出“哈密顿圈覆盖替换距离”，用所有允许的外部图中最大的代价差来衡量两块图的区别。下文证明，只要记录有限个互不支配的三元组，就能精确计算这个距离。关键在于，能为每个三元组构造一张真实的简单图，检验它能否被安全地删去。

## The experiment that motivates it

Join two disjoint graphs by three edges between corresponding marked vertices. Call these edges 1, 2 and 3. A Hamilton cycle visits every vertex once, so it must cross between the pieces a positive even number of times. There are only three joining edges. **Each cycle uses exactly two and skips one.**

For example, $(2,0,1)$ describes three cycles. Two skip edge 1 and one skips edge 3. Each side of the join must agree on these counts. If the left side needs an extra cycle of a type the right side already needs, the two needs can be met by a single cycle.

Here are two pieces $F$ and $G$ that differ only in the order of their first two marked vertices. They can both be covered locally by two paths with counts $(1,1,0)$. This is the only cheapest triple for either piece. Attach the same six-vertex piece $S$ to each.

| Measurement | $F$ joined to $S$ | $G$ joined to $S$ |
|---|---:|---:|
| Maximum degree bound | 3 | 3 |
| Including the internal edge bound | 3 | 3 |
| Maximum degree and repeat incidence bound | 3 | 3 |
| Internal edge and degree bounds with forced edges deducted | 3 | 3 |
| **Minimum Hamilton cover size** | **3** | **4** |

Here are all the inputs. Each row uses its own vertex labels starting at 0. The string 02 denotes an undirected edge between 0 and 2. Join each terminal to the one in the same position on the other side.

| Piece | Edges | Ordered terminals |
|---|---|---|
| $F$ | 02 03 13 04 14 24 34 | 0, 1, 2 |
| $G$ | Same edges as $F$ | 1, 0, 2 |
| $S$ | 02 03 23 04 14 24 05 15 25 35 45 | 3, 1, 4 |

Both joined graphs have 11 vertices. The earlier [counting bounds](PROOFS.md) miss a distinction here. This example was found by searching for a discrepancy, so it demonstrates existence and gives no estimate of how frequent the effect is.

## What a piece must remember

Work with finite simple undirected graphs. A piece has three distinct labeled terminals. A **type $i$ path** spans the piece and has the two terminals other than $i$ as endpoints. The skipped terminal is still visited internally. Restrict to **admissible** pieces in which all three types exist and every internal edge lies on at least one path of some type.

A collection of these paths is feasible if it covers every internal edge and uses at least two different types. The second condition ensures all three joining edges get covered. Equivalently, add a new vertex adjacent to all three terminals and close each path through it. Feasibility means these cycles cover every edge of that capped graph.

Let $U(F)$ be the set of all feasible triples of type counts, allowing repeated paths. Write $P(F)$ for its coordinatewise minimal triples, the **omission profile**. For example, $(1,1,1)$ can be discarded if $(1,1,0)$ is feasible. A triple like $(2,0,1)$ cannot be discarded on that basis.

- All three types are available, so every coordinate can be increased independently by adding a path. Thus $U(F)$ is the upward closure of $P(F)$.
- The list is finite. In a minimal collection every path must have an edge private to it in the capped graph, or we could remove it. The total number of paths is at most $|E(F)|+3$.
- Repetitions allow synchronization. Duplicating a whole cycle can never improve a minimum cover, but its restriction on one side might need to repeat.

For the three pieces above the profiles are

| Piece | Coordinatewise minimal triples |
|---|---|
| $F$ | $(1,1,0)$, $(2,0,1)$ |
| $G$ | $(1,1,0)$, $(0,2,1)$ |
| $S$ | $(0,1,2)$, $(1,0,2)$, $(1,2,1)$, $(2,0,1)$ |

The only size-three triple shared by $F$ and $S$ is $(2,0,1)$. To verify this for $F$, its paths can be listed by hand.

| Skipped joining edge | All spanning paths of that type, up to reversal |
|---|---|
| 1 | 13042, 13402, 14302 |
| 2 | 03142 |
| 3 | 02431 |

The paths 13402 and 03142 give $(1,1,0)$. The paths 13402, 14302 and 02431 give $(2,0,1)$. Swapping terminal labels 1 and 2 gives $G$. Neither of the size-three choices of $S$ is feasible for $G$, while $(1,1,2)$ works for both $G$ and $S$. A direct enumeration of cycles of the whole graphs independently confirms both answers.

## An exact distance formula

Write $F\oplus R$ for the join, $\tau$ for the minimum number of Hamilton cycles covering every edge, and $|p|$ for the sum of a nonnegative triple's entries. Define the **Hamilton cover substitution distance** by

$$
D(F,G)=\sup_R |\tau(F\oplus R)-\tau(G\oplus R)|,
$$

with $R$ ranging over all admissible pieces. The terminal labels are fixed. The distance is a pseudometric on pieces, since distinct pieces can be interchangeable. It becomes a metric on classes of interchangeable pieces.

**Theorem.** Put

$$
A(F,G)=\max_{p\in P(F)}\min_{q\in P(G)}
\sum_{i=1}^3 \max(0,q_i-p_i).
$$

Then $A(F,G)$ is the largest increase in cost on replacing $F$ by $G$, and

$$
D(F,G)=\max\{A(F,G),A(G,F)\}.
$$

In particular $D(F,G)=0$ exactly when $P(F)=P(G)$. For the example, $D(F,G)=1$. More generally, if the two capped graphs each cost $k$ cycles to cover, the largest possible distance is exactly $k-1$ for every $k\ge2$.

### Step 1. Joining two pieces

Restricting every cycle to both sides produces spanning paths with the same omitted edge. Conversely, path collections with equal triples can be paired arbitrarily within each type. Each pair closes into a Hamilton cycle using the corresponding two joining edges. This proves

$$
\tau(F\oplus R)=\min_{x\in U(F)\cap U(R)} |x|
=\min_{p\in P(F),\ r\in P(R)}\sum_{i=1}^3\max(p_i,r_i).
$$

Take a minimizing $x$ on the left and choose a minimal $p\le x$ in $P(F)$. To substitute $G$, choose $q\in P(G)$ minimizing the shortfall relative to $p$. Raising $x$ to its coordinatewise maximum with $q$ costs at most the shortfall. This proves the upper bound $A(F,G)$ for every partner.

### Step 2. Realizing a test with a prescribed triple

The converse requires a graph, since a formal list of counts need not come from a graph. We will construct an admissible test piece $T_p$ with $P(T_p)=\{p\}$ for **every** nonnegative integer triple $p$ with at least two positive entries.

First build a block with one distinguished terminal $u$ and other terminals $a,b$. For any integer $d\ge0$ we want precisely the usual two-type condition together with at least $d$ paths skipping $u$.

**For $d=0$**, take a triangle. Any two different path types cover it.

**For $d\ge1$**, choose the least $r$ with $\binom r2\ge d$. Take the complete bipartite graph between sets $X,Y$ of size $r$, with $u\in X$ and $a,b\in Y$. Add $d$ edges within $X$, specified below. There are no edges inside $Y$.

A spanning path has $2r-1$ edges. If $a,b$ are its endpoints, the degree sum on $Y$ is $2r-2$, so it uses exactly one internal edge of $X$. If its endpoints are on opposite sides, it uses no internal edge of $X$. Thus each of the $d$ internal edges needs a separate path skipping $u$.

For sufficiency we must also cover every bipartite edge.

- For $d=1$, take $X=\{u,v\}$, $Y=\{a,b\}$. Use the two paths $a u v b$ and $a v b u$. Swap $a,b$ to obtain the other choice of second type.
- For $d=2$, take $X=\{u,v,z\}$, $Y=\{a,b,w\}$ and add $uv,vz$. Use $a u w v z b$, $a v u w z b$ and $a z w v b u$. Again swapping $a,b$ handles the other second type.
- For $d\ge3$, we have $r\le d$. Include the cycle on $X=\{x_0,\ldots,x_{r-1}\}$ in cyclic index order, adding arbitrary chords to reach $d$ edges. Write the remaining vertices of $Y$ as $y_1,\ldots,y_{r-2}$. Start with the path $a,x_0,x_1,y_1,x_2,\ldots,y_{r-2},x_{r-1},b$. Take all $r$ cyclic shifts of the $X$ indices, keeping the $Y$ vertices fixed. Each $Y$ vertex now sees every $X$ vertex, and each cycle edge is used once. For each chord use one more such path with its two ends placed in the first two $X$ positions. Add any required paths of the other types by alternating between the two sides.

All three types exist in each block. Extra copies fill out any larger feasible counts.

Now begin with a triangle of three blocks, one with demand $p_i$ at position $i$. Each block's $u$ is the corresponding external terminal. Join each block's $a$ to the next block's $b$ cyclically. Cap the three external terminals with a new vertex. Contracting each block makes the skeleton $K_4$.

Each Hamilton cycle crosses each block's three incident edges exactly twice. After contraction it is a four-cycle, omitting a perfect matching. Its omitted edge at the cap determines that matching uniquely. In particular, skipping external edge $i$ is exactly the event of skipping $u$ in block $i$. At each block, the three global choices permute the three local types, so using at least two global types covers every edge of the skeleton.

Conversely, for any counts $x\ge p$, assign the $|x|$ cycles their four-cycle patterns. In each block the permuted counts satisfy its demand and the two-type condition. Choose covering paths there and assign them to the matching patterns. Replacing each skeleton vertex by its assigned path gives actual Hamilton cycles. All three global types individually exist as traversals as well. Removing the cap gives the claimed $T_p$.

### Step 3. The upper bound is attained

For any $p\in P(F)$, joining $T_p$ to $F$ costs exactly $|p|$. Joining it to $G$ costs $|p|$ plus the minimum shortfall in the theorem. Pick the maximizing $p$. This realizes the upper bound by a finite partner. Reverse $F,G$ to get the absolute distance.

Zero in both directions means each feasible set contains the other, which is equivalent to equality of minimal lists. In fact, **any summary sufficient to predict the cost against every partner must distinguish every two different profiles.** The construction proves this without asserting that a particular encoding uses the fewest bits.

For the sharp bound, take a cheapest triple $q$ of $G$ of size $k$. Every $p$ of $F$ has at least one positive coordinate in common with $q$, since both supports have size at least two out of three. The shortfall is at most $k-1$. The reverse direction is identical. The test pieces for $(k-1,1,0)$ and $(0,1,k-1)$ attain $k-1$. To see this with just one piece, swap terminals 1 and 3 of the first test piece, which permutes its profile into the second. With an unchanged copy of the first as partner, this changes the optimum from $k$ to $2k-1$.

### How large a test is needed?

For a prescribed triple of size $m$, the construction uses $O(\sqrt m)$ vertices because each block has two sides of order $\sqrt{p_i}+1$. Conversely, a simple test piece on $n$ vertices has at most $\binom n2+3$ edges after capping, so no minimal triple can have total larger than that. Thus the order of growth for realizing a singleton profile of size $m$ is sharp.

## Reproduction

From the repository root run `python3 -B substitution.py` with assertions enabled. No additional packages are required. The [script](substitution.py) uses the repository's [cycle enumerator and exact set cover solver](verify.py).

- Starting with each graph in the existing connected graph file of order 3 to 5, trying every ordered triple of terminals gives 312 admissible assignments and 45 distinct profiles. Assignments related by an automorphism can repeat.
- For one representative of each profile, it checks all 1,035 unordered pairs including self-pairs against direct optimization on the joined graph. Self-pairs use disjoint copies.
- It constructs an actual test graph for each of the 19 different minimal triples in that collection and enumerates its capped covers to check its singleton profile. It also checks individual blocks for demands 1 through 6.
- For the 2,025 ordered profile pairs it compares the directed formula with costs computed from those verified test profiles. This last calculation uses the joining identity. It is not a second independent whole-graph enumeration.
- In addition to the 11-vertex example, the script checks a ten-vertex version using the partner with graph6 code `DV{` and terminals 0, 1, 3. That example also changes from 3 to 4, but the older internal edge bound already detects the change there.

The construction is specific to a three-edge matching between admissible pieces. For four joining edges a single cycle can cross four times. One would have to remember how paths are paired on each side. The algorithm here is exponential and intended for small graphs.

## Related work and novelty

On 13 December 2026 I searched the web and arXiv using variations on Hamilton covers, minimum edge coverings by Hamilton cycles, three-edge cutsets, gluing, splicing, terminal profiles and fingerprints, graph replacement equivalence, and context distance. I also searched Chinese terms including 三边割, 哈密顿圈覆盖 and 拼接.

| Prior work | What it already supplies |
|---|---|
| [Draganić, Glock, Munhá Correia and Sudakov, *Optimal Hamilton covers and linear arboricity for random graphs*](https://arxiv.org/abs/2310.11580) | The covering objective and a classical baseline. |
| [Haddadan and Newman, §1.3, especially p. 7](https://hal.science/hal-03101691/document#page=7) | The three possible Hamilton-cycle patterns and matching their frequencies across a cut. They trace the method to Cornuéjols, Naddef and Pulleyblank. |
| [Curticapean, Lindzey and Nederlof, *A Tight Lower Bound for Counting Hamiltonian Cycles via Matrix Rank*](https://arxiv.org/abs/1709.02311) | Descriptions of partial Hamiltonian solutions by boundary fingerprints. |
| [Jansen and Wulms, *Lower Bounds for Protrusion Replacement by Counting Equivalence Classes*](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.IPEC.2016.17) | Comparing graph pieces through their behavior under gluing. |
| [Crubillé and Dal Lago, *Metric Reasoning About λ-Terms*](https://arxiv.org/abs/1701.05521) | The more general idea of measuring distinguishability by the worst surrounding context, in programming languages. |

The distance formula is also, abstractly, the Hausdorff distance of the two upward-closed sets in the ordinary Manhattan metric. For a fixed $p$, its closest point above a given $q$ is the coordinatewise maximum of $p,q$. The graph-specific question is whether genuine graph partners can realize all those distinctions.

**Novelty assessment.** I did not find an equivalent of the singleton test construction, the resulting exact worst-partner formula for integer Hamilton covers, or the sharp equal-cost example in the sources examined. These are candidates for original results. The literature search cannot certify priority. The definition of a worst-context distance, three-edge matching rule, and coordinatewise pruning each have precedents.
