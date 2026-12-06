"""Author: Darren
Date: 06/12/2026

Solving https://adventofcode.com/2026/day/3 — Foggy Forest

Given a 2D forest map of trees ('#') and ground ('.'), count the number of
squares whose four corners all fall on trees. Tree coordinates are parsed into
a ``set[ac.Point]`` for O(1) corner membership checks.

Part 1:
    Count grid-aligned squares by treating each tree as a top-left corner and
    testing every valid side length ``delta`` extending right and down.

Part 2:
    Count both axis-aligned and rotated squares by iterating pairs of trees
    ``(tl, tr)`` with edge vector ``(dx, dy)`` where ``dx >= 1`` and ``dy >= 0``
    (identifying each square uniquely by its top/top-left corner), then rotating
    the edge vector 90° clockwise to ``(-dy, +dx)`` to check ``bl`` and ``br``.
"""

import logging
from collections.abc import Sequence

import aoc_common.aoc_commons as ac  # General AoC utils

# Set these to the current puzzle (updated automatically by scripts/create_year.sh and `aoc new-year`)
YEAR: int = 2026
DAY: int = 3

locations = ac.get_aoc_locations(YEAR, DAY, __file__)
logger = logging.getLogger(locations.script_name)

# Sample checks: list of (sample_source, expected_answer) pairs verified before real input.
# - sample_source: Path to a file in input/ (e.g. locations.input_dir / "sample_input_part_1.txt")
#                  or a raw inline string (e.g. "1abc2\npqr3stu8vwx").
# - expected_answer: expected result for that sample (e.g. 142 or "xyz").
#                    Leave as None while scaffolding — entries with None are skipped rather
#                    than failing. Replace None with the puzzle's example answer once known.
PART1_SAMPLES: list[ac.SampleInput] = [
    ("#...#\n.....\n.....\n.....\n#...#", 1),
    (".#..#\n.....\n.....\n.#..#\n.....", 1),
    (".....\n.....\n.##..\n.##..\n.....", 1),
    ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 1),
    ("#..#\n.##.\n.##.\n#..#", 2),
    ("#...#\n.....\n..#.#\n.....\n#.#.#", 2),
    ("#...#..\n.......\n..#...#\n.......\n#...#..\n.......\n..#...#", 2),
    (".##..\n.##.#\n.....\n#.##.\n..##.", 2),
    ("#.#.#\n.....\n#.#.#\n.....\n#.#.#", 5),
    ("#####\n#####\n#####\n#####\n#####", 30),
]
PART2_SAMPLES: list[ac.SampleInput] = [
    ("#...#\n.....\n.....\n.....\n#...#", 1),
    (".#...\n....#\n.....\n#....\n...#.", 1),
    ("..#..\n.....\n#...#\n.....\n..#..", 1),
    ("....#..\n.......\n#......\n.......\n......#\n.......\n..#....", 1),
    ("#..#..#\n.......\n.......\n#..#..#\n.......\n.......\n#..#..#", 6),
    ("..#....\n....#..\n.#....#\n...#...\n#....#.\n..#....\n....#..", 6),
    ("#.###\n.##.#\n##.##\n.#.#.\n.##.#", 5),
    ("#######\n#######\n#######\n#######\n#######\n#######\n#######", 196),
]


def parse_input(raw: str) -> tuple[int, int, set[ac.Point]]:
    """Parse the forest grid into ``(width, height, tree_points)``."""
    lines = raw.splitlines()

    trees = {ac.Point(x, y) for y, row in enumerate(lines)
                            for x, col in enumerate(row)
                            if col == "#" }

    return (len(lines[0]), len(lines), trees)

def part1(data: tuple[int, int, set[ac.Point]]) -> int | str | None:
    """Count all grid-aligned squares whose four corners are trees."""

    width, height, trees = data
    squares = 0

    # Iterate over all trees and look for axis-aligned squares extending right and down
    for tree in trees:
        max_side = min((width-1) - tree.x, (height-1) - tree.y)
        for delta in range(1, max_side+1):
            # Check if TR, BL, and BR are all trees
            if all(corner in trees 
                        for corner in (ac.Point(tree.x + delta, tree.y),
                                       ac.Point(tree.x, tree.y + delta),
                                       ac.Point(tree.x + delta, tree.y + delta))):
                squares += 1

    return squares


def part2(data: tuple[int, int, set[ac.Point]]) -> int | str | None:
    """Count all axis-aligned and rotated squares whose four corners are trees."""
    _, _, trees = data
    squares = 0

    # Treat each tree as the unique top (or top-left) corner of a candidate square
    for tl in trees:
        # Pair with any tree strictly to the right (dx >= 1) and at or below (dy >= 0)
        for tr in trees:
            dx = tr.x - tl.x
            dy = tr.y - tl.y

            if dx >= 1 and dy >= 0:
                # Rotate the top edge vector (dx, dy) 90° clockwise to (-dy, +dx)
                bl = ac.Point(tl.x - dy, tl.y + dx)
                br = ac.Point(tr.x - dy, tr.y + dx)

                if bl in trees and br in trees:
                    squares += 1

    return squares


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
