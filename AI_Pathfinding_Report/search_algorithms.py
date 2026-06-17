"""
Build all figures for the A* / pathfinding report.
Everything is computed from real algorithm runs on one shared grid,
so the visualisations reflect actual behaviour, not hand-drawn guesses.
"""
import heapq
from collections import deque

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle
from matplotlib.colors import ListedColormap

# ----------------------------------------------------------------------
# Soft / pastel palette (consistent across every figure)
# ----------------------------------------------------------------------
COL = {
    "bg":      "#fbfaf7",
    "free":    "#f3f0ea",
    "wall":    "#9aa0a6",
    "explored":"#cfe3d4",   # soft sage  = cells expanded
    "frontier":"#f6e2c0",   # soft sand
    "path":    "#f4b6a6",   # soft coral = final path
    "start":   "#7fb0a3",   # muted teal
    "goal":    "#d98c8c",   # muted rose
    "ink":     "#3a3a3a",
    "grid":    "#e3ddd2",
    "accentA": "#8fb8a8",
    "accentB": "#e0a98f",
    "accentC": "#b9a6cf",
    "accentD": "#e6c98f",
}
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": COL["ink"],
    "text.color": COL["ink"],
    "axes.labelcolor": COL["ink"],
    "xtick.color": COL["ink"],
    "ytick.color": COL["ink"],
    "figure.facecolor": COL["bg"],
    "savefig.facecolor": COL["bg"],
})

# ----------------------------------------------------------------------
# Build one shared grid (0 = free, 1 = wall)
# ----------------------------------------------------------------------
def make_grid(rows=28, cols=28, seed=7):
    rng = np.random.default_rng(seed)
    grid = np.zeros((rows, cols), dtype=int)
    # random scattered obstacles
    mask = rng.random((rows, cols)) < 0.22
    grid[mask] = 1
    # a few structured walls to force the algorithms to "think"
    grid[6, 2:20] = 1
    grid[6, 10] = 0          # gap
    grid[14, 8:26] = 1
    grid[14, 22] = 0         # gap
    grid[20, 0:18] = 1
    grid[20, 4] = 0          # gap
    start, goal = (0, 0), (rows - 1, cols - 1)
    grid[start] = 0
    grid[goal] = 0
    # clear immediate neighbourhood of start/goal
    for r in range(0, 2):
        for c in range(0, 2):
            grid[r, c] = 0
    for r in range(rows - 2, rows):
        for c in range(cols - 2, cols):
            grid[r, c] = 0
    return grid, start, goal

def neighbours(node, grid):
    r, c = node
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < grid.shape[0] and 0 <= nc < grid.shape[1] and grid[nr, nc] == 0:
            yield (nr, nc)

def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])

def reconstruct(came_from, goal):
    path, cur = [], goal
    while cur is not None:
        path.append(cur)
        cur = came_from.get(cur)
    return path[::-1]

# ----------------------------------------------------------------------
# Four search algorithms. Each returns (path, explored_order, expanded_count)
# ----------------------------------------------------------------------
def bfs(grid, start, goal):
    q = deque([start]); came = {start: None}; explored = []
    while q:
        cur = q.popleft(); explored.append(cur)
        if cur == goal:
            return reconstruct(came, goal), explored, len(explored)
        for nb in neighbours(cur, grid):
            if nb not in came:
                came[nb] = cur; q.append(nb)
    return None, explored, len(explored)

def dijkstra(grid, start, goal):
    pq = [(0, start)]; dist = {start: 0}; came = {start: None}; explored = []; seen = set()
    while pq:
        d, cur = heapq.heappop(pq)
        if cur in seen:
            continue
        seen.add(cur); explored.append(cur)
        if cur == goal:
            return reconstruct(came, goal), explored, len(explored)
        for nb in neighbours(cur, grid):
            nd = d + 1
            if nd < dist.get(nb, 1e9):
                dist[nb] = nd; came[nb] = cur; heapq.heappush(pq, (nd, nb))
    return None, explored, len(explored)

def greedy(grid, start, goal):
    pq = [(manhattan(start, goal), start)]; came = {start: None}; explored = []; seen = set()
    while pq:
        _, cur = heapq.heappop(pq)
        if cur in seen:
            continue
        seen.add(cur); explored.append(cur)
        if cur == goal:
            return reconstruct(came, goal), explored, len(explored)
        for nb in neighbours(cur, grid):
            if nb not in came:
                came[nb] = cur; heapq.heappush(pq, (manhattan(nb, goal), nb))
    return None, explored, len(explored)

def astar(grid, start, goal):
    g = {start: 0}; pq = [(manhattan(start, goal), 0, start)]; came = {start: None}
    explored = []; seen = set()
    while pq:
        f, gc, cur = heapq.heappop(pq)
        if cur in seen:
            continue
        seen.add(cur); explored.append(cur)
        if cur == goal:
            return reconstruct(came, goal), explored, len(explored)
        for nb in neighbours(cur, grid):
            ng = gc + 1
            if ng < g.get(nb, 1e9):
                g[nb] = ng; came[nb] = cur
                heapq.heappush(pq, (ng + manhattan(nb, goal), ng, nb))
    return None, explored, len(explored)

# ----------------------------------------------------------------------
grid, start, goal = make_grid()
results = {
    "Breadth-First Search": bfs(grid, start, goal),
    "Dijkstra (Uniform-Cost)": dijkstra(grid, start, goal),
    "Greedy Best-First": greedy(grid, start, goal),
    "A* Search": astar(grid, start, goal),
}
for name, (path, expl, cnt) in results.items():
    print(f"{name:26s} expanded={cnt:4d}  path_len={len(path) if path else 'NONE'}")

# ----------------------------------------------------------------------
# FIGURE 1: 3-panel grid comparison (BFS / Greedy / A*)
# ----------------------------------------------------------------------
def draw_grid(ax, grid, explored, path, title):
    rows, cols = grid.shape
    canvas = np.zeros((rows, cols, 3))
    def hex2rgb(h): return tuple(int(h[i:i+2], 16) / 255 for i in (1, 3, 5))
    for r in range(rows):
        for c in range(cols):
            canvas[r, c] = hex2rgb(COL["wall"] if grid[r, c] else COL["free"])
    for (r, c) in explored:
        canvas[r, c] = hex2rgb(COL["explored"])
    if path:
        for (r, c) in path:
            canvas[r, c] = hex2rgb(COL["path"])
    canvas[start] = hex2rgb(COL["start"])
    canvas[goal] = hex2rgb(COL["goal"])
    ax.imshow(canvas, interpolation="nearest")
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(f"{title}\n{len(explored)} cells expanded",
                 fontsize=12, fontweight="bold", pad=10)
    for s in ax.spines.values():
        s.set_visible(False)

fig, axes = plt.subplots(1, 3, figsize=(13.5, 5))
for ax, key in zip(axes, ["Breadth-First Search", "Greedy Best-First", "A* Search"]):
    path, expl, cnt = results[key]
    draw_grid(ax, grid, expl, path, key)
# legend
from matplotlib.patches import Patch
legend = [
    Patch(facecolor=COL["start"], label="Start"),
    Patch(facecolor=COL["goal"], label="Goal"),
    Patch(facecolor=COL["explored"], label="Cells expanded"),
    Patch(facecolor=COL["path"], label="Final path"),
    Patch(facecolor=COL["wall"], label="Wall"),
]
fig.legend(handles=legend, loc="lower center", ncol=5, frameon=False,
           fontsize=11, bbox_to_anchor=(0.5, -0.02))
fig.suptitle("Same maze, three strategies: how much each algorithm explores",
             fontsize=15, fontweight="bold", y=1.02)
fig.tight_layout()
fig.savefig("images/fig2_grid_comparison.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# ----------------------------------------------------------------------
# FIGURE 2: bar chart of nodes expanded (all four)
# ----------------------------------------------------------------------
names = list(results.keys())
counts = [results[n][2] for n in names]
colors = [COL["accentB"], COL["accentD"], COL["accentC"], COL["accentA"]]
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.bar(range(len(names)), counts, color=colors, width=0.62,
              edgecolor=COL["ink"], linewidth=0.8)
ax.set_xticks(range(len(names)))
ax.set_xticklabels([n.replace(" (", "\n(") for n in names], fontsize=10)
ax.set_ylabel("Cells expanded (lower = more efficient)", fontsize=11)
ax.set_title("Search effort on the identical maze", fontsize=14, fontweight="bold", pad=12)
for b, c in zip(bars, counts):
    ax.text(b.get_x() + b.get_width() / 2, b.get_height() + max(counts) * 0.01,
            str(c), ha="center", va="bottom", fontsize=12, fontweight="bold")
ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
ax.set_ylim(0, max(counts) * 1.15)
fig.tight_layout()
fig.savefig("images/fig5_bars.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# ----------------------------------------------------------------------
# FIGURE 3: f(n) = g(n) + h(n) concept diagram
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.set_xlim(0, 10); ax.set_ylim(0, 4.2); ax.axis("off")

def node(ax, x, y, label, color, r=0.42):
    ax.add_patch(Circle((x, y), r, facecolor=color, edgecolor=COL["ink"], lw=1.4, zorder=3))
    ax.text(x, y, label, ha="center", va="center", fontsize=12, fontweight="bold", zorder=4)

node(ax, 1.2, 2.1, "Start", COL["start"])
node(ax, 5.0, 2.1, "n", COL["frontier"])
node(ax, 8.8, 2.1, "Goal", COL["goal"])

a1 = FancyArrowPatch((1.62, 2.1), (4.58, 2.1), arrowstyle="-|>", mutation_scale=18,
                     color=COL["accentA"], lw=2.2, zorder=2)
a2 = FancyArrowPatch((5.42, 2.1), (8.38, 2.1), arrowstyle="-|>", mutation_scale=18,
                     color=COL["accentB"], lw=2.2, ls=(0, (4, 3)), zorder=2)
ax.add_patch(a1); ax.add_patch(a2)
ax.text(3.1, 2.55, "g(n)\ncost already paid\nfrom start to n",
        ha="center", va="bottom", fontsize=11, color=COL["accentA"], fontweight="bold")
ax.text(6.9, 2.55, "h(n)\nheuristic estimate\nof n to goal",
        ha="center", va="bottom", fontsize=11, color=COL["accentB"], fontweight="bold")
ax.add_patch(FancyBboxPatch((3.2, 0.25), 3.6, 0.9, boxstyle="round,pad=0.1",
            facecolor="#fff", edgecolor=COL["ink"], lw=1.3))
ax.text(5.0, 0.7, r"$f(n) = g(n) + h(n)$", ha="center", va="center",
        fontsize=16, fontweight="bold")
ax.set_title("A* ranks each node by f(n): known cost behind it + estimated cost ahead",
             fontsize=13, fontweight="bold", pad=8)
fig.tight_layout()
fig.savefig("images/fig3_fgh.png", dpi=150, bbox_inches="tight")
plt.close(fig)

# ----------------------------------------------------------------------
# FIGURE 4: Manhattan vs Euclidean heuristic
# ----------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(11, 5))
for ax, kind in zip(axes, ["Manhattan", "Euclidean"]):
    n = 8
    canvas = np.ones((n, n, 3))
    def h2(h): return tuple(int(h[i:i+2], 16) / 255 for i in (1, 3, 5))
    for r in range(n):
        for c in range(n):
            canvas[r, c] = h2(COL["free"])
    s, g = (6, 1), (1, 6)
    canvas[s] = h2(COL["start"]); canvas[g] = h2(COL["goal"])
    ax.imshow(canvas, interpolation="nearest")
    if kind == "Manhattan":
        ax.plot([1, 6, 6], [6, 6, 1], color=COL["accentB"], lw=3, solid_capstyle="round")
        dist = abs(s[0]-g[0]) + abs(s[1]-g[1])
        ax.set_title(f"Manhattan distance = |Δrow| + |Δcol| = {dist}",
                     fontsize=12, fontweight="bold")
    else:
        ax.plot([1, 6], [6, 1], color=COL["accentC"], lw=3, solid_capstyle="round")
        dist = ((s[0]-g[0])**2 + (s[1]-g[1])**2) ** 0.5
        ax.set_title(f"Euclidean distance = √(Δrow² + Δcol²) ≈ {dist:.2f}",
                     fontsize=12, fontweight="bold")
    ax.text(1, 6.6, "Start", ha="center", fontsize=10, fontweight="bold", color=COL["start"])
    ax.text(6, 0.4, "Goal", ha="center", fontsize=10, fontweight="bold", color=COL["goal"])
    ax.set_xticks(range(n)); ax.set_yticks(range(n))
    ax.grid(True, color=COL["grid"], lw=0.6)
    ax.set_xticklabels([]); ax.set_yticklabels([])
fig.suptitle("Two admissible heuristics on a 4-directional grid",
             fontsize=14, fontweight="bold", y=1.0)
fig.tight_layout()
fig.savefig("images/fig4_heuristics.png", dpi=150, bbox_inches="tight")
plt.close(fig)

print("\nAll figures written to images/")
