"""Author: Darren
Date: 07/12/2026

Solving https://adventofcode.com/2026/day/5 (Day 5: Rhythmic Factory)

Models the Elves' "fancy microwave" as a state-space graph where each displayed
integer is a node and each button press is a cost-1 transition to a new integer.
We parse the bracketed button labels once into callable :class:`Button` objects
and explore reachable states using Breadth-First Search (BFS).

Part 1:
    Starting from ``0``, find every distinct number reachable in at most 3
    button presses (0, 1, 2, or 3 presses) using BFS and return their sum.

Part 2:
    Starting from ``0``, find every distinct number reachable in *any* number
    of button presses when the display is capped at 4 digits (``<= 9999``;
    any press that would exceed 4 digits is a no-op) and return their sum.
"""

import logging
import re
from collections import deque
from collections.abc import Callable, Sequence
from dataclasses import dataclass

import aoc_common.aoc_commons as ac  # General AoC utils

# Set these to the current puzzle (updated automatically by scripts/create_year.sh and `aoc new-year`)
YEAR: int = 2026
DAY: int = 5

locations = ac.get_aoc_locations(YEAR, DAY, __file__)
logger = logging.getLogger(locations.script_name)

# Sample checks: list of (sample_source, expected_answer) pairs verified before real input.
PART1_SAMPLES: list[ac.SampleInput] = [
    (locations.input_dir / "sample_input_part_1.txt", 4268),
]
PART2_SAMPLES: list[ac.SampleInput] = [
    (locations.input_dir / "sample_input_part_1.txt", 35332647),
]


@dataclass(frozen=True, slots=True)
class Button:
    """A single fancy microwave button with its label and state-transition function.

    Attributes:
        label: Original bracketed label (e.g. ``"[*9]"``, ``"[oct]"``) for debugging.
        apply: A ``Callable[[int], int]`` — meaning any function (or lambda) that takes
            one ``int`` (the current display value) and returns one ``int`` (the new
            display value after pressing this button). Storing the function directly
            means we parse each button label once and call ``button.apply(val)`` fast
            inside the BFS loop.
    """

    label: str
    apply: Callable[[int], int]


def make_button(token: str) -> Button:
    """Build a :class:`Button` from an inner bracket token (e.g. ``'*9'``, ``'1->9'``, ``'oct'``).

    Using a factory function guarantees each lambda captures its own local values
    (e.g. ``factor``, ``divisor``, ``src``, ``dst``) cleanly without loop-binding bugs.
    """
    label = f"[{token}]"

    if token == "oct":
        # Replace displayed value with the digits of its base-8 (octal) representation
        # e.g. 123 -> f"{123:o}" == "173" -> int("173") == 173
        return Button(label, lambda val: int(f"{val:o}"))

    if token == "bksp":
        # Drop the rightmost decimal digit (single-digit values become 0)
        # e.g. 26 // 10 == 2, 2 // 10 == 0, 0 // 10 == 0
        return Button(label, lambda val: val // 10)

    if token.startswith("*"):
        factor = int(token[1:])
        return Button(label, lambda val: val * factor)

    if token.startswith("/"):
        divisor = int(token[1:])
        return Button(label, lambda val: val // divisor)

    if "->" in token:
        # Replace every occurrence of substring `src` with `dst`; int() strips leading zeros
        # e.g. 101 with [1->8] -> "808" -> 808; 0 with [0->8] -> "8" -> 8
        src, dst = token.split("->", maxsplit=1)
        return Button(label, lambda val: int(str(val).replace(src, dst)))

    if token.isdigit():
        # Append digits to the display; int("03") == 3 handles replacing initial 0 cleanly
        return Button(label, lambda val: int(f"{val}{token}"))

    raise ValueError(f"Unknown microwave button token: {label}")


def parse_input(raw: str) -> list[Button]:
    """Parse bracketed microwave buttons into a fresh list of :class:`Button` objects."""
    tokens = re.findall(r"\[([^\]]+)\]", raw)
    return [make_button(token) for token in tokens]


def bfs_reachable_values(
    buttons: list[Button],
    *,
    max_presses: int | None = None,
    max_value: int | None = None,
) -> dict[int, int]:
    """Find every display value reachable from ``0`` using Breadth-First Search (BFS).

    Args:
        buttons: Parsed microwave buttons available to press.
        max_presses: Optional press-count limit (Part 1 uses ``3``; ``None`` = unlimited).
        max_value: Optional maximum displayable value (Part 2 uses ``9999`` for the
            4-digit screen cap; any press producing ``nxt > max_value`` is a no-op).

    Returns:
        A dict mapping ``{display_value: fewest_presses_to_reach_it}``, starting from
        ``{0: 0}``. Because BFS explores states strictly in order of increasing press
        count, the first time we see any value is guaranteed to be its shortest path.
    """
    # FIFO queue of (current_display_value, presses_used_so_far)
    frontier: deque[tuple[int, int]] = deque([(0, 0)])
    # Tracks both which values we have already visited and the minimum presses to reach them
    distances: dict[int, int] = {0: 0}

    while frontier:
        current, presses = frontier.popleft()
        if max_presses is not None and presses == max_presses:
            continue  # Reached depth limit; do not press any further buttons from here

        next_presses = presses + 1
        for button in buttons:
            nxt = button.apply(current)
            if max_value is not None and nxt > max_value:
                continue  # Exceeds screen digit cap -> button does nothing (stays at `current`)

            # Mark visited on enqueue (not on pop) so the same value is never queued twice
            if nxt not in distances:
                distances[nxt] = next_presses
                frontier.append((nxt, next_presses))

    return distances


def part1(data: list[Button]) -> int | str | None:
    """Solve Part 1: sum every distinct value reachable in at most 3 button presses."""
    distances = bfs_reachable_values(data, max_presses=3)
    logger.debug("Reachable in <=3 presses: %d distinct values", len(distances))
    return sum(distances)


def part2(data: list[Button]) -> int | str | None:
    """Solve Part 2: sum every distinct value reachable with a 4-digit screen cap."""
    distances = bfs_reachable_values(data, max_value=9999)
    logger.debug("Reachable within 4 digits: %d distinct values", len(distances))
    return sum(distances)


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
