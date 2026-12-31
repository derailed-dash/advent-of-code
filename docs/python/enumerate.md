---
title: Enumerate and Enum
description: "Loop counters and 2D grid indexing with enumerate(), named constants with Enum/StrEnum/IntEnum/Flag, best practices, anti-patterns, and when not to use enums in Python >=3.13."
tags:
  - name: Enumerate
    link: https://realpython.com/python-enumerate/
  - name: Enum (Python Docs)
    link: https://docs.python.org/3/library/enum.html
  - name: Classes and Objects
    link: /python/classes
  - name: Dataclasses and NamedTuples
    link: /python/dataclasses
  - name: Modern Python Ergonomics
    link: /python/modern_python
  - name: Reusable Code
    link: /python/reusable_code
---
*(Don't confuse the two: **`enumerate()`** is a built-in function that adds a counter to a loop; **`Enum`** is a class from the `enum` module for defining a fixed set of named constants.)*

## Page Contents

- [`enumerate()` — Numbering Loops](#enumerate--numbering-loops)
  - [Basics and `start=`](#basics-and-start)
  - [Common AoC Use Cases](#common-aoc-use-cases)
  - [`enumerate()` Best Practices & Anti-Patterns](#enumerate-best-practices--anti-patterns)
- [`Enum` — Fixed Sets of Named Constants](#enum--fixed-sets-of-named-constants)
  - [The `Enum` Data Type](#the-enum-data-type)
  - [Choosing the Right `Enum` Variant](#choosing-the-right-enum-variant)
  - [`StrEnum` (Python 3.11+)](#strenum-python-311)
  - [Looking Up, Iterating, and Matching](#looking-up-iterating-and-matching)
  - [Example: `Enum` for 2D Grid Directions](#example-enum-for-2d-grid-directions)
  - [`Enum` Best Practices](#enum-best-practices)
  - [`Enum` Anti-Patterns & When *Not* to Use One](#enum-anti-patterns--when-not-to-use-one)
- [Examples](#examples)

## `enumerate()` — Numbering Loops

`enumerate()` wraps any iterable and yields `(index, item)` pairs — much cleaner than managing a manual counter variable.

### Basics and `start=`

```python
names = ("Darren", "Josh", "Julie")
print(list(enumerate(names)))
# Output: [(0, 'Darren'), (1, 'Josh'), (2, 'Julie')]

for i, name in enumerate(names):
    print(f"{i}: {name}")
```

Output:

```text
0: Darren
1: Josh
2: Julie
```

Pass `start=` whenever you want 1-based numbering (for example line numbers or scoring):

```python
for i, name in enumerate(names, start=1):
    print(f"{i}: {name}")
```

Output:

```text
1: Darren
2: Josh
3: Julie
```

### Common AoC Use Cases

1. **Parsing 2D grids into `(x, y)` coordinates** (used in [`aoc_common`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/aoc_common/aoc_commons.py){:target="_blank"}, [2021 Day 20](/2021/20), and [2022 Day 24](/2022/24)):
   ```python
   grid_lines = [".#.", "#.#", "..."]
   walls = {
       (x, y)
       for y, row in enumerate(grid_lines)
       for x, cell in enumerate(row)
       if cell == "#"
   }
   print(walls)
   # Output: {(1, 0), (0, 1), (2, 1)}  (set order may vary)
   ```
2. **1-based scoring and log numbering** (used in [`src/aoc_common/runner.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/aoc_common/runner.py){:target="_blank"} and inspired by [2020 Day 22](/2020/)):
   ```python
   deck = [3, 2, 1]
   score = sum(pos * card for pos, card in enumerate(deck, start=1))
   print(score)
   # Output: 10
   ```
3. **Walking backwards while keeping original indices** (used in [2021 Day 23](/2021/23)):
   ```python
   hall = [".", "A", ".", "B"]

   # Keeps original indices: (3, 'B'), (2, '.'), (1, 'A'), (0, '.')
   for idx, item in reversed(list(enumerate(hall))):
       if item != ".":
           print(idx, item)
   ```
   *(Be careful: `enumerate(reversed(hall))` **re-numbers** from `0` instead of preserving `3` and `1`!)*
4. **Multi-dimensional NumPy grids:** Reach for `np.ndenumerate(arr)` when you need `(z, y, x)` tuple indices directly (used in [2020 Day 17](/2020/)).

### `enumerate()` Best Practices & Anti-Patterns

- **Avoid `for i in range(len(items)):`** when you just want both the index and the item — `for i, item in enumerate(items):` is shorter, faster to read, and works on generators and sets too.
- **Avoid `for _, item in enumerate(items):`** — if you throw away the index, drop `enumerate()` and write `for item in items:`.
- **Use `start=1` instead of `i + 1`** inside loops and f-strings.
- **Avoid manual `i = 0 ... i += 1`** unless the index only advances conditionally.

---

## `Enum` — Fixed Sets of Named Constants

### The `Enum` Data Type

An `Enum` groups a **fixed, known set of related constants** under one namespace:

```python
from enum import Enum

class Vector(Enum):
    """Enumeration of 4 orthogonal directions."""
    N = (0, -1)
    E = (1, 0)
    S = (0, 1)
    W = (-1, 0)

for direction in Vector:
    print(f"{direction.name}: {direction.value}")

print(Vector.N)        # Vector.N
print(Vector.N.name)   # N
print(Vector.N.value)  # (0, -1)
```

Why it beats loose global constants or raw strings:

- **No silent typos:** `Vector.NORTH` fails immediately with `AttributeError`, and IDEs autocomplete valid members.
- **Immutable & hashable:** Safe to use as `dict` keys, `set` elements, and `@cache` arguments.
- **Iterable & typed:** Loop over every valid option with `for d in Vector:` and use `Vector` directly in type hints.

### Choosing the Right `Enum` Variant

| Type | Inherits From | Use When | Watch Out For |
| :--- | :--- | :--- | :--- |
| **`Enum`** | `object` | General named constants, rich payloads (tuples, [`Point`](/python/dataclasses)), or state names | Must use `.value` to access the underlying value |
| **`StrEnum`** *(3.11+)* | `str`, `Enum` | Text tokens, JSON/API values, CLI choices, AoC commands (`"U"`, `"D"`, `"L"`, `"R"`) | Prefer over legacy `class Foo(str, Enum):` |
| **`IntEnum`** | `int`, `Enum` | Low-level numeric protocols where interop with plain `int` is required | `Status.OK == Priority.HIGH` can accidentally be `True`! |
| **`Flag` / `IntFlag`** | Bitmask enum | Combinable boolean options / permissions (`Read \| Write`) | Overkill when options are mutually exclusive |
| **`auto()`** | Helper value | The exact value doesn't matter — only distinct member identity | Values may shift if you reorder members |

### `StrEnum` (Python 3.11+)

In AoC, inputs constantly use string tokens like `"U"`, `"D"`, `"L"`, `"R"`. `StrEnum` gives you autocomplete and type safety **while comparing directly with strings** (no `.value` needed):

```python
from enum import StrEnum

class Direction(StrEnum):
    UP = "U"
    DOWN = "D"
    LEFT = "L"
    RIGHT = "R"

assert Direction.UP == "U"
assert Direction("R") is Direction.RIGHT
```

### Looking Up, Iterating, and Matching

- **Reverse lookup by value:** `Direction("U")` returns `Direction.UP` — and raises `ValueError` cleanly if `"X"` isn't a valid member.
- **Lookup by name:** `Direction["UP"]` returns `Direction.UP` (raises `KeyError` on unknown name).
- **Safe comparison in `match` / `case`:** Dotted enum members (`case Direction.UP:`) compare by **value** rather than capturing a variable name (see [Watching Out for Bare-Name Capture](/python/modern_python#watching-out-for-bare-name-capture)).

### Example: `Enum` for 2D Grid Directions

Combining a frozen slotted [`@dataclass`](/python/dataclasses) with an `Enum` of step vectors keeps grid code clean and readable (the same core idea behind [`aoc_common.Vectors`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/aoc_common/aoc_commons.py){:target="_blank"} and [2022 Day 23](/2022/23)):

```python
from __future__ import annotations
from collections.abc import Iterable
from dataclasses import dataclass
from enum import Enum

@dataclass(frozen=True, slots=True)
class Point:
    """Immutable 2D coordinate with vector addition."""
    x: int
    y: int

    def __add__(self, other: Point) -> Point:
        return Point(self.x + other.x, self.y + other.y)

    def all_neighbours(self) -> set[Point]:
        """Return all 8 orthogonal and diagonal neighbours."""
        return {self + v.value for v in Vector}

    def get_neighbours(self, directions: Iterable[Vector]) -> set[Point]:
        return {self + v.value for v in directions}

    def __repr__(self) -> str:
        return f"P({self.x},{self.y})"

class Vector(Enum):
    """8 compass directions as (dx, dy) Point offsets."""
    N = Point(0, -1)
    NE = Point(1, -1)
    E = Point(1, 0)
    SE = Point(1, 1)
    S = Point(0, 1)
    SW = Point(-1, 1)
    W = Point(-1, 0)
    NW = Point(-1, -1)

start = Point(10, 10)
print(start.get_neighbours([Vector.NW, Vector.N, Vector.NE]))
```

> **Why plain `Enum` instead of `StrEnum` here?** `StrEnum` is only for string values (like `"U"`, `"D"`, `"L"`, `"R"`). Here, each member holds a `Point(dx, dy)` object you can add directly — switching to `StrEnum` would fail with `TypeError` (or stringify the coordinate). If you need both string parsing *and* offsets, define `Direction(StrEnum)` and give it a `.delta` property (or a mapping dict) returning `Point(dx, dy)`.

### `Enum` Best Practices

- **Use `ALL_CAPS` for member names** (PEP 8 convention for constants).
- **Use `is` for identity comparisons** against a plain `Enum` member (`if state is State.DONE:`).
- **Add `@unique`** (from `enum`) whenever duplicate values would be a bug:
  ```python
  from enum import Enum, unique

  @unique
  class MineralType(Enum):
      ORE = 0
      CLAY = 1
      OBSIDIAN = 2
      GEODE = 3
  ```
- **Attach small methods or properties** directly onto an `Enum` (for example `direction.turn_right()`) instead of scattering parallel helper dicts across your module.
- **Pair `match` / `case` with `typing.assert_never()`** (3.11+) so `pyright` flags any unhandled enum member statically.

### `Enum` Anti-Patterns & When *Not* to Use One

Knowing when to **skip** `Enum` is just as important:

- **Dynamic or unbounded values:** Don't model user IDs, file paths, or values discovered at runtime from puzzle input as an `Enum` — use a `dict`, `set`, or `dataclass`.
- **Tiny one-off scripts or pure key→value tables:** If you only map `"#"` → `"wall"` in one 20-line function, a plain `dict` (or `Literal["U", "D", "L", "R"]` in a type hint / [Pydantic](/python/pydantic) model) is simpler and less ceremony.
- **Accidental value aliasing:** Without `@unique`, two members sharing a value become *aliases* — iterating `for m in MyEnum:` silently skips the second name.
- **Reaching for `IntEnum` unnecessarily:** Because `IntEnum` subclasses `int`, unrelated enums can compare equal (`Colour.RED == ErrorCode.NOT_FOUND` if both equal `1`). Use plain `Enum` unless you genuinely need integer arithmetic or C-style interop.
- **Forgetting `.value` on a plain `Enum`:** Passing `Vector.N` into code expecting `(0, -1)` fails (or compares `False` against `(0, -1)`). Use `Vector.N.value` — or `StrEnum` / `IntEnum` when transparent comparison is genuinely intended.

## Examples

- **Using `enumerate()`:**
  - [2020 Day 22](/2020/) — 1-based deck scoring
  - [2021 Day 23](/2021/23) — `reversed(list(enumerate(...)))` with original indices
  - [2022 Day 3](/2022/3) — enumerating ordinals
  - [2022 Day 22](/2022/22) — enumerating characters in input
  - [2022 Day 24](/2022/24) — enumerating rows and columns
- **Using `Enum`:**
  - [2015 Day 22](/2015/22) — `SpellType(Enum)`
  - [2022 Day 17](/2022/17) — `ShapeType(Enum)` and Shape factory
  - [2022 Day 19](/2022/19) — `MineralType(Enum)`
  - [2022 Day 23](/2022/23) — `Vector(Enum)` for elf movement
  - [`aoc_common.Vectors`](/python/reusable_code) — shared 2D directional enum
