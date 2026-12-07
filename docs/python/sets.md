---
title: Sets
description: Working with unique collections, set algebra, membership tests, and hashable dataclass points in Python.
main_img:
  name: binary
  link: /assets/images/sets.png
tags: 
  - name: Python Sets
    link: https://www.tutorialspoint.com/python_data_structure/python_sets.htm
  - name: classes
    link: /python/classes
---
**Sets** are really useful when we want to store a number of unique items, but we don't care about the order of those items.

Python sets have these attributes:

- They cannot contain duplicate items.  Adding a duplicate item simply does nothing.
- The items in the set must be _immutable_. I.e. objects that can't be modified and which are _hashable_. For this reason, it can be extremely convenient to use the [dataclass](/python/classes#dataclass) when defining your own objects for use in sets, with `frozen=True` and `slots=True`.
- Items in the set are _unordered_. Thus, items are not _indexable_.  (Though, if you want an ordered set, you can create your own implementation.)

You should consider using sets whenever you need to:

- Count how many items in a collection are unique.
- Perform set algebra, such as:
  - Determine if an object already exists in another set (membership).
  - Determine which items overlap, across two different sets.

## Quick Demo

```python
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class Point:
    """Point class, which stores x and y."""
    x: int
    y: int
    
point_a = Point(5, 10)
point_b = Point(6, 5)
point_c = Point(5, 10)   # this is a duplicate (non-unique) point
point_d = Point(20, 30)

points: set[Point] = set()
points.add(point_a)
points.add(point_b)
points.add(point_c)

print(f"Points contains {len(points)} points.")   # We've only added 2 unique points

print(f"Point c is in points? {point_c in points}")  # Because c and a are actually the same
print(f"Point d is in points? {point_d in points}")  # We haven't added this

# We can make a points list like this...
points_list = [point_a, point_b, point_c, point_d]  # 4 items
print(f"Points_list contains {len(points_list)} points.")   # still four items
print(f"Points_list: {points_list}")

# And now we can convert it to a set
# This is a convenient way to strip out duplicates from any collection!
points_set = set(points_list)
print(f"Points_set contains {len(points_set)} points.")   # now 3 items
print(f"Points_set: {points_set}")
```

Output:

```text
Points contains 2 points.
Point c is in points? True
Point d is in points? False
Points_list contains 4 points.
Points_list: [Point(x=5, y=10), Point(x=6, y=5), Point(x=5, y=10), Point(x=20, y=30)]
Points_set contains 3 points.
Points_set: {Point(x=5, y=10), Point(x=20, y=30), Point(x=6, y=5)}
```

## Set Algebra

Mathematical _set algebra_ is easily achieved using Python sets. For example, we can use set algebra to determine when one `set` _contains_ another `set`, any _intersection_ of sets, any _difference_ between sets, and any _union_ that is created by combining sets. If you're unfamiliar with _set theory_, but you understand **Venn diagrams**, then guess what... You pretty much understand _set theory!_

| Set Relationship | Looks like |
| :--- | :--- |
| Union (`|`) | ![Set union](/assets/images/set_union.png) |
| Intersection (`&`) | ![Set intersection](/assets/images/set_intersection.png) |
| Difference (`-`) | ![Set difference](/assets/images/set_difference.png) |
| Symmetric Difference (`^`) | ![Symmetric difference](/assets/images/symmetric_diff.png) |
| Superset / Contains (`>=` or proper `>`) | ![Set superset](/assets/images/set_superset.png) |
| Subset (`<=` or proper `<`) | Proper subset of another set: `A < B` (or `A <= B`) |

### Set Operations, `frozenset`, and Common Gotchas

```python
a = {1, 2, 3}
b = {3, 4, 5}

print(a | b)  # Union:                {1, 2, 3, 4, 5}
print(a & b)  # Intersection:         {3}
print(a - b)  # Difference:           {1, 2}
print(a ^ b)  # Symmetric difference: {1, 2, 4, 5}

a.discard(99)  # Safe removal: does nothing if 99 is absent (unlike a.remove(99), which raises KeyError)
```

Two classic Advent of Code set gotchas:
- **Empty set syntax:** `{}` creates an empty `dict`, **not** a `set`! Always write `set()` for an empty set.
- **Sets of sets (`frozenset`):** Because a `set` is mutable, it is unhashable and cannot be placed inside another `set`, used as a `dict` key, or passed to `@functools.cache`. Wrap it in an immutable `frozenset(...)` whenever a BFS state or cache key needs a collection of items (e.g. `frozenset` of collected keys).

## Examples

- [Unique points visited - 2015 Day 3](/2015/3)
- [Passports and valid field sets - 2020 Day 4](https://github.com/derailed-dash/Advent-of-Code/tree/master/src/AoC_2020){:target="_blank"}
- [Intersecting beacon coordinates - 2021 Day 19](/2021/19)
- [Common items in rucksacks - 2022 Day 3](/2022/3)
