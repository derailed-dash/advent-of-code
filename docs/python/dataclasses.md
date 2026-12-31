---
title: Dataclasses and NamedTuples
description: "Cutting class boilerplate in Python >=3.13 with @dataclass (frozen, slots, field, __post_init__) and lightweight typing.NamedTuple — plus when to step up to Pydantic."
tags:
  - name: Dataclasses Documentation
    link: https://docs.python.org/3/library/dataclasses.html
  - name: Understanding Dataclasses
    link: https://www.geeksforgeeks.org/understanding-python-dataclasses/
  - name: Classes and Objects
    link: /python/classes
  - name: Modern Python Ergonomics
    link: /python/modern_python#immutable-state-modelling-tuple-vs-namedtuple-vs-frozen-dataclass
  - name: Pydantic
    link: /python/pydantic
---

If you haven't already covered Python classes, attributes, methods, and hashing, start with [Classes and Objects](/python/classes) first.

## Page Contents

- [Overview](#overview)
- [Immutable (Frozen) Objects](#immutable-frozen-objects)
- [Field Properties](#field-properties)
- [Post_Init Processing](#post_init-processing)
- [Versus NamedTuple](#versus-namedtuple)
- [Examples](#examples)

## Overview

`@dataclass` is a very cool _decorator_ which helps us save time and effort by circumventing the need to write lots of repetitive [boilerplate code](https://en.wikipedia.org/wiki/Boilerplate_code){:target="_blank"}, when we want to create a _class_ that mostly serves the purpose of storing and exposing some data.

Cool things about a `dataclass`:

- The `__init__()` method is created implicitly for us. All we need to do is define the variables that we want to be initialised when the object is created.
- Defaults can be easily specified for our instance variables.
- They can be _mutable_ or _immutable_. We define a `dataclass` as _immutable_ by simply adding `frozen=True`. If we then try to change an instance variable, a `FrozenInstanceError` (a subclass of `AttributeError`) will be thrown.
- Adding `slots=True` (Python 3.10+) eliminates the per-instance `__dict__`, reducing memory footprint significantly and speeding up attribute access. Pairing `@dataclass(frozen=True, slots=True)` is modern best practice for coordinates and puzzle state representations.
- If we make `eq=True` (which is the _default_), then an implicit `__eq__()` method is created for us, which compares objects by generating a `tuple` from all its fields. But we can even specify which fields to include in the comparison, and which to ignore!
- If we make both `eq=True` and `frozen=True`, then an implicit `__hash__()` method is created for us.

To make something a `dataclass`, simply add `@dataclass` before the class definition. You will also need to import `dataclass`.

Here is a `Point` class implemented as a `dataclass` — much shorter than writing `__init__()`, `__repr__()`, `__eq__()`, and `__hash__()` by hand:

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Point:
    """ Point class, which stores x and y """
    x: int
    y: int

# Now let's test our Point class...
point_a = Point(5, 10)
print(point_a)
point_b = Point(6, 5)
print(point_b)
point_c = Point(5, 10)
print(point_c)

print(f"point_a == point_b? {point_a == point_b}")
print(f"point_a == point_c? {point_a == point_c}")

points = set()
points.add(point_a)

if point_b in points:
    print("point_b already in points")

if point_c in points:
    print("point_c already in points")
```

## Immutable (Frozen) Objects

Add `frozen=True` if you want the dataclass to be immutable. Pairing `frozen=True` with `slots=True` provides optimal memory layout and hashing behaviour:

```python
@dataclass(frozen=True, slots=True)
class Point2D:
    """ Our immutable, slotted point data class """
    x: int
    y: int
```

Note that with a frozen dataclass, you can't modify any attributes after the `__init__()`. However, there is a standard workaround to allow you to use `__post_init__()`:

```python
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Rectangle:
    width: int
    height: int
    area: int = field(init=False)

    def __post_init__(self) -> None:
        # bypass immutability and set the derived field
        object.__setattr__(self, "area", self.width * self.height)
```

## Field Properties

Useful for not only setting defaults, but also for changing field behaviour. For example here, we want a field to be ignored in equality checks:

```python
from dataclasses import dataclass, field


@dataclass(frozen=True, eq=True)
class Amphipod:
    type: str
    moving: int = field(default=0, compare=False, hash=False)
```

We can even supply a `default_factory`, rather than `default`, passing a function that sets the initial value (for example `field(default_factory=list)`).

## Post_Init Processing

The `__post_init__()` method runs AFTER the `__init__()` method for an object. A common use case is to initialise variables that are not supplied during object instantiation.

In this example, `initial_posn` has `init=False`, meaning it is not initialised (or expected) by the `__init__()` method. Instead, it is set programmatically in the `__post_init__()` method.

Also, we have defined two class variables:

```python
from dataclasses import dataclass, field
from typing import ClassVar


@dataclass
class Robot:
    """ A robot that wanders the warehouse. It has a starting position and fixed velocity. """

    posn: Point  # current position
    velocity: Point

    # Instance variable to store the initial position
    initial_posn: Point = field(init=False)

    # Class variables - for efficiency
    width: ClassVar[int] = 0
    height: ClassVar[int] = 0

    def __post_init__(self) -> None:
        """ Set initial_posn after initialisation """
        self.initial_posn = self.posn

    def posn_at_t(self, t: int) -> Point:
        """ Return the position at time t """
        new_x = (self.initial_posn.x + t * self.velocity.x) % Robot.width
        new_y = (self.initial_posn.y + t * self.velocity.y) % Robot.height
        return Point(new_x, new_y)

    def move(self) -> Point:
        """ Increment the current position by the velocity vector """
        new_x = (self.posn.x + self.velocity.x) % Robot.width
        new_y = (self.posn.y + self.velocity.y) % Robot.height
        self.posn = Point(new_x, new_y)
        return self.posn
```

## Versus NamedTuple

Similar to using `dataclass`, Python also has something called a `NamedTuple`. This allows us to define an immutable class with attributes, but it behaves like a tuple.

A `NamedTuple` is very similar to a frozen (immutable) `dataclass`. However, `NamedTuple` is significantly more lightweight in terms of memory usage and creation time. This makes it an excellent choice when you need to create **millions** of small objects (like points in a grid) and performance is paramount.

While you can define a `NamedTuple` using functional syntax, the modern and preferred way is to inherit from `typing.NamedTuple`. This allows you to define it just like a class, complete with type hints, methods, and properties!

```python
from typing import NamedTuple


class Point(NamedTuple):
    x: int
    y: int

    def __add__(self, other: "Point") -> "Point":
        return Point(self.x + other.x, self.y + other.y)

    @property
    def manhattan_distance(self) -> int:
        return abs(self.x) + abs(self.y)


# Usage
p1 = Point(1, 2)
p2 = Point(3, 4)
p3 = p1 + p2  # Point(x=4, y=6)
print(p3.manhattan_distance)  # 10
```

**Key Differences:**

| Feature | `NamedTuple` | `dataclass(frozen=True)` |
| :--- | :--- | :--- |
| **Mutability** | Always Immutable | Configurable (default mutable) |
| **Memory Overhead** | Very Low (like a tuple) | Higher (unless `slots=True`) |
| **Access** | By name (`p.x`) OR index (`p[0]`) | By name only (`p.x`) |
| **Inheritance** | Can inherit from `NamedTuple` | Can inherit from other classes |
| **Default Values** | Supported | Supported |

**Summary:** Use `dataclass` for most general-purpose classes where you need flexibility, mutability, or complex initialisation. Use `NamedTuple` when you need a lightweight, immutable data structure, especially if you are creating vast numbers of them. When you also need **runtime validation, coercion, or JSON Schema generation** at an input or API boundary, see [Pydantic — Validation, Parsing & Schemas](/python/pydantic).

## Examples

| Pattern / Feature | Where It's Used | What It Shows |
| :--- | :--- | :--- |
| **Simple data records** | [2015 Day 2](/2015/2), [2015 Day 14](/2015/14), [2016 Day 4](/2016/4) | Replacing repetitive `__init__` / `__repr__` boilerplate for boxes, reindeer, and encrypted rooms |
| **Defaults & game entities** | [2015 Day 22](/2015/22), [2025 Day 10](/2025/10), [2025 Day 12](/2025/12) | Structured puzzle objects with default attributes and helper methods |
| **Immutable, hashable state (`frozen=True`)** | [2016 Day 11](/2016/11), [2022 Day 15](/2022/15), [2022 Day 18](/2022/18), [2022 Day 19](/2022/19), [2022 Day 24](/2022/24) | Safe keys in `set`s and `dict`s during BFS, DFS, and 3D grid simulations |
| **Sortable heap tie-breakers (`frozen=True, order=True`)** | [2021 Day 15](/2021/15) | Ordering coordinates cleanly inside A\* / Dijkstra `heapq` priority queues |
| **Slotted + `Callable` (`frozen=True, slots=True`)** | [2026 Day 5](/2026/5) | Memory-lean `Button` dataclass holding a first-class action function |
| **Shared repo utilities (`frozen=True, order=True, slots=True`)** | [`aoc_commons.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/aoc_common/aoc_commons.py){:target="_blank"}, [`runner.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/aoc_common/runner.py){:target="_blank"} | Production `Point`, `Point3D`, `PartRunSummary`, and `PuzzleRunSummary` models |
| **`NamedTuple` for lightweight coordinates** | [2025 Day 4](/2025/4), [2025 Day 7](/2025/7) | Tuple-speed immutable points with named attributes |

Related guides:
- [Modern Python Ergonomics — `tuple` vs `NamedTuple` vs frozen `dataclass`](/python/modern_python#immutable-state-modelling-tuple-vs-namedtuple-vs-frozen-dataclass)
- [Pydantic — runtime validation with `BaseModel`](/python/pydantic)
