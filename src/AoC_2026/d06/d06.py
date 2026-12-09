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
    Reconstruct the 2D grid via :func:`unfold_grid`, test all 8 orthogonal
    orientations (``np.fliplr`` + ``np.rot90``) to match the relative vectors
    between anchor lights ``1``, ``2``, and ``3``, compute the airfield
    translation shift, and return the ``x,y`` coordinates of the target light
    (``2026`` on real input; ``7`` on the ``3 x 3`` sample).
"""

import logging
import re
from collections import defaultdict
from collections.abc import Sequence
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from rich.progress import track

import aoc_common.aoc_commons as ac  # General AoC utils
import aoc_common.vis as vis

# Set these to the current puzzle (updated automatically by scripts/create_year.sh and `aoc new-year`)
YEAR: int = 2026
DAY: int = 6
VISUALISE: bool = False  # Set True to export the Part 1 onion-peeling WebP to output/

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
    (locations.input_dir / "sample_input_part_1.txt", "12,22"),
]

# Part 2 anchor coordinates (light_id -> target Point) and target light ID
SAMPLE_ANCHORS: dict[int, ac.Point] = {1: ac.Point(11, 20), 2: ac.Point(10, 22), 3: ac.Point(12, 20)}
SAMPLE_TARGET_ID: int = 7

REAL_ANCHORS: dict[int, ac.Point] = {1: ac.Point(47, 30), 2: ac.Point(29, 59), 3: ac.Point(56, 35)}
REAL_TARGET_ID: int = 2026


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


def visualise_part1(
    data: defaultdict[int, set[int]],
    output_path: Path,
    rings: list[set[int]] | None = None,
) -> Path:
    """Animate Part 1's concentric onion-peeling rings converging on the centre light.

    Unfolds the graph with :func:`unfold_grid`, colours each peeled ring from
    :func:`peel_rings` along a ``plasma`` gradient, highlights the final middle
    light in gold, and exports a crisp animated WebP via
    :class:`aoc_common.vis.FrameRecorder`.
    """
    grid_ids = unfold_grid(data)  # Get the 2D grid of light IDs
    rings = rings if rings is not None else peel_rings(data)
    size = len(grid_ids)

    # Create a dict of light IDs mapped to coords
    pos_by_id = {light: (x, y) for y, row in enumerate(grid_ids) for x, light in enumerate(row)}

    # Use Matplotlib's colormap ("cmap") registry as a convenient gradient
    # cmap is a function mapping a float in 0.0..1.0 to an (r, g, b, alpha) colour in 0.0..1.0
    cmap = plt.get_cmap("plasma") # uniform purple -> magenta -> orange -> yellow gradient
    # Sample evenly across 0.15..0.87 (skipping near-black start and saving bright yellow for the centre)
    ring_colours: list[vis.RGB] = [
        (int(r * 255), int(g * 255), int(b * 255))
        for r, g, b, _ in (cmap(float(t)) for t in np.linspace(0.15, 0.87, max(1, len(rings) - 1)))
    ]
    # Lookup table: 0 = unpeeled dark slate, 1..k-1 = ring gradient, k = gold middle light
    palette: list[vis.Colour] = ["#0F172A", *ring_colours, "gold"]

    # 2D integer canvas matching the grid: every cell starts at 0 (unpeeled dark slate)
    canvas = np.zeros((size, size), dtype=np.int32)
    # Pick an integer pixel size per light targeting ~420 px overall 
    scale = max(6, 420 // size) # 6 px minimum floor so cells stay visible)

    # FrameRecorder buffers PIL frames in memory and encodes them straight to animated WebP/GIF/MP4
    recorder = vis.FrameRecorder()
    # Frame 0: blank dark-slate canvas before any rings have peeled
    recorder.add_grid(canvas, palette, scale=scale)

    # Paint each peeled ring (index 1 = outer rim .. index len(rings) = gold centre) and snapshot a frame
    for idx, ring in enumerate(track(rings, description="Rendering rings..."), start=1):
        for light in ring:
            x, y = pos_by_id[light]
            canvas[y, x] = idx  # NumPy indexes rows first: [y, x]
        recorder.add_grid(canvas, palette, scale=scale)

    # Repeat the final frame 10 times (~1.25 s at 8 fps) so the gold centre stands out before looping
    for _ in range(10):
        recorder.add_grid(canvas, palette, scale=scale)

    # Encode all buffered frames into a compact looping animated WebP (no ffmpeg needed)
    saved = recorder.save_webp(output_path, fps=8, quality=85, show_progress=True)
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


def find_point_for_light(grid_arr: np.ndarray, light_id: int) -> ac.Point:
    y, x = np.argwhere(grid_arr == light_id)[0]
    return ac.Point(int(x), int(y))

def part2(data: defaultdict[int, set[int]]) -> int | str | None:
    """Solve Part 2: orient and translate the unfolded grid to return ``x,y`` for the target light.

    Tries all 8 symmetries (original and horizontal mirror, each
    rotated 0/90/180/270 degrees) until the vectors from anchor light ``1`` to
    lights ``2`` and ``3`` match the airfield anchor coordinates, then shifts
    the target light's local position into airfield coordinates.
    """

    # Each anchor is a dict of [id, Point]
    if REAL_TARGET_ID in data:
        anchors, target_id = REAL_ANCHORS, REAL_TARGET_ID
    else:
        anchors, target_id = SAMPLE_ANCHORS, SAMPLE_TARGET_ID

    # Get the vectors to get from anchor 1 to the other two anchors
    delta_1_to_2 = anchors[2] - anchors[1]
    delta_1_to_3 = anchors[3] - anchors[1]

    grid = unfold_grid(data) # 2d grid of IDs

    # Convert to NumPy array since it has functions for flipping and rotation
    arr = np.array(grid)
    for base in (arr, np.fliplr(arr)): # original and mirror
        for k in range(4): # 4 rotations per flip
            arr_config = np.rot90(base, k)

            # locate where these anchor IDs live in our config
            points_for_ids: dict[int, ac.Point] = {} 
            for light_id in anchors:
                points_for_ids[light_id] = find_point_for_light(arr_config, light_id)

            # Check if the vectors between these points match the vectors of our anchors
            if ((points_for_ids[2] - points_for_ids[1] == delta_1_to_2) and
                    (points_for_ids[3] - points_for_ids[1] == delta_1_to_3)):

                # If they do, then find the delta between our ID 1 and anchor ID 1
                shift = anchors[1] - points_for_ids[1]

                # And add this delta to the location of the target ID
                target_locn = find_point_for_light(arr_config, target_id) + shift
                return f"{target_locn.x},{target_locn.y}"

    raise ValueError("No orientation matched the anchor coordinates.")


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
