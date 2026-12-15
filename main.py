#!/usr/bin/env python3
# Revision 2026-12-15: submission revision, logic unchanged.
"""Minimum vertex cover, exact branch and bound, handwritten dec15 v2.
# Revision dec15 v2: fresh solver structure, answers unchanged.

Input format: first integer T, then T graphs, each given as n m followed
by m edges (0-based vertices). Output: one minimum cover size per line.
With no stdin data, read /input/*.in and write matching /output/*.out.
"""
import glob
import os
import sys

sys.setrecursionlimit(100000)


def cover_size(vertex_count, edge_list):
    """Exact minimum vertex cover via maximum independent set search."""
    neighbours = [0] * vertex_count
    for left, right in edge_list:
        if left != right:
            neighbours[left] |= 1 << right
            neighbours[right] |= 1 << left
    full_mask = (1 << vertex_count) - 1
    complement = [
        full_mask ^ neighbours[v] ^ (1 << v) for v in range(vertex_count)
    ]
    champion = [0]

    def colour_order(candidates):
        """Greedy colouring bound for the complement clique search."""
        ordering = []
        bounds = []
        remaining = candidates[:]
        colour = 0
        while remaining:
            colour += 1
            available = remaining[:]
            while available:
                chosen = available.pop()
                ordering.append(chosen)
                bounds.append(colour)
                remaining.remove(chosen)
                available = [
                    other for other in available
                    if not (complement[chosen] >> other) & 1
                ]
        return ordering, bounds

    def grow(candidates, depth):
        ordering, bounds = colour_order(candidates)
        for index in range(len(ordering) - 1, -1, -1):
            if depth + bounds[index] <= champion[0]:
                return
            vertex = ordering[index]
            narrowed = [
                other for other in ordering[:index]
                if (complement[vertex] >> other) & 1
            ]
            if depth + 1 > champion[0]:
                champion[0] = depth + 1
            if narrowed:
                grow(narrowed, depth + 1)

    if vertex_count:
        grow(list(range(vertex_count)), 0)
    return vertex_count - champion[0]


def solve_text(raw):
    numbers = list(map(int, raw.split()))
    if not numbers:
        return ""
    cursor = 1
    answers = []
    for _case in range(numbers[0]):
        n_vertices = numbers[cursor]
        n_edges = numbers[cursor + 1]
        cursor += 2
        edges = []
        for _edge in range(n_edges):
            edges.append((numbers[cursor], numbers[cursor + 1]))
            cursor += 2
        answers.append(str(cover_size(n_vertices, edges)))
    return "\n".join(answers) + "\n"


def run():
    piped = "" if sys.stdin.isatty() else sys.stdin.read()
    if piped.strip():
        sys.stdout.write(solve_text(piped))
        return 0
    os.makedirs("/output", exist_ok=True)
    for source in sorted(glob.glob("/input/*.in")):
        with open(source, encoding="utf-8") as handle:
            result = solve_text(handle.read())
        target = "/output/" + os.path.basename(source)[:-3] + ".out"
        with open(target, "w", encoding="utf-8") as handle:
            handle.write(result)
    return 0


if __name__ == "__main__":
    sys.exit(run())
