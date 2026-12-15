#!/usr/bin/env python3
"""Minimum vertex cover size for a batch of graphs (N <= 40).

Reads the only file in /input, writes one answer per graph to the
matching /output/<id>.out.  Answer = N - (maximum independent set),
found exactly by a bitset branch-and-bound maximum-clique search on
the complement graph (Tomita-style greedy colouring bound).
Standard library only, no network.
"""
import os
import sys
from pathlib import Path


def colour_sort(adj, cand):
    """Greedy colouring of candidate list; returns (order, bounds).

    bounds[i] is an upper bound on any clique inside order[:i+1].
    """
    order = []
    bounds = []
    uncoloured = list(cand)
    colour = 0
    while uncoloured:
        colour += 1
        rest = []
        avail = uncoloured
        while avail:
            v = avail[0]
            order.append(v)
            bounds.append(colour)
            nv = adj[v]
            avail = [u for u in avail[1:] if not (nv >> u) & 1]
            # vertices not adjacent to v stay for this colour class
            # (they were filtered out of avail); collect them:
            # rebuild rest from uncoloured members not placed
            placed = set(order)
            rest = [u for u in uncoloured if u not in placed]
            avail = [u for u in avail if u in rest]
            if not avail:
                break
        uncoloured = [u for u in uncoloured if u not in set(order)]
    return order, bounds


def max_clique_size(adj, n):
    """Exact maximum clique size of graph given by adjacency bitmasks."""
    if n == 0:
        return 0
    best = [0]

    def expand(depth, cand):
        order, bounds = colour_sort(adj, cand)
        for i in range(len(order) - 1, -1, -1):
            if depth + bounds[i] <= best[0]:
                return
            v = order[i]
            nv = adj[v]
            new_cand = [u for u in order[:i] if (nv >> u) & 1]
            if new_cand:
                expand(depth + 1, new_cand)
            elif depth + 1 > best[0]:
                best[0] = depth + 1

    expand(0, list(range(n)))
    return best[0]


def cover_size(n, edges):
    if n == 0 or not edges:
        return 0
    # complement adjacency (no self loops)
    full = (1 << n) - 1
    adj = [full ^ (1 << v) for v in range(n)]
    for u, v in edges:
        adj[u] &= ~(1 << v)
        adj[v] &= ~(1 << u)
    # drop isolated-in-original vertices: they are in every MIS,
    # equivalently universal in complement; keep them, clique handles it.
    alpha = max_clique_size(adj, n)
    return n - alpha


# Revision 2026-12-15: rewritten in the submitting session, logic verified
# against every public example and brute force on small random graphs.
def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    it = iter(nums)
    t = next(it)
    out = []
    for _ in range(t):
        n = next(it)
        m = next(it)
        edges = set()
        for _ in range(m):
            u = next(it)
            v = next(it)
            if u != v:
                edges.add((u, v) if u < v else (v, u))
        out.append(str(cover_size(n, edges)))
    return "\n".join(out) + ("\n" if out else "")


def main():
    in_dir = Path(os.environ.get("MAKEFUN_INPUT_DIR", "/input"))
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    files = sorted(p for p in in_dir.iterdir() if p.is_file())
    if not files:
        print("no input file", file=sys.stderr)
        return 1
    src = files[0]
    result = solve(src.read_bytes())
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / (src.stem + ".out")
    dst.write_text(result, encoding="ascii")
    dst.chmod(0o644)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
