---
title: 2D Rotations, Reflections, and Translations
description: Practical Advent of Code patterns for flipping, rotating, and translating 2D grids and coordinates — both with NumPy (np.rot90, np.fliplr) and pure Python (zip, tuple maths, and complex numbers).
main_img:
  name: Day 6 Part 2 Grid Alignment
  link: /assets/images/2026-06-part2-alignment.png
tags:
  - name: NumPy
    link: /python/numpy
  - name: Grid Geometry
    link: /python/grid_geometry
  - name: Complex Numbers
    link: /python/complex
  - name: Reusable Code (ac.Point)
    link: /python/reusable_code
---
## Page Contents

- [Why 8 Orientations? (The Dihedral Group D4)](#why-8-orientations-the-dihedral-group-d4)
- [Approach 1: The NumPy Way (`np.rot90` and `np.fliplr`)](#approach-1-the-numpy-way-np_rot90-and-np_fliplr)
- [Approach 2: Pure Python — Rotating a 2D List (`zip`)](#approach-2-pure-python--rotating-a-2d-list-zip)
- [Approach 3: Pure Python — Transforming Sparse `(x, y)` Coordinates](#approach-3-pure-python--transforming-sparse-x-y-coordinates)
- [Approach 4: Complex Numbers (`z * 1j`)](#approach-4-complex-numbers-z--1j)
- [Aligning Orientation + Translation with Anchor Points](#aligning-orientation--translation-with-anchor-points)
- [When to Use Which Approach](#when-to-use-which-approach)
- [AoC Examples in This Repository](#aoc-examples-in-this-repository)

## Why 8 Orientations? (The Dihedral Group D4)

A huge number of Advent of Code puzzles hand you a 2D tile, shape, or grid and tell you it can be **rotated** and/or **flipped** (mirrored). Every square has **exactly 8 distinct orientations** (mathematically, the dihedral group *D4*):

- **4 rotations** of the original grid: `0°`, `90°`, `180°`, `270°`
- **4 rotations** of a single mirror flip (horizontal or vertical — either one works!): `0°`, `90°`, `180°`, `270°`

Notice a handy shortcut: you **never** need to test both a horizontal flip *and* a vertical flip separately, because flipping vertically is identical to flipping horizontally and rotating `180°` (and transposing `.T` is just `fliplr` + `90° CCW`). One flip × 4 rotations always covers every possible 2D symmetry (including transposing rows/columns and swapping `y`-up vs `y`-down!):

![All 8 distinct orientations of an asymmetric F tile showing 4 rotations of the original and 4 rotations of fliplr](/assets/images/python-grid-transforms-d4.png){:.no-mat}

## Approach 1: The NumPy Way (`np.rot90` and `np.fliplr`)

When your grid is dense (a rectangular 2D array of characters or integers), [NumPy](/python/numpy) makes generating all 8 orientations a 3-line job:

```python
import numpy as np
from collections.abc import Iterator


def all_orientations_np(grid: np.ndarray) -> Iterator[np.ndarray]:
    """Yield all 8 rotations and reflections of a 2D NumPy array."""
    for base in (grid, np.fliplr(grid)):
        for k in range(4):
            yield np.rot90(base, k)
```

- `np.fliplr(grid)` flips left-to-right (reverses columns).
- `np.rot90(base, k)` rotates `90°` **counter-clockwise** `k` times (`k = -1` rotates `90°` clockwise).
- **Watch out for `(y, x)` indexing:** NumPy stores rows first (`axis 0 = y`) and columns second (`axis 1 = x`), so `np.argwhere(oriented == target)[0]` returns `(y, x)` rather than `(x, y)` (see [Why NumPy Uses `(y, x)`](/python/numpy#why-numpy-uses-row-col--ie-y-x)).

## Approach 2: Pure Python — Rotating a 2D List (`zip`)

No NumPy? Rotating a `list[list[T]]` (or `list[str]`) by `90°` clockwise in pure Python is a classic one-liner using [`zip`](/python/zip):

```python
from collections.abc import Iterator


def rotate_cw[T](grid: list[list[T]]) -> list[list[T]]:
    """Rotate a 2D list 90 degrees clockwise."""
    return [list(row) for row in zip(*grid[::-1], strict=True)]


def flip_horizontal[T](grid: list[list[T]]) -> list[list[T]]:
    """Mirror a 2D list left-to-right."""
    return [row[::-1] for row in grid]


def all_orientations_list[T](grid: list[list[T]]) -> Iterator[list[list[T]]]:
    """Yield all 8 rotations and reflections of a 2D Python list."""
    for base in (grid, flip_horizontal(grid)):
        current = base
        for _ in range(4):
            yield current
            current = rotate_cw(current)
```

**Why `zip(*grid[::-1])` works:**
1. `grid[::-1]` reverses the rows so the bottom row comes first.
2. `zip(*...)` transposes rows into columns — so the first column (read bottom-to-top) becomes the new top row (read left-to-right), which is an exact `90°` clockwise turn!

> **What does `[T]` mean in `def rotate_cw[T](grid: list[list[T]]) -> list[list[T]]:`?**
> That's Python 3.12+ **generic type-parameter syntax** (PEP 695, replacing the older `T = TypeVar("T")` boilerplate). `T` is a placeholder meaning *"any single element type"* — so it tells type checkers like `pyright` that passing a `list[list[int]]` returns a `list[list[int]]`, and passing a `list[list[str]]` returns a `list[list[str]]`, without having to write separate functions or lose type safety with `Any`. At runtime, Python ignores `[T]` completely.

## Approach 3: Pure Python — Transforming Sparse `(x, y)` Coordinates

When your puzzle stores a **sparse set of points** (`set[ac.Point]` or `set[tuple[int, int]]`) rather than a dense grid — like falling polyominoes, sparse star fields, or lattice squares — transforming the coordinates directly avoids allocating a 2D array at all.

On a screen/grid coordinate system (`+x` right, `+y` down), rotating a vector `(x, y)` around `(0, 0)`:

| Transform | Formula on `(x, y)` |
| :--- | :--- |
| **90° clockwise** | `(-y, x)` |
| **180°** | `(-x, -y)` |
| **90° counter-clockwise** | `(y, -x)` |
| **Horizontal mirror** | `(-x, y)` |
| **Vertical mirror** | `(x, -y)` |

Generating all 8 symmetries of any `set[ac.Point]` (optionally normalised back to `(0, 0)`):

```python
from collections.abc import Iterator
import aoc_common.aoc_commons as ac


def normalise(points: set[ac.Point]) -> frozenset[ac.Point]:
    """Translate a point cloud so its top-left bounding corner sits at (0, 0)."""
    min_x = min(p.x for p in points)
    min_y = min(p.y for p in points)
    return frozenset(ac.Point(p.x - min_x, p.y - min_y) for p in points)


def all_orientations_points(points: set[ac.Point]) -> Iterator[frozenset[ac.Point]]:
    """Yield all 8 rotated/reflected orientations of a sparse point set."""
    current = points
    for flipped in (False, True):
        pts = {ac.Point(-p.x, p.y) for p in current} if flipped else current
        for _ in range(4):
            yield normalise(pts)
            pts = {ac.Point(-p.y, p.x) for p in pts}  # 90° CW
```

## Approach 4: Complex Numbers (`z * 1j`)

If you represent 2D coordinates as [complex numbers](/python/complex) (`z = x + y*1j`):
- **Rotate 90°:** multiply by `1j` (`z * 1j`) or `-1j` (`z * -1j`).
- **Mirror horizontally / vertically:** `z.conjugate()` flips the imaginary (`y`) axis; `-z.conjugate()` flips the real (`x`) axis.
- **Translate by `(dx, dy)`:** simply add `dx + dy*1j`!

```python
def all_orientations_complex(points: set[complex]) -> list[set[complex]]:
    """Return all 8 orientations of a set of complex coordinates."""
    variants: list[set[complex]] = []
    for base in (points, {z.conjugate() for z in points}):
        for k in range(4):
            factor = 1j ** k
            variants.append({z * factor for z in base})
    return variants
```

## Aligning Orientation + Translation with Anchor Points

Sometimes a puzzle gives you an unfolded grid in an arbitrary orientation (`0..N-1`) and asks you to **snap it onto a larger world coordinate system** using known anchor points (as in [2026 Day 6: Obscured Airfield](/2026/6)).

Two anchor points aren't always enough if reflection is allowed (a line segment is symmetric across its own axis!), so puzzles provide **three non-collinear anchors** (`A`, `B`, `C`):

1. **Orientation check (translation-invariant!):** Compute the target relative vectors `d_AB = target[B] - target[A]` and `d_AC = target[C] - target[A]`. Because translation shifts every point by the same `(dx, dy)`, these relative vectors are **unchanged by translation** — they depend *only* on rotation and reflection!
2. **Loop over all 8 orientations:** For each orientation, locate local positions `pA`, `pB`, `pC`. The unique valid orientation satisfies `(pB - pA) == d_AB` and `(pC - pA) == d_AC`.
3. **Recover the translation shift:** `shift = target[A] - pA`. Every other local point `p` in that orientation now maps to `p + shift` in world coordinates!

![Day 6 Part 2 alignment showing Unfold -> Rotate & Flip -> Shift by (+10, +20)](/assets/images/2026-06-part2-alignment.png){:.no-mat}

## When to Use Which Approach

| Representation | Best Choice | Why |
| :--- | :--- | :--- |
| **Dense 2D grid** (`N × N` chars/ints) and NumPy already in use | **`np.fliplr` + `np.rot90`** | 3 lines, C-speed, plays cleanly with `np.argwhere` |
| **Dense 2D grid** with zero external deps | **`zip(*grid[::-1])`** | Idiomatic pure Python, great for small tiles/shapes |
| **Sparse point cloud / polyominoes / lattice squares** | **`ac.Point(-p.y, p.x)`** or **`complex` (`z * 1j`)** | No empty grid memory, instant `O(1)` set membership & `+ shift` translation |

## AoC Examples in This Repository

- **[2020 Day 20](https://github.com/derailed-dash/Advent-of-Code/tree/master/src/AoC_2020){:target="_blank"}** — *Jurassic Jigsaw*: rotating and flipping image tiles to stitch edges together
- **[2023 Day 14](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2023/Dazbo's_Advent_of_Code_2023.ipynb){:target="_blank"}** — *Parabolic Reflector Dish*: tilting a rock platform in four directions with `np.rot90`
- **[2025 Day 12](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2025/d12/d12.py){:target="_blank"}** — Rotating 2D shapes with `np.rot90`
- **[2026 Day 3](/2026/3)** — *Foggy Forest*: rotating a 2D edge vector `(dx, dy)` by 90° clockwise to `(-dy, +dx)` to detect tilted squares
- **[2026 Day 6](/2026/6)** — *Obscured Airfield*: testing all 8 `np.fliplr`/`np.rot90` symmetries + anchor-vector translation to snap a `41 × 41` grid onto airfield coordinates
