"""Author: Darren
Date: 08/12/2026

Solving https://adventofcode.com/2026/day/6 — Obscured Airfield

The airfield lighting system is an undirected ``N x N`` orthogonal square grid
of lights described by wire connections (``<id>-<n1>,<n2>,...``). We parse the
connections into an undirected ``defaultdict[int, set[int]]`` adjacency map.

Part 1:
    Find the ID of the light in the exact centre of the odd-sized square grid
    using multi-source BFS ("onion peeling"): start from all border lights
    (degree ``< 4``) and peel concentric square rings inward until the final
    ring collapses to a single middle light in ``O(V)`` time. Also includes an
    optional ``aoc_common.vis.FrameRecorder`` animation (``VISUALISE = True``).

Part 2:
    (In progress) Reconstruct the 2D grid via :func:`unfold_grid`, align it to
    the three anchor light coordinates using rotation/reflection and
    translation, and locate the coordinates of light ``2026``.
"""

import logging
import re
from collections import defaultdict
from collections.abc import Sequence
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

import aoc_common.aoc_commons as ac  # General AoC utils
import aoc_common.vis as vis

# Set these to the current puzzle (updated automatically by scripts/create_year.sh and `aoc new-year`)
YEAR: int = 2026
DAY: int = 6
VISUALISE: bool = True  # Set True to export the Part 1 onion-peeling WebP to output/

locations = ac.get_aoc_locations(YEAR, DAY, __file__)
logger = logging.getLogger(locations.script_name)

# Sample checks: list of (sample_source, expected_answer) pairs verified before real input.
# - sample_source: Path to a file in input/ (e.g. locations.input_dir / "sample_input_part_1.txt")
#                  or a raw inline string (e.g. "1abc2\npqr3stu8vwx").
# - expected_answer: expected result for that sample (e.g. 142 or "xyz").
#                    Leave as None while scaffolding — entries with None are skipped rather
#                    than failing. Replace None with the puzzle's example answer once known.
PART1_SAMPLES: list[ac.SampleInput] = [
    (locations.input_dir / "sample_input_part_1.txt", 6),
]
PART2_SAMPLES: list[ac.SampleInput] = [
    (locations.input_dir / "sample_input_part_1.txt", None),  # or sample_input_part_2.txt if Part 2 differs
]


def parse_input(raw: str) -> defaultdict[int, set[int]]:
    """Parse wire descriptions into an undirected adjacency map ``{light_id: {neighbours}}``.

    Each line has the form ``<id>-<n1>,<n2>,...``; because wire connections are
    bidirectional and a light may only appear on the right-hand side, every edge
    is added in both directions.
    """
    adjacency: defaultdict[int, set[int]] = defaultdict(set)
    for line in raw.splitlines():
        first, *neighbours = map(int, re.findall(r"\d+", line))
        adjacency[first].update(neighbours)
        for neighbour in neighbours:
            adjacency[neighbour].add(first)

    return adjacency


def unfold_grid(adjacency: defaultdict[int, set[int]]) -> list[list[int]]:
    """Reconstruct the 2D ``N x N`` grid of light IDs from an undirected adjacency map.
    This is required to determine the location of each light.

    We position the lights like a typewriter, i.e. from one corner to the next, 
    then we start at the beginning of the next line, and so on.
    Any corner (degree ``2``) is placed at ``(0, 0)``; row ``0`` is traced along
    one degree-``<= 3`` border until the next corner, and every subsequent cell
    ``(col, row)`` is uniquely identified as the unplaced light adjacent to both
    its upper neighbour ``(col, row - 1)`` and left neighbour ``(col - 1, row)``.

    Returns:
        A 2D ``list[list[int]]`` indexed as ``grid[y][x]`` (arbitrary valid
        orientation up to rotation and reflection).
    """
    # Corners are the 4 lights with exactly 2 orthogonal neighbours
    corners = [light for light, neighbours in adjacency.items() if len(neighbours) == 2]
    start = min(corners) # e.g. corners = [696, 1268, 138, 58]

    # Walk along one outer border from the starting corner to the next corner to build row 0
    first_row = [start]
    placed: set[int] = {start}

    # Corner light has two adjacent lights. Let's pick one of them. Doesn't matter which.
    curr = min(adjacency[start]) 
    while True:
        first_row.append(curr)
        placed.add(curr)
        if len(adjacency[curr]) == 2: # we've reached the end of the row
            break
        # Stay on the outer edge (edge nodes have degree 3; the far corner has degree 2)
        (curr,) = (n for n in adjacency[curr] if n not in placed and len(adjacency[n]) <= 3)

    size = len(first_row)
    rows: list[list[int]] = [first_row]

    # Fill each remaining row using the unique shared unplaced neighbour of (above, left)
    for _ in range(1, size): # for this row
        prev_row = rows[-1]
        # Left-edge cell of the new row is the sole unplaced neighbour below prev_row[0]
        (first_in_row,) = (n for n in adjacency[prev_row[0]] if n not in placed)
        cur_row = [first_in_row]
        placed.add(first_in_row)

        for col in range(1, size): # now we walk the row
            # Interior/right cells are uniquely determined by their top & left neighbours
            shared = (adjacency[prev_row[col]] & adjacency[cur_row[col - 1]]) - placed
            (nxt,) = shared
            cur_row.append(nxt)
            placed.add(nxt)

        rows.append(cur_row)

    return rows


def peel_rings(data: defaultdict[int, set[int]]) -> list[set[int]]:
    """Peel concentric square rings inward from the border using level-order BFS.

    Because the orthogonal distance from any cell ``(r, c)`` to the border is
    ``min(r, c, N - 1 - r, N - 1 - c)``, starting from all border nodes
    (degree ``< 4``) and stepping one frontier at a time visits exact concentric
    squares, ending at the single middle light for odd ``N``.

    Returns:
        Ordered list of light-ID sets from the outermost rim (index ``0``) to
        the innermost centre ring (index ``-1``).
    """

    rings = [] # store ALL the rings

    # Outer rim: corners (degree 2) and edges (degree 3) form our initial BFS frontier
    ring = {light for light, neighbours in data.items() if len(neighbours) < 4}
    visited = set(ring) # all the outer ring are visited - we want the frontier to move _inwards_
    rings.append(ring)

    # Step inward one concentric ring at a time until every light has been visited
    while len(visited) < len(data):
        ring = {neighbour for light in ring for neighbour in data[light] if neighbour not in visited}
        visited |= ring
        rings.append(ring)

    assert len(rings[-1]) == 1 # the centre ring should be the single central light
    return rings


def visualise_part1(data: defaultdict[int, set[int]], output_path: Path, rings: list) -> Path:
    """Animate Part 1's concentric onion-peeling rings converging on the centre light.

    Unfolds the graph with :func:`unfold_grid`, colours each peeled ring from
    :func:`peel_rings` along a ``plasma`` gradient, highlights the final middle
    light in gold, and exports a crisp animated WebP via
    :class:`aoc_common.vis.FrameRecorder`.
    """
    grid_ids = unfold_grid(data)
    rings = rings if rings is not None else peel_rings(data) 
    size = len(grid_ids)
    pos_by_id = {light: (x, y) for y, row in enumerate(grid_ids) for x, light in enumerate(row)}

    # Palette: 0 = unpeeled dark slate, 1..k-1 = plasma gradient, k = bright gold centre
    cmap = plt.get_cmap("plasma")
    num_rings = len(rings)
    palette: list[tuple[int, int, int]] = [(15, 23, 42)]
    for i in range(max(1, num_rings - 1)):
        r, g, b, _ = cmap(0.15 + 0.72 * (i / max(1, num_rings - 2)))
        palette.append((int(r * 255), int(g * 255), int(b * 255)))
    palette.append((250, 204, 21))  # Gold highlight for the single middle light

    canvas = np.zeros((size, size), dtype=np.int32)
    scale = max(6, 420 // size)  # Target ~420 px wide with crisp NEAREST pixel scaling
    recorder = vis.FrameRecorder()
    recorder.add_grid(canvas, palette, scale=scale)

    for idx, ring in enumerate(rings, start=1):
        for light in ring:
            x, y = pos_by_id[light]
            canvas[y, x] = idx
        recorder.add_grid(canvas, palette, scale=scale)

    # Hold the final frame briefly so the gold centre light stands out before looping
    for _ in range(10):
        recorder.add_grid(canvas, palette, scale=scale)

    saved = recorder.save_webp(output_path, fps=8, quality=85)
    logger.info("Saved Part 1 onion-peeling animation -> %s (%d frames)", saved, len(recorder))
    return saved


def part1(data: defaultdict[int, set[int]]) -> int | str | None:
    """Solve Part 1: return the ID of the light in the exact centre of the square grid."""
    rings = peel_rings(data)

    if VISUALISE and len(data) > 9: # skip the sample data which is 3x3
        visualise_part1(data, locations.output_dir / "part1_onion_peel.webp", rings)

    # On an odd N x N grid, the innermost ring contains a single light — unpack to verify
    (middle,) = rings[-1]
    return middle


def part2(data: defaultdict[int, set[int]]) -> int | str | None:
    """Solve Part 2 and return the answer (or ``None`` while unimplemented)."""
    return None


def main(argv: Sequence[str] | None = None) -> int:
    """Run sample validation and puzzle parts via the shared Rich runner."""
    return ac.run_puzzle(
        year=YEAR,
        day=DAY,
        part1=part1,
        part2=part2,
        parse_input=parse_input,
        part1_samples=PART1_SAMPLES,
        part2_samples=PART2_SAMPLES,
        locations=locations,
        logger=logger,
        argv=argv,
    )


if __name__ == "__main__":
    raise SystemExit(main())
