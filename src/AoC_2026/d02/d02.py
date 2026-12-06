"""Author: Darren
Date: 06/12/2026

Solving https://adventofcode.com/2026/day/2 — Fulminating Farmland

A farm robot starts on a red ('r') waypoint along a fixed, endlessly repeating
six-colour track ('roygbvroygbv...'). Each letter in the input program instructs
the robot to advance strictly forward to the next waypoint of that colour.

Part 1:
    Step through an :func:`itertools.cycle` of ``WAYPOINT_COLOURS`` for each
    instruction in the program and accumulate the total distance travelled.

Part 2:
    Rearrange the program so every move travels as far forward as possible:
    group identical colours into contiguous blocks (each repeat moves 6) ordered
    by reverse-cycle distance from 'r' (``"rvbgyo"``), then reuse ``part1()`` to
    compute the total distance.
"""

import logging
from collections import Counter
from collections.abc import Sequence
from itertools import cycle

import aoc_common.aoc_commons as ac  # General AoC utils

# Set these to the current puzzle (updated automatically by scripts/create_year.sh and `aoc new-year`)
YEAR: int = 2026
DAY: int = 2

locations = ac.get_aoc_locations(YEAR, DAY, __file__)
logger = logging.getLogger(locations.script_name)

# Sample checks: list of (sample_source, expected_answer) pairs verified before real input.
# - sample_source: Path to a file in input/ (e.g. locations.input_dir / "sample_input_part_1.txt")
#                  or a raw inline string (e.g. "1abc2\npqr3stu8vwx").
# - expected_answer: expected result for that sample (e.g. 142 or "xyz").
#                    Leave as None while scaffolding — entries with None are skipped rather
#                    than failing. Replace None with the puzzle's example answer once known.
PART1_SAMPLES: list[ac.SampleInput] = [
    ("obbvb", 16),
    ("roygbv", 11),
    ("vbgyor", 30),
    ("vvvvvv", 35),
]
PART2_SAMPLES: list[ac.SampleInput] = [
    ("rybryb", 32),
    ("vrvbvg", 33),
    ("groovyyoyo", 55),
    ("roygbvroygbvroygbv", 103),
]

WAYPOINT_COLOURS = "roygbv"

def parse_input(raw: str) -> list[str]:
    """Split raw puzzle input into lines (the robot program is on line 0)."""
    return raw.splitlines()


def part1(data: list[str]) -> int | str | None:
    """Return the total distance travelled along the repeating waypoint cycle."""
    waypoint_stream = cycle(WAYPOINT_COLOURS) # repeating cycle of these waypoints
    program = data[0] # e.g. "obbvb"

    distance = 0
    next_waypoint = next(waypoint_stream) # consume initial 'r'
    for instr in program:
        next_waypoint = "" # reset in case of repeating waypoint
        while next_waypoint != instr:
            next_waypoint = next(waypoint_stream)
            distance += 1
    
    return distance


def part2(data: list[str]) -> int | str | None:
    """Rearrange the program for maximum distance per step and return total distance."""
    # reverse all the waypoints after 'r'
    waypoints_by_distance = WAYPOINT_COLOURS[0] + WAYPOINT_COLOURS[:0:-1]
    program = data[0] # e.g. "obbvb"
    waypoint_counts = Counter(program)
    best = "".join(colour * waypoint_counts[colour] for colour in waypoints_by_distance)
    return part1([best])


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
