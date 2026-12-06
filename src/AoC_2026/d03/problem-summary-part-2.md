# Advent of Code 2026 — Day 3: Foggy Forest (Part 2)

## Story Context

Just as you wrap up your Part 1 count, one of the Elves mentions an important detail about the local afforestation protocols: the planted squares don't actually have to be aligned with the grid axes — they can be **rotated** at any angle!

## Rules & Input Format

- Same 2D grid input (`#` for trees, `.` for empty ground).
- Now you must count **all** squares whose four corners lie on `#` trees — both grid-aligned squares (from Part 1) **and** tilted/rotated squares at any angle whose four vertices still land on integer grid points.

## Sample Input

Part 2 gives eight example maps:

One square (`1` — tilted):

```text
.#...
....#
.....
#....
...#.
```

Six squares (`6` — four small axis-aligned squares, one tilted medium square, and one large outer square):

```text
#..#..#
.......
.......
#..#..#
.......
.......
#..#..#
```

Dense `7×7` grid (`196` squares):

```text
#######
#######
#######
#######
#######
#######
#######
```

## Worked Trace

All eight Part 2 example maps are wired into `PART2_SAMPLES`:

| Example | Description | Expected Squares |
| :---: | :--- | ---: |
| 1–4 | Single square (axis-aligned, tilted 3-1, diamond 2-2, tilted 4-2) | `1` |
| 5–6 | `3×3` lattice (axis-aligned and rotated — 4 small, 1 medium, 1 large) | `6` |
| 7 | Noisy `5×5` grid (only 1 axis-aligned in Part 1, 5 total with rotations) | `5` |
| 8 | Dense `7×7` grid of trees (`#######` × 7) | `196` |

## Goal

**Analyse your map again. Allowing for rotated squares, how many squares does the map contain?**
