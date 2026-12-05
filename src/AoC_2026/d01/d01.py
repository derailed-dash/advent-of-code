"""Author: Darren
Date: 05/12/2026

Solving https://adventofcode.com/2026/day/1 — Dusty Shed

Each line of the puzzle input is a numeric container ID representing an item
type stored in the North Pole shed. Both parts count container ID frequencies
with :class:`collections.Counter` and multiply the selected IDs using
:func:`math.prod`.

Part 1:
    Find the three most common container IDs using ``Counter.most_common(3)``
    and return their product.

Part 2:
    Find the three least common container IDs using ``Counter.most_common()[-3:]``
    and return their product.
"""

import logging
from collections import Counter
from collections.abc import Sequence
from math import prod

import aoc_common.aoc_commons as ac  # General AoC utils

# Set these to the current puzzle (updated automatically by scripts/create_year.sh and `aoc new-year`)
YEAR: int = 2026
DAY: int = 1

locations = ac.get_aoc_locations(YEAR, DAY, __file__)
logger = logging.getLogger(locations.script_name)

# Sample checks: list of (sample_source, expected_answer) pairs verified before real input.
# - sample_source: Path to a file in input/ (e.g. locations.input_dir / "sample_input_part_1.txt")
#                  or a raw inline string (e.g. "1abc2\npqr3stu8vwx").
# - expected_answer: expected result for that sample (e.g. 142 or "xyz").
#                    Leave as None while scaffolding — entries with None are skipped rather
#                    than failing. Replace None with the puzzle's example answer once known.
PART1_SAMPLES: list[ac.SampleInput] = [
    (locations.input_dir / "sample_input_part_1.txt", 186276),  # e.g. (..., 142) or ("inline\nsample", 142)
]
PART2_SAMPLES: list[ac.SampleInput] = [
    (locations.input_dir / "sample_input_part_1.txt", 193050),  # or sample_input_part_2.txt if Part 2 differs
]


def parse_input(raw: str) -> list[str]:
    """Split raw puzzle input into one container ID string per line."""
    return raw.splitlines()


def part1(data: list[str]) -> int | str | None:
    """Return the product of the three most frequently occurring container IDs."""
    ids = map(int, data)
    id_counts = Counter(ids)
    top_3 = id_counts.most_common(3)
    return prod(item_id for item_id, _ in top_3)


def part2(data: list[str]) -> int | str | None:
    """Return the product of the three least frequently occurring container IDs."""
    ids = map(int, data)
    id_counts = Counter(ids)
    bottom_3 = id_counts.most_common()[-3:]
    return prod(item_id for item_id, _ in bottom_3)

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
