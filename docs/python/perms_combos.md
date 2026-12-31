---
title: Permutations, Combinations, Products and More
description: "Guide to Python itertools: choosing between permutations, combinations, combinations_with_replacement, and product, plus chain, cycle, pairwise, batched, real AoC patterns, and best practices."
main_img:
  name: perms-and-combos
  link: /assets/images/permutations-combinations-definition.png
tags:
  - name: Itertools
    link: https://docs.python.org/3/library/itertools.html
  - name: Comprehensions & Generators
    link: /python/comprehensions
  - name: Modern Python Ergonomics
    link: /python/modern_python
mathjax: true
---
## Page Contents

- [Overview of Permutations and Combinations](#overview-of-permutations-and-combinations)
- [Which Function Should I Use?](#which-function-should-i-use)
- [Product](#product)
- [Demonstrating With Code](#demonstrating-with-code)
- [Rolling Dice Examples](#rolling-dice-examples)
- [Common AoC Patterns](#common-aoc-patterns)
- [Chain (and `chain.from_iterable`)](#chain-and-chainfrom_iterable)
- [Cycle](#cycle)
- [Pairwise (Python 3.10+)](#pairwise-python-310)
- [Batched (Python 3.12+ / `strict=` in 3.13+)](#batched-python-312--strict-in-313)
- [Best Practices & Common Gotchas](#best-practices--common-gotchas)
- [AoC Examples](#aoc-examples)

## Overview of Permutations and Combinations

| | Permutations | Combinations |
| :--- | :--- | :--- |
| *What is it?* | The number of ways to arrange items | The number of ways to choose items |
| *Ordering* | Important | Irrelevant |
| *r items from n items* | \\(^nP_r = \frac{n!}{(n-r)!}\\) | \\(^nC_r = \frac{n!}{r!(n-r)!}\\) |
| *All 4 items from digits 1,2,3,4* | \\(^{4}P_4 = \frac{4!}{(4-4)!} = 4! = 24\\) | \\(^{4}C_4 = \frac{4!}{4!\,(4-4)!} = 1\\) |
| *All 4 items (outcomes)* | `1234, 1243, 1324, 1342, 1423, 1432, 2134, 2143, 2314, 2341, 2413, 2431, 3124, 3142, 3214, 3241, 3412, 3421, 4123, 4132, 4213, 4231, 4312, 4321` | `1234` |
| *3 items from digits 1,2,3,4* | \\(^{4}P_3 = \frac{4!}{(4-3)!} = 24\\) | \\(^{4}C_3 = \frac{4!}{3!\,(4-3)!} = 4\\) |
| *3 items (outcomes)* | `123, 124, 132, 134, 142, 143, 213, 214, 231, 234, 241, 243, 312, 314, 321, 324, 341, 342, 412, 413, 421, 423, 431, 432` | `123, 124, 134, 234` |
| *4 items from digits 0–9* | \\(^{10}P_4 = \frac{10!}{(10-4)!} = 5040\\) | \\(^{10}C_4 = \frac{10!}{4!\,(10-4)!} = 210\\) |

- **Permutations** 
  - A unique arrangement of a group of things.
  - Returns unique permutations of items, including their sequence. So, given the numbers `123`, `123` is a different permutation to `321`.
- **Combinations** return unique combinations of items, ignoring sequence. It is about _members_, not _order_. `123` and `321` are _the same_.

The number of permutations will be greater than the number of combinations.

## Which Function Should I Use?

Use this quick decision table whenever you need to generate pairs, subsets, or sequences:

| Function | Order Matters? | Repeats Allowed? | Count (selecting `r` from `n`) | Classic AoC Use Case |
| :--- | :---: | :---: | :--- | :--- |
| **`combinations(it, r)`** | No | No | `math.comb(n, r)` | Distinct pairs (distances, sums), subsets ([2020 Day 1](/2020/), [2025 Day 8](/2025/8)) |
| **`combinations_with_replacement(it, r)`** | No | Yes | `math.comb(n + r - 1, r)` | Mixing ingredients where duplicates count ([2015 Day 15](/2015/15)) |
| **`permutations(it, r)`** | Yes | No | `math.perm(n, r)` | Routes, seating orders, non-commutative pairs `a + b != b + a` ([2015 Day 9](/2015/9), [2021 Day 18](/2021/18)) |
| **`product(it, repeat=r)`** / **`product(*its)`** | Yes | Yes | `n ** r` | Multi-dice rolls, gear loadouts, nested grid loops ([2015 Day 21](/2015/21), [2021 Day 21](/2021/21)) |

## Product

We use `itertools.product()` to obtain the Cartesian product, i.e. the product of every item from each iterable supplied. If we pass two iterables of length `x` and `y` respectively, then the resulting iterable will have length `x*y`.

Also, we can use `product()` with the `repeat` attribute, to obtain the cartesian product of the iterable with itself.  E.g. with an iterable of length `x` repeated `n` times, the resulting iterable will have length `x**n`.

This can be a convenient way of iterating through multiple dimensions without writing nested loops.

## Demonstrating With Code

The `itertools` package provides `permutations()`, `combinations()`, and `product()` functions.

```python
from itertools import combinations, permutations, product

def convert_to_num(num_seq) -> str:
    """ Take a sequence of digits, and convert to a single str """
    return "".join(num_seq)

items = [str(val) for val in range(1, 5)]  # ['1', '2', '3', '4']
SELECTION_SZ = 3
print(f"items = {items}")

print("PERMUTATIONS")

# Get all the ways of ordering all the numbers...
perms = list(permutations(items))
print(f"Count of perms with size {len(items)}: {len(perms)}")
print(",".join(convert_to_num(perm) for perm in perms))

# Get all the ways of ordering 3 numbers from these four digits...
perms = list(permutations(items, SELECTION_SZ))
print(f"Count of perms with size {SELECTION_SZ}: {len(perms)}")
print(",".join(convert_to_num(perm) for perm in perms))

print("\nCOMBINATIONS")

# Get all the ways of picking all the numbers, where order doesn't matter...
combos = list(combinations(items, len(items)))
print(f"Count of combos with size {len(items)}: {len(combos)}")
print(",".join(convert_to_num(combo) for combo in combos))

# Get all the ways of picking 3 numbers from these four digits...
combos = list(combinations(items, SELECTION_SZ))
print(f"Count of combos with size {SELECTION_SZ}: {len(combos)}")
print(",".join(convert_to_num(combo) for combo in combos))

print("\nPRODUCT")

# Get all the ways of picking all the numbers...
prod_items = list(product(items, repeat=3))
print(f"Count of product with size {len(items)} and repeats=3: {len(prod_items)}")
print(",".join(convert_to_num(val) for val in prod_items))
```

Output:

```text
items = ['1', '2', '3', '4']
PERMUTATIONS
Count of perms with size 4: 24
1234,1243,1324,1342,1423,1432,2134,2143,2314,2341,2413,2431,3124,3142,3214,3241,3412,3421,4123,4132,4213,4231,4312,4321
Count of perms with size 3: 24
123,124,132,134,142,143,213,214,231,234,241,243,312,314,321,324,341,342,412,413,421,423,431,432

COMBINATIONS
Count of combos with size 4: 1
1234
Count of combos with size 3: 4
123,124,134,234

PRODUCT
Count of product with size 4 and repeats=3: 64
111,112,113,114,121,122,123,124,131,132,133,134,141,142,143,144,211,212,213,214,221,222,223,224,231,232,233,234,241,242,243,244,311,312,313,314,321,322,323,324,331,332,333,334,341,342,343,344,411,412,413,414,421,422,423,424,431,432,433,434,441,442,443,444
```

## Rolling Dice Examples

Imagine rolling two dice. 

```python
from itertools import combinations, combinations_with_replacement, product, permutations
 
die = list(range(1, 7))
print(f"One die: {die}")
 
# Cartesian product of throwing 2 dice
cp = list(product(die, repeat=2))
print("\nCARTESIAN PRODUCT")
print("All possible ways of throwing two dice:")
print(f"{cp}\nProduct count={len(cp)}")
 
# All unique permutations (order matters)
perms = list(permutations(die, 2))
print("\nPERMUTATIONS")
print("All unique permutations from two dice. A given number will not be repeated:")
print(f"{perms}\nCount of perms={len(perms)}")
 
# All unique combinations, disallowing the same number twice.  I.e. disallowing re-placement.
combos = list(combinations(die, 2))
print("\nCOMBINATIONS")
print("All unique combinations from two dice, ignoring throwing same on both dice:")
print(f"{combos}\nCount of combos={len(combos)}")
 
# All unique combinations, allowing re-placement
cwr = list(combinations_with_replacement(die, 2))
print("\nCOMBINATIONS WITH REPLACEMENT")
print("All unique combinations from two dice, including throwing same on both dice:")
print(f"{cwr}\nCount of combos={len(cwr)}")
```

Output:

```text
One die: [1, 2, 3, 4, 5, 6]

CARTESIAN PRODUCT
All possible ways of throwing two dice:
[(1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (3, 1), (3, 2), (3, 3), (3, 4), (3, 5), (3, 6), (4, 1), (4, 2), (4, 3), (4, 4), (4, 5), (4, 6), (5, 1), (5, 2), (5, 3), (5, 4), (5, 5), (5, 6), (6, 1), (6, 2), (6, 3), (6, 4), (6, 5), (6, 6)]    
Product count=36

PERMUTATIONS
All unique permutations from two dice. A given number will not be repeated:
[(1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (2, 1), (2, 3), (2, 4), (2, 5), (2, 6), (3, 1), (3, 2), (3, 4), (3, 5), (3, 6), (4, 1), (4, 2), (4, 3), (4, 5), (4, 6), (5, 1), (5, 2), (5, 3), (5, 4), (5, 6), (6, 1), (6, 2), (6, 3), (6, 4), (6, 5)]
Count of perms=30

COMBINATIONS
All unique combinations from two dice, ignoring throwing same on both dice:
[(1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (2, 3), (2, 4), (2, 5), (2, 6), (3, 4), (3, 5), (3, 6), (4, 5), (4, 6), (5, 6)]
Count of combos=15

COMBINATIONS WITH REPLACEMENT
All unique combinations from two dice, including throwing same on both dice:
[(1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (3, 3), (3, 4), (3, 5), (3, 6), (4, 4), (4, 5), (4, 6), (5, 5), (5, 6), (6, 6)]
Count of combos=21
```

- There are 36 different outcomes from rolling two dice.  These outcomes can be determined using `itertools.product(die, repeat=n)` where `n` is the number of dice. This returns the _cartesian product_ of our two dice.
- We can use `itertools.permutations(die, n)` to get all unique permutations of the two die rolls.
  - The results `(1,6)` and `(6,1)` are considered two different permutations.
  - Note that we only get 30 permutations.  This is because _permutations_ do not allow repeating numbers. E.g. it disallows `(1,1)`, `(2,2)`, etc. 
  - It is possible to determine _permutations with repeats_.  This is in fact equivalent to the _cartesian product_.
- If we ignore order, then `(1,2)` and `(2,1)` are the same. We use `itertools.combinations(die, n)` to determine all these combinations.
  - By default, repeating numbers are excluded. E.g. `(1,1)`, `(2,2)`, etc.
  - We can allow repeated numbers by using the method `combinations_with_replacement(die, 2)`. This method gives more combinations.

## Common AoC Patterns

### 1. Symmetric vs Non-Commutative Pairs

One of the easiest speedups in AoC is picking `combinations(items, 2)` instead of `permutations(items, 2)` whenever order doesn't change the answer:

```python
from itertools import combinations, permutations

nums = [1, 2, 3, 4]

# Symmetric (distance or sum: (1, 2) == (2, 1)) -> 6 pairs instead of 12
print(list(combinations(nums, 2)))
# [(1, 2), (1, 3), (1, 4), (2, 3), (2, 4), (3, 4)]

# Non-commutative (snailfish addition in 2021 Day 18: a + b != b + a) -> 12 pairs
print(len(list(permutations(nums, 2))))
# 12
```

### 2. Cross-Category Loadouts with `product(*lists)`

Pass multiple separate collections to `product()` to combine one item from each category — no nested `for` loops needed (used for RPG gear loadouts in [2015 Day 21](/2015/21)):

```python
from itertools import product

weapons = ["dagger", "sword"]
armour = ["none", "leather"]
rings = ["none", "damage+1", "defense+1"]

for w, a, r in product(weapons, armour, rings):
    print(f"{w}, {a}, {r}")
```

### 3. Subset / Power-Set Search

When you need subsets of *any* size (such as filling containers in [2015 Day 17](/2015/17) or testing button presses in [2025 Day 10](/2025/10)), loop `r` from `1` to `len(items)`:

```python
from itertools import combinations

containers = [20, 15, 10, 5, 5]
target = 25

ways = sum(
    1
    for r in range(1, len(containers) + 1)
    for combo in combinations(containers, r)
    if sum(combo) == target
)
print(ways)  # 4
```

### 4. Circular Permutations Trick (Fix the First Element)

For round-table problems like [2015 Day 13](/2015/13), rotating everyone by one seat yields the exact same neighbour relationships. Pinning the first person shrinks the search space by a factor of `n` (`(n - 1)!` instead of `n!`):

```python
from itertools import permutations

people = ["Alice", "Bob", "Carol", "David"]
first, *rest = people

# 3! = 6 unique circular arrangements instead of 4! = 24
arrangements = [(first, *order) for order in permutations(rest)]
print(len(arrangements))  # 6
```

## Chain (and `chain.from_iterable`)

We can use `itertools.chain(*iterables)` to combine multiple iterables into a single iterator, effectively chaining them together into a continuous sequence. It iterates over each iterable in order, one element at a time. We use `itertools.chain()` when you want to iterate over multiple iterables as if they were a single sequence.

```python
import itertools

colours = ['red', 'blue']
sizes   = ['small', 'large']

# Chain the two iterables
chained_iterables = itertools.chain(colours, sizes)

# Iterate over the chained iterables and print the elements
for item in chained_iterables:
    print(item)
```

Output:

```text
red
blue
small
large
```

*(Tip: when flattening a list of lists, prefer `itertools.chain.from_iterable(nested)` over `itertools.chain(*nested)` — it stays lazy and avoids unpacking thousands of arguments onto the call stack.)*

## Cycle

We use `itertools.cycle(iterable)` to infinitely iterate through the elements of an iterable. Once we reach the end of the iterable, we start back at the beginning. It returns an infinite generator.

E.g.

```python
import itertools

colours = ['red', 'green', 'blue']

# Create a cycle iterator from the list
colour_cycle = itertools.cycle(colours)

# Iterate over the cycle and print the elements
for _ in range(6):
    print(next(colour_cycle))
```

Output:

```text
red
green
blue
red
green
blue
```

## Pairwise (Python 3.10+)

The `itertools.pairwise(iterable)` function produces successive overlapping pairs from an input iterable as a sliding window of size 2. It is especially useful in Advent of Code for comparing consecutive elements (such as measuring depth increases or line segments) without manual indexing:

```python
import itertools

depths: list[int] = [199, 200, 208, 210, 200, 207, 240, 269, 260, 263]

# Count how many times depth increases
increases: int = sum(b > a for a, b in itertools.pairwise(depths))
print(f"Depth increases: {increases}")

# Inspect each pair directly
for a, b in itertools.pairwise(depths[:4]):
    print(f"{a} -> {b} (diff: {b - a})")
```

Output:

```text
Depth increases: 7
199 -> 200 (diff: 1)
200 -> 208 (diff: 8)
208 -> 210 (diff: 2)
```

## Batched (Python 3.12+ / `strict=` in 3.13+)

Added in Python 3.12, `itertools.batched(iterable, n)` breaks an iterable into non-overlapping tuples of length `n`. If the length of the input is not divisible by `n`, the final batch will simply be shorter — or, on Python 3.13+, pass **`strict=True`** to fail loudly with a `ValueError` when an input has an unexpected trailing orphan line. This avoids cumbersome chunking helpers when input lines or tokens are grouped in fixed clusters:

```python
import itertools

rucksacks: list[str] = [
    "vJrwpWtwJgWrhcsFMMfFFhFp",
    "jqHRNqRjqzjGDLGLrsFMfFZSrLrFZsSL",
    "PmmdzqPrVvPwwTWBwg",
    "wMqvLMZHhHMvwLHjbvcjnnSBnvTQFn",
    "ttgJtRGJQctTZtZT",
    "CrZsJsPPZsGzwwsLwLmpwMDw",
]

# Group rucksacks into teams of 3
elf_groups: list[tuple[str, ...]] = list(itertools.batched(rucksacks, 3))
for group_num, group in enumerate(elf_groups, start=1):
    print(f"Group {group_num}: {len(group)} elves")
```

Output:

```text
Group 1: 3 elves
Group 2: 3 elves
```

## Best Practices & Common Gotchas

- **Stay lazy — avoid wrapping huge results in `list(...)`:** Every `itertools` function returns a lazy iterator (just like a [generator](/python/comprehensions#generators--generator-expressions)). Loop over it directly or pass it to `sum()`, `min()`, `max()`, or `any()` instead of allocating millions of tuples in RAM.
- **Check the size *before* running (`math.comb` / `math.perm`):** `math.perm(12)` is **479,001,600** and `math.comb(30, 15)` is **155,117,520**. Sanity-checking the count prevents hanging a brute-force loop forever.
- **Duplicate input values produce duplicate outputs:** `permutations("AAB")` treats the two `A`s as *different positions* and emits repeats (`('A', 'A', 'B')` twice). Wrap small results in `set(...)` if you need distinct value tuples.
- **Single-use iterators:** Just like generators, exhausting an `itertools` iterator leaves it empty on a second pass.
- **More `itertools` gems:** For `groupby`, `accumulate`, `islice`, and `compress`, see [Modern Python Ergonomics](/python/modern_python#itertools-pipeline-helpers-beyond-combinatorics).

## AoC Examples

| Function | Where It's Used | What It Does |
| :--- | :--- | :--- |
| **`combinations`** | [2015 Day 17](/2015/17), [2015 Day 24](/2015/24), [2016 Day 11](/2016/11), [2018 Day 2](/2018/2), [2020 Day 1](/2020/), [2025 Day 8](/2025/8), [2025 Day 9](/2025/9), [2025 Day 10](/2025/10) | Distinct pairs, subset-sum searches, button masks, and pairwise distances |
| **`combinations_with_replacement`** | [2015 Day 15](/2015/15) | Ingredient ratios allowing repeated selections |
| **`permutations`** | [2015 Day 9](/2015/9), [2015 Day 13](/2015/13), [2021 Day 8](/2021/8), [2021 Day 18](/2021/18) | City routes, circular seating, 7-segment wire mappings, and non-commutative pairs |
| **`product`** | [2015 Day 18](/2015/18), [2015 Day 21](/2015/21), [2021 Day 21](/2021/21), [2021 Day 24](/2021/24) | Gear loadouts, multi-dice roll sums, digit combinations, and grid coordinates |
| **`chain`** | [2016 Day 3](/2016/3) | Concatenating multiple iterables into one continuous sequence |
| **`cycle`** | [2018 Day 1](/2018/1), [2022 Day 17](/2022/17), [2026 Day 2](/2026/2) | Repeating instruction loops, jet/rock streams, and colour palettes |
