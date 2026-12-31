---
title: Comprehensions & Generators
description: "List, set, and dictionary comprehensions, conditional filtering, lazy generator expressions, and yield generator functions in Python >=3.13 — with real Advent of Code examples and best practices."
main_img:
  name: That's convenient
  link: /assets/images/convenient.png
tags:
  - name: Collection Comprehensions
    link: https://www.geeksforgeeks.org/comprehensions-in-python/
  - name: Sets
    link: /python/sets
  - name: Dataclasses and NamedTuples
    link: /python/dataclasses
  - name: Modern Python Ergonomics
    link: /python/modern_python
---
## Page Contents

- [Overview & Quick Comparison](#overview--quick-comparison)
- [List Comprehensions](#list-comprehensions)
  - [Finding Adjacent Points Example](#finding-adjacent-points-example)
- [Nested Comprehensions (and the Grid Aliasing Trap)](#nested-comprehensions-and-the-grid-aliasing-trap)
- [Multi-Sequence Comprehensions](#multi-sequence-comprehensions)
  - [Creating Cartesian Coordinates](#creating-cartesian-coordinates)
  - [Creating Neighbour Deltas](#creating-neighbour-deltas)
- [Dictionary Comprehensions](#dictionary-comprehensions)
  - [Square Numbers & Inverted Dictionaries](#square-numbers--inverted-dictionaries)
  - [Filtering a Dictionary (2022 Day 15)](#filtering-a-dictionary-2022-day-15)
- [Filtering vs Transforming](#filtering-vs-transforming)
- [Set Comprehensions](#set-comprehensions)
- [Generators & Generator Expressions](#generators--generator-expressions)
  - [Lazy Evaluation & Memory Savings](#lazy-evaluation--memory-savings)
  - [Gotcha: Generators Are Single-Use](#gotcha-generators-are-single-use)
  - [Aggregating & Short-Circuiting (`sum`, `any`, `all`, `next`)](#aggregating--short-circuiting-sum-any-all-next)
  - [Generator Functions with `yield`](#generator-functions-with-yield)
- [When *Not* to Use a Comprehension](#when-not-to-use-a-comprehension)

## Overview & Quick Comparison

In Python, a **comprehension** is a concise shorthand for building a collection by looping over an existing iterable. Swapping the outer brackets changes what Python builds — without changing the inner syntax:

![Anatomy of Python list, set, and generator comprehensions](/assets/images/python-comprehension-anatomy.png)

| Form | Syntax | Duplicates | Lookup Speed | Evaluation / Memory | Reusable? |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **List comprehension** | `[expr for x in it]` | Allowed | `O(n)` scan | Eager (full list in RAM) | Yes |
| **Set comprehension** | `{expr for x in it}` | Removed | `O(1)` hash | Eager (hashable items only) | Yes |
| **Dict comprehension** | `{k: v for x in it}` | Unique keys | `O(1)` key hash | Eager (hashable keys only) | Yes |
| **Generator expression** | `(expr for x in it)` | Allowed | Streamed only | **Lazy** (one item at a time) | **No (single-use)** |

> **Empty-braces trap:** `{}` creates an empty **`dict`**, not an empty `set`. Always write `set()` for an empty set.

## List Comprehensions

Here is how we might use a `for` loop to compute the first 10 cube numbers:

```python
cube_numbers = []
for num in range(1, 11):
    cube_numbers.append(num**3)

print(cube_numbers)
```

Output:

```text
[1, 8, 27, 64, 125, 216, 343, 512, 729, 1000]
```

Using a list comprehension shrinks that to one readable line:

```python
cube_numbers = [num**3 for num in range(1, 11)]
print(cube_numbers)
```

### Finding Adjacent Points Example

Here we store four `(dx, dy)` step vectors and use tuple unpacking inside a list comprehension to generate all four orthogonal neighbours of a [`Point`](/python/dataclasses):

```python
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class Point:
    x: int
    y: int

vectors = [
    (0, 1),   # up
    (1, 0),   # right
    (0, -1),  # down
    (-1, 0),  # left
]

point = Point(3, 2)
print(f"Starting point: {point}")

neighbours = [Point(point.x + dx, point.y + dy) for dx, dy in vectors]
print(f"Neighbours: {neighbours}")
```

Output:

```text
Starting point: Point(x=3, y=2)
Neighbours: [Point(x=3, y=3), Point(x=4, y=2), Point(x=3, y=1), Point(x=2, y=2)]
```

## Nested Comprehensions (and the Grid Aliasing Trap)

A comprehension nested inside another comprehension builds a **multi-dimensional list** (a list of lists):

```python
vals = [[x * y for y in range(3)] for x in range(5)]
print(vals)
# Output: [[0, 0, 0], [0, 1, 2], [0, 2, 4], [0, 3, 6], [0, 4, 8]]
```

That is equivalent to:

```python
vals = []
for x in range(5):
    inner = []
    for y in range(3):
        inner.append(x * y)
    vals.append(inner)
```

### Classic AoC Bug: `[[0] * cols] * rows`

When initialising a 2D grid, **never** multiply an outer list containing a mutable row:

```python
# BROKEN: all 3 rows point to the EXACT same list object in memory!
bad_grid = [[0] * 3] * 3
bad_grid[0][0] = 9
print(bad_grid)
# Output: [[9, 0, 0], [9, 0, 0], [9, 0, 0]]

# SAFE: the comprehension builds a fresh row list on every iteration
good_grid = [[0] * 3 for _ in range(3)]
good_grid[0][0] = 9
print(good_grid)
# Output: [[9, 0, 0], [0, 0, 0], [0, 0, 0]]
```

## Multi-Sequence Comprehensions

A multi-sequence comprehension flattens nested loops into a **single** list. **Loop-order rule:** read the `for` clauses **left-to-right** — they execute in the exact same outer-to-inner order as nested `for` statements.

### Creating Cartesian Coordinates

```python
points = [(x, y) for x in range(5) for y in range(3)]

# Equivalent to:
points = []
for x in range(5):
    for y in range(3):
        points.append((x, y))
```

Output:

```text
[(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 2), (3, 0),
(3, 1), (3, 2), (4, 0), (4, 1), (4, 2)]
```

### Creating Neighbour Deltas

Generate the 8 `(dx, dy)` offsets surrounding `(0, 0)`:

```python
delta = 1
adjacent_deltas = [
    (dx, dy)
    for dx in range(-delta, delta + 1)
    for dy in range(-delta, delta + 1)
    if (dx, dy) != (0, 0)
]
print(adjacent_deltas)
```

Output:

```text
[(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
```

## Dictionary Comprehensions

Build a `dict` in one expression with `{key_expr: value_expr for item in iterable}`:

### Square Numbers & Inverted Dictionaries

```python
squares = {i: i**2 for i in range(6)}
print(squares)
# Output: {0: 0, 1: 1, 2: 4, 3: 9, 4: 16, 5: 25}

# Swap keys and values (when values are unique and hashable)
inverted = {value: key for key, value in squares.items()}
print(inverted)
# Output: {0: 0, 1: 1, 4: 2, 9: 3, 16: 4, 25: 5}
```

### Filtering a Dictionary (2022 Day 15)

In [2022 Day 15](/2022/15) ([`more_sensors_and_beacons.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2022/d15_beacon_exclusion_zone/more_sensors_and_beacons.py){:target="_blank"}), a single dict comprehension narrows down only the sensors whose Manhattan range reaches a target row:

```python
close_sensors = {
    s: r for s, r in self.sensor_range.items() if abs(s.y - row) <= r
}
```

## Filtering vs Transforming

Beginners frequently mix up where `if` belongs. There are two different positions:

```python
nums = [1, 2, 3, 4, 5, 6]

# 1. FILTER (if at the END) — keeps only matching items (list may shrink)
evens = [n for n in nums if n % 2 == 0]
# [2, 4, 6]

# 2. TRANSFORM (if/else BEFORE `for`) — keeps every item (same length)
labels = ["even" if n % 2 == 0 else "odd" for n in nums]
# ['odd', 'even', 'odd', 'even', 'odd', 'even']
```

When filtering depends on an expression you also want to **keep** (like a regex match or an expensive helper call), use the **walrus operator (`:=`)** so you only compute it once (see also [Small Daily Ergonomics](/python/modern_python#small-daily-ergonomics)):

```python
import re

pattern = re.compile(r"mul\((\d+),(\d+)\)")
lines = ["noop", "mul(6,7)", "end"]

products = [
    int(m.group(1)) * int(m.group(2))
    for line in lines
    if (m := pattern.fullmatch(line))
]
print(products)
# Output: [42]
```

## Set Comprehensions

A set comprehension (`{expr for x in iterable}`) builds a [`set`](/python/sets) directly — deduplicating automatically and giving `O(1)` membership tests. Remember that every element must be **hashable** (for custom objects, use `tuple`, `NamedTuple`, or `@dataclass(frozen=True, slots=True)`).

### Parsing Sparse Grid Coordinates

```python
lines = [".#.", "#.#", "..."]
walls = {
    (x, y)
    for y, row in enumerate(lines)
    for x, ch in enumerate(row)
    if ch == "#"
}
print(walls)
# Output: {(1, 0), (0, 1), (2, 1)}  (set order may vary)
```

### Real AoC Examples: Frontier Peeling & Repo Tooling

In [2026 Day 6](/2026/6) ([`d06.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2026/d06/d06.py){:target="_blank"}), set comprehensions drive an entire iterative peeling loop cleanly without duplicate queue entries:

```python
# Initial frontier: nodes with fewer than 4 neighbours
ring = {light for light, neighbours in data.items() if len(neighbours) < 4}

# Next frontier: unique unvisited neighbours of the current ring
ring = {
    neighbour
    for light in ring
    for neighbour in data[light]
    if neighbour not in visited
}
```

And in this repository's own CLI ([`src/aoc_common/cli.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/aoc_common/cli.py){:target="_blank"}), a set comprehension collects unique solved days from notebook cells:

```python
solved_days = {
    day_num
    for day_num, blocks in day_code_cells.items()
    if _is_notebook_day_solved(blocks)
}
```

## Generators & Generator Expressions

A **generator** is a lazy iterator: instead of computing and storing every value in RAM up front, it produces **one value on demand**, pauses its state, and resumes when you ask for the next value.

### Lazy Evaluation & Memory Savings

Wrap a comprehension in parentheses `(...)` instead of `[...]` to create a **generator expression**:

```python
import sys

list_comp = [n**2 for n in range(100_000)]
gen_expr = (n**2 for n in range(100_000))

print(f"list size: {sys.getsizeof(list_comp):,} bytes")
print(f"gen size:  {sys.getsizeof(gen_expr):,} bytes")
```

Typical output:

```text
list size: 800,984 bytes
gen size:  208 bytes
```

The list allocates space for all 100,000 integers immediately; the generator stays ~200 bytes regardless of whether `range` has 10 items or 100 million.

### Gotcha: Generators Are Single-Use

Because a generator streams values without storing them, **you can only loop over it once**. A second pass silently yields nothing:

```python
gen = (n**2 for n in range(4))
print("First pass:", list(gen))   # [0, 1, 4, 9]
print("Second pass:", list(gen))  # []  <-- already exhausted!
```

You can also pull items one at a time with `next(gen)` — Python raises `StopIteration` when the stream ends (or returns a default if you call `next(gen, None)`). If you need to iterate multiple times or index by position (`items[2]`), build a `list` instead.

### Aggregating & Short-Circuiting (`sum`, `any`, `all`, `next`)

When a generator expression is the **only** argument to a function, you can omit the extra pair of parentheses — avoiding a throwaway intermediate list:

```python
# Sum of the first 10 cube numbers (no temporary list allocated)
total = sum(num**3 for num in range(1, 11))
print(total)  # 3025

# Counting matching items (2021 Day 5 style)
counts = {(0, 0): 1, (1, 1): 3, (2, 2): 2}
overlaps = sum(1 for c in counts.values() if c >= 2)
print(overlaps)  # 2

# Enumerate scoring (2020 Day 22 style)
deck = [3, 2, 1]
score = sum((i + 1) * card for i, card in enumerate(deck))
print(score)  # 10

# Short-circuiting checks — stop at the FIRST deciding element!
nums = [3, 5, 8, 10, 12]
print(any(n % 2 == 0 for n in nums))                       # True (stops at 8)
print(all(n > 0 for n in nums))                            # True
print(next((n for n in nums if n % 2 == 0), None))         # 8 (stops at 8)
```

Note that `any()`, `all()`, and `next((...), default)` **short-circuit**: on a million-item stream, they stop the instant the answer is known. *(Remember: unlike `sum`, `any`, and `all`, `next((...), None)` takes two arguments, so the generator expression keeps its inner parentheses.)*

### Generator Functions with `yield`

When the logic is too complex for a one-line generator expression — loops, branches, recursion, infinite sequences, or stateful simulations — write a **generator function** using `yield` instead of `return`:

```python
from collections.abc import Iterator
from itertools import islice

def fibonacci() -> Iterator[int]:
    """Yield the infinite Fibonacci sequence lazily."""
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b

# Slice an infinite stream safely with itertools.islice
print(list(islice(fibonacci(), 8)))
# Output: [0, 1, 1, 2, 3, 5, 8, 13]
```

What happens when you call `fibonacci()`?
- Calling it does **not** run the loop body immediately — it returns a generator object.
- Each `next()` runs until the next `yield`, hands back that value, and **freezes all local variables** (`a` and `b`) until the next step.
- In AoC, `yield` shines for **lazy neighbour iteration** (`yield_neighbours()` in [`aoc_common`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/aoc_common/aoc_commons.py){:target="_blank"}), **streaming outputs from a [Virtual Machine](/python/virtual_machines)** (even one that loops forever!), and **memory-safe DFS / BFS candidate generation**.

*(Tip: use `yield from sub_iterable` to delegate cleanly to another iterable or recursive generator without writing a wrapper `for x in sub: yield x` loop.)*

## When *Not* to Use a Comprehension

Comprehensions are great until they hurt readability:

- **Never use a comprehension purely for side effects** (e.g. `[print(x) for x in items]` or `[seen.add(x) for x in items]`). It wastes memory building a list of `None`s — use a normal `for` loop.
- **Avoid deep nesting or complex logic:** If a comprehension needs multiple `if` clauses, three `for` loops, or takes more than ~2–3 lines to read comfortably, write a plain `for` loop or a small `yield` generator function instead.
- **Use a normal `for` loop when debugging step-by-step:** It is much easier to drop a breakpoint or `logger.debug()` line inside a regular loop body.
