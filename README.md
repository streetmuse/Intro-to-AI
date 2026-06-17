<div align="center">

<img src="images/logo_official.png" alt="Ilia State University logo" width="160"/>

# Ilia State University

### Introduction to Artificial Intelligence

---

## Finding the Shortest Path:
## A\* Search and Informed Pathfinding in Artificial Intelligence

**Team members:** Nikoloz Lobzhanidze

**Date:** 17 June 2026

</div>

---

## Abstract

Pathfinding is one of the oldest and most practical problems in artificial intelligence: given a starting point, a goal, and a set of obstacles, find the cheapest route between them. This report explains how AI systems solve that problem, moving from *uninformed* search (which explores blindly) to *informed* search (which uses an estimate of the remaining distance to steer itself). The centrepiece is the **A\* algorithm**, which combines the cost already travelled with a heuristic estimate of the cost still ahead. To make the comparison concrete rather than abstract, every algorithm discussed here was implemented from scratch and run on a single shared maze; all figures in this report are generated directly from those runs. The experiment shows the core trade-off cleanly: A\* found the same optimal path as exhaustive methods while expanding less than half as many cells.

---

## 1. Why pathfinding matters

When a character in a video game walks around a wall, when a delivery app routes a driver through traffic, or when a warehouse robot crosses a floor full of shelves, the same question is being answered underneath: *what is the best way to get from here to there?*

In AI this is framed as a **search problem**. The "world" is broken into discrete states (positions on a grid, intersections on a map, configurations of a puzzle), and the task is to find a sequence of moves connecting a start state to a goal state. What makes it interesting is that the number of possible routes explodes very quickly, so an intelligent agent cannot simply try them all. It needs a strategy for deciding *which* possibilities to examine first.

This report builds that strategy up in layers, then tests each layer on the same problem so the differences are visible rather than theoretical.

---

## 2. How a search problem is defined

Any pathfinding problem can be described with four ingredients:

| Element | Meaning | In our maze |
|---|---|---|
| **State** | A situation the agent can be in | A single free cell `(row, col)` |
| **Actions** | Moves available from a state | Step up, down, left, or right |
| **Cost** | Price of taking an action | 1 per step |
| **Goal test** | Is this the destination? | Has the agent reached the goal cell? |

The agent explores by keeping a **frontier** — the set of states it has discovered but not yet examined. The entire difference between search algorithms comes down to a single design choice: **which state on the frontier do we expand next?** Everything below is a different answer to that one question.

---

## 3. Uninformed search: exploring blindly

Uninformed (or "blind") algorithms know nothing about *where* the goal is. They expand the frontier according to fixed bookkeeping rules.

**Breadth-First Search (BFS)** expands states in the order they were discovered — closest-to-start first. Because it fans out evenly in all directions, it is guaranteed to find the path with the fewest steps, but it pays for that guarantee by examining an enormous number of states.

**Dijkstra's algorithm (Uniform-Cost Search)** generalises BFS to graphs where moves have different costs. It always expands the state with the lowest *total cost so far*. On a grid where every step costs the same, it behaves almost identically to BFS — which our experiment confirms.

The weakness of both is the same: with no sense of direction, they waste effort exploring regions that lead *away* from the goal.

---

## 4. Informed search: using a heuristic

An **informed** algorithm is given one extra piece of information — a **heuristic** `h(n)`, a cheap estimate of how far state `n` still is from the goal. The heuristic does not have to be exact; it just has to be a reasonable guess. With it, the agent can prefer states that *look* closer to the goal.

A heuristic is called **admissible** if it never *overestimates* the true remaining cost. Admissibility is the key property that lets A\* guarantee an optimal answer (Section 6). Two common admissible heuristics for grids are shown below.

![Manhattan vs Euclidean heuristics](images/fig4_heuristics.png)

On a grid where the agent can only move in four directions, **Manhattan distance** (the sum of horizontal and vertical steps) is the natural admissible heuristic, because you genuinely cannot travel diagonally. **Euclidean distance** (the straight-line "as the crow flies" length) is also admissible but looser here — it estimates a shortcut the agent is not allowed to take.

**Greedy Best-First Search** is the simplest informed method: it always expands whichever frontier state has the smallest `h(n)`. This makes it very fast, but reckless — it chases the goal so eagerly that it can commit to a route that turns out to be far from the shortest.

---

## 5. The A\* algorithm

A\* (pronounced "A-star") fixes the greedy method's recklessness by refusing to ignore the cost it has already paid. For every state `n` it computes:

```
f(n) = g(n) + h(n)
```

- **g(n)** — the *actual* cost of the best path found so far from the start to `n`
- **h(n)** — the *estimated* cost from `n` onward to the goal
- **f(n)** — the estimated cost of the best complete path that goes *through* `n`

A\* always expands the frontier state with the lowest `f(n)`. The intuition is balance: `g(n)` keeps it honest about distance already covered, while `h(n)` pulls it toward the goal.

![f(n) = g(n) + h(n)](images/fig3_fgh.png)

In pseudocode the algorithm is short:

```text
function A_STAR(start, goal):
    open  <- priority queue ordered by f
    g[start] <- 0
    push start with f = h(start)
    while open is not empty:
        n <- pop state with lowest f
        if n == goal: return reconstruct_path(n)
        for each neighbour m of n:
            tentative_g <- g[n] + cost(n, m)
            if tentative_g < g[m]:
                g[m] <- tentative_g
                f[m] <- tentative_g + h(m)
                record n as parent of m
                push/update m in open
    return failure
```

---

## 6. Why A\* finds the optimal path

A\* is **optimal** — it returns a genuinely shortest path — whenever its heuristic is **admissible** (never overestimates).

The reasoning is intuitive: suppose A\* is about to return a path to the goal with cost `C`. For it to do so, the goal must have the lowest `f` on the frontier. If some better path existed, one of its states would still be sitting on the frontier with an `f` value *below* `C` — because an admissible heuristic can only under-estimate, that state's `f` is a true lower bound on the better path's real cost. A\* would have expanded that cheaper state first. Since it did not, no cheaper path exists.

A slightly stronger property, **consistency** (the estimate never drops by more than the step cost between neighbours), additionally guarantees A\* never needs to re-open a state it has already finalised, which keeps it efficient.

---

## 7. Experiment: the same maze, four strategies

To see the theory in action, all four algorithms were implemented and run on **one identical 28×28 maze** with the start in the top-left corner and the goal in the bottom-right. The shaded cells below mark everything each algorithm *expanded*; the coral line is the path it returned.

![Grid comparison of BFS, Greedy, and A*](images/fig2_grid_comparison.png)

The contrast is immediate. BFS shades almost the entire reachable maze — it explored nearly everything before committing. Greedy Best-First explored a thin, focused band but, in its hurry, followed a longer route. A\* sits in between: it concentrated its effort in a corridor pointing toward the goal, yet still recovered the shortest path.

The exact figures from the run make the trade-off precise:

![Cells expanded by each algorithm](images/fig5_bars.png)

| Algorithm | Cells expanded | Path length | Optimal path? |
|---|---:|---:|:---:|
| Breadth-First Search | 507 | 59 | ✅ |
| Dijkstra (Uniform-Cost) | 514 | 59 | ✅ |
| Greedy Best-First | **94** | 75 | ❌ |
| **A\* Search** | 231 | **59** | ✅ |

Reading the table tells the whole story of informed search:

- **BFS and Dijkstra** find the optimal 59-step path but expand 500+ cells — correct, but wasteful.
- **Greedy** is by far the cheapest to run (94 cells) but returns a 75-step path — fast and *wrong*.
- **A\*** matches the optimal 59-step path while expanding only 231 cells — **less than half the work of BFS, with none of Greedy's error.** It is the only method that is both efficient and correct.

---

## 8. Where this is used in practice

The same algorithm scales far beyond a toy maze:

- **Video games** — non-player characters navigating levels almost universally use A\* or a grid-based variant.
- **Robotics & self-driving** — mobile robots plan collision-free routes across a map of obstacles.
- **GPS and logistics** — road networks are searched with A\* and its descendants, using physical straight-line distance as the heuristic.
- **Planning problems** — any task that can be expressed as "reach a goal state through a sequence of actions," including the kind of multi-step **transfer / trip-planning** application where the states are stops and the actions are connections.

---

## 9. Limitations and variants

A\* is not a silver bullet. Its memory use grows with the number of states it stores, which becomes a problem on very large maps. Several variants address this:

- **Weighted A\*** inflates the heuristic to run faster, trading a small loss of optimality for speed.
- **Iterative-Deepening A\* (IDA\*)** uses far less memory by re-searching in cost-bounded passes.
- **Jump Point Search** speeds A\* up dramatically on uniform-cost grids by skipping over open space.

The quality of the heuristic remains decisive throughout: a sharper (but still admissible) `h(n)` means fewer expanded states and a faster search, while a weak heuristic degrades A\* back toward blind exploration.

---

## 10. Conclusion

Pathfinding shows clearly why the word *intelligent* belongs in artificial intelligence. An uninformed search will always find the answer, but it does so by brute force. By adding a single, cheap estimate of the distance remaining, A\* transforms that brute force into something that looks like judgement — it spends its effort where the effort is likely to pay off. The experiment in this report demonstrated the payoff in numbers: the same optimal path as exhaustive search, found by examining less than half as many states. That balance of guaranteed correctness and practical efficiency is exactly why A\* has remained a foundational algorithm in AI for more than fifty years.

---

## References

1. Hart, P. E., Nilsson, N. J., & Raphael, B. (1968). *A Formal Basis for the Heuristic Determination of Minimum Cost Paths.* IEEE Transactions on Systems Science and Cybernetics, 4(2), 100–107.
2. Russell, S., & Norvig, P. (2021). *Artificial Intelligence: A Modern Approach* (4th ed.). Pearson. Chapters 3–4 (Solving Problems by Searching; Informed Search).
3. Dijkstra, E. W. (1959). *A Note on Two Problems in Connexion with Graphs.* Numerische Mathematik, 1, 269–271.
4. Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2009). *Introduction to Algorithms* (3rd ed.). MIT Press.

---

<div align="center">
<em>All algorithms were implemented from scratch in Python; every figure in this report was generated directly from the resulting run data.</em>
</div>
