# Advent of Code 2026 — Day 3: Foggy Forest (Part 1)

## Story Context

The Christmas train pulls into a misty forest where the Elves are collecting **petrichor** — and they need the highest-quality natural-forest petrichor they can find. Trouble is, nobody can remember whether this stretch of woodland is natural or artificial. Because artificial forests are planted on regular grids, trees tend to form predictable geometric patterns even after years of neglect. The Elves hand you a map of the area to check.

## Rules & Input Format

- Your puzzle input is a 2D character grid representing the forest:
  - `#` marks a **tree**.
  - `.` marks **empty ground**.
- You need to count how many **grid-aligned squares** have a tree (`#`) at all **four corners**.
- Squares can be any positive side length (from `1` step between adjacent corners up to the width/height of the grid), and they may overlap, nest inside one another, or share corners — what matters is only that all four corners of a grid-aligned square contain `#`.
- Only **axis-aligned** (horizontal/vertical) squares count here — tilted/rotated squares are not included in Part 1.

## Sample Input

The puzzle gives ten example maps of increasing complexity. A few representative ones:

One square (`1`):

```text
#...#
.....
.....
.....
#...#
```

Two squares (`2` — nested):

```text
#..#
.##.
.##.
#..#
```

Five squares (`5` — four small `2×2`-step squares and one large `4×4`-step outer square):

```text
#.#.#
.....
#.#.#
.....
#.#.#
```

Thirty squares (`30` — full `5×5` grid of trees):

```text
#####
#####
#####
#####
#####
```

## Worked Trace

For the `5×5` all-trees grid (`#####` × 5), counting grid-aligned squares by side length (distance between corners):

| Side Length (corner spacing) | Valid Positions | Count |
| :---: | :---: | ---: |
| `1` | `4 × 4` | `16` |
| `2` | `3 × 3` | `9` |
| `3` | `2 × 2` | `4` |
| `4` | `1 × 1` | `1` |
| **Total** | | **`30`** |

All ten example maps from the puzzle description are wired into `PART1_SAMPLES`:

| Example | Description | Expected Squares |
| :---: | :--- | ---: |
| 1–4 | Single square (outer, offset, adjacent, noisy grid) | `1` |
| 5–8 | Two squares (nested, shared corner, overlapping, noisy) | `2` |
| 9 | `3×3` lattice of trees (`#.#.#` ...) | `5` |
| 10 | Dense `5×5` grid of trees (`#####` × 5) | `30` |

## Goal

**Analyse your map of all the trees in the area. How many squares does the map contain?**
