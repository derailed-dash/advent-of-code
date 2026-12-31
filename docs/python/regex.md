---
title: Regular Expressions
description: Practical guide to Python regular expressions using re (and regex for overlaps), covering which method to choose, named and non-capturing groups, flags, finditer, sub, and AoC parsing patterns.
main_img:
  name: regex
  link: /assets/images/regex.jpg
tags:
  - name: Regular Expression HOWTO
    link: https://docs.python.org/3/howto/regex.html
  - name: Python RE module
    link: https://docs.python.org/3/library/re.html#module-re
  - name: Python Regex module
    link: https://pypi.org/project/regex/
  - name: Regexr
    link: https://regexr.com/
  - name: Regex101
    link: https://regex101.com/
  - name: Pyrexp
    link: https://pythonium.net/regex
---
**Regular expressions** (often shortened to **regex**) are a way to look for matching patterns in text — whether you want to validate a line, pull out fields, or replace parts of a string.

## Page Contents

- [When *Not* to Use Regex](#when-not-to-use-regex)
- [Patterns and Testing Tools](#patterns-and-testing-tools)
- [Which `re` Function Should I Use?](#which-re-function-should-i-use)
- [Matching Patterns in Python](#matching-patterns-in-python)
  - [Safe Matching](#safe-matching)
  - [Compiling Patterns](#compiling-patterns)
  - [Optional Matches & Escaping Dots](#optional-matches--escaping-dots)
- [Named & Non-Capturing Groups](#named--non-capturing-groups)
  - [Named Groups](#named-groups)
  - [Non-Capturing Groups](#non-capturing-groups)
- [Iterating Through Matches](#iterating-through-matches)
- [Overlapping Matches](#overlapping-matches)
- [Replacing with `re.sub()`](#replacing-with-resub)
- [Useful Flags](#useful-flags)
- [Extracting Integers from AoC Input](#extracting-integers-from-aoc-input)
- [More AoC Patterns](#more-aoc-patterns)
  - [Ordered Alternation Tokeniser](#ordered-alternation-tokeniser)
  - [Asserting the Match and Mapping](#asserting-the-match-and-mapping)
  - [Why `fullmatch()` / `search()` Beats `findall()[0]`](#why-fullmatch--search-beats-findall0)
- [Examples](#examples)

## When *Not* to Use Regex

Regex is great for structured patterns, but overkill for simple strings. Before reaching for `import re`, check if a plain string method is clearer and faster:

- Substring test: `"foo" in line`
- Prefix / suffix check or removal: `line.startswith("Button A:")`, `line.removeprefix("Button A: ")`
- Fixed delimiter splitting: `line.split(": ")`, `line.split(",")`

## Patterns and Testing Tools

A _pattern_ combines literal characters with _metacharacters_ (like `\d`, `\w`, `+`, `?`, and `|`). Check out the official [Python Regular Expression HOWTO](https://docs.python.org/3/howto/regex.html){:target="_blank"} for the syntax basics, and test patterns interactively with [regexr.com](https://regexr.com/){:target="_blank"} or [regex101.com](https://regex101.com/){:target="_blank"} (pick the **Python** flavour on regex101).

## Which `re` Function Should I Use?

Python's built-in `re` module offers several similar-looking functions. Pick the one that matches what you actually want:

| Function | Anchoring | Returns | Best For |
| :--- | :--- | :--- | :--- |
| **`re.fullmatch()`** | **Entire** string | `Match \| None` | Validating or parsing a complete line without writing `^...$` |
| **`re.match()`** | **Start** of string only | `Match \| None` | Checking a prefix (careful: `re.match(r"\d+", "123abc")` still matches `"123"`) |
| **`re.search()`** | **First** match anywhere | `Match \| None` | Pulling out a single pattern located anywhere in a line |
| **`re.findall()`** | All non-overlapping matches | `list[str]` (or `list[tuple]` if grouped) | Grabbing **multiple** values from text (e.g. `extract_ints()`) |
| **`re.finditer()`** | All non-overlapping matches | Iterator of `Match` objects | Multiple matches when you need `.start()`, `.end()`, `.span()`, or low memory |
| **`re.sub()`** | All matches (or up to `count=`) | New `str` | Rewriting or cleaning matched text |

> **Best practice:** Always write regex patterns as **raw strings** (`r"..."`) so backslashes like `\d` and `\s` are passed straight to the regex engine instead of being interpreted as Python escape sequences.

## Matching Patterns in Python

### Safe Matching

`fullmatch()`, `match()`, and `search()` return a `Match` object on success or `None` on failure. **Avoid calling `.groups()` directly on the result** — if a single line ever fails to match, it crashes with `AttributeError: 'NoneType' object has no attribute 'groups'` (and type checkers like `pyright` flag it).

Always guard the match with either an `if` / walrus assignment (`:=`) or an [`assert`](/python/assertion):

```python
import re

# Rows look like: "5-7 z: qhcgzzz"
POLICY_RE = re.compile(r"(\d+)-(\d+) ([a-z]): ([a-z]+)")

for row in data:
    if match := POLICY_RE.fullmatch(row):
        min_val, max_val, policy_char, token_str = match.groups()
        # do stuff with the extracted values
```

Use `if match := ...:` when non-matching lines are expected and should be skipped; use `assert match is not None` when every line *must* match the puzzle format.

### Compiling Patterns

Python caches recently used patterns internally, so calling `re.findall(r"-?\d+", line)` directly is completely fine for one-off checks. Reach for module-level **`re.compile(...)` constants** (like `POLICY_RE` above, or `_FRONTMATTER_RE` in [`src/aoc_common/search.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/aoc_common/search.py){:target="_blank"}) when:

- The pattern is reused inside a tight loop or across multiple functions.
- You want to give a complex regex a clear, self-documenting constant name.
- You need to attach flags such as `re.MULTILINE`, `re.DOTALL`, or `re.VERBOSE`.

### Optional Matches & Escaping Dots

Add `?` to make a token optional — for example, `-?` matches both positive and negative integers. Also remember that a bare `.` matches **any character** except a newline; escape it as `\.` whenever you want a literal dot (for example, `..` in coordinate ranges like [2021 Day 22](/2021/22)):

```python
import re

CUBOID_RE = re.compile(
    r"(on|off) x=(-?\d+)\.\.(-?\d+),y=(-?\d+)\.\.(-?\d+),z=(-?\d+)\.\.(-?\d+)"
)

line = "on x=-20..26,y=-36..17,z=-47..7"
match = CUBOID_RE.fullmatch(line)
assert match is not None
state = match.group(1)
x1, x2, y1, y2, z1, z2 = map(int, match.groups()[1:])
print(state, (x1, x2, y1, y2, z1, z2))
```

Output:

```text
on (-20, 26, -36, 17, -47, 7)
```

## Named & Non-Capturing Groups

### Named Groups

Instead of relying on positional tuple indices from `groups()`, you can name each capture group and call `groupdict()` to get a dictionary mapping group names to matched strings:

```python
import re

test = "John Smith"

# Positional groups -> tuple unpacking
positional_re = re.compile(r"(\w+) (\w+)")
if match := positional_re.fullmatch(test):
    first_name, last_name = match.groups()
    print(f"groups(): {first_name}, {last_name}")

# Named groups -> dictionary
named_re = re.compile(r"(?P<first>\w+) (?P<last>\w+)")
if match := named_re.fullmatch(test):
    name_dict = match.groupdict()
    print(f"groupdict(): {name_dict['first']}, {name_dict['last']}")
```

Output:

```text
groups(): John, Smith
groupdict(): John, Smith
```

*(Tip: `match.groupdict()` also pairs cleanly with Pydantic — passing the dictionary directly into `Model.model_validate(match.groupdict())` coerces strings into `int`s and validates constraints in one step. See [Pydantic — Validation, Parsing & Schemas](/python/pydantic#1-named-group-regex--typed-model-2020-day-2-style).)*

You can also combine raw (`r`) and f-string (`f`) prefixes (`rf"..."`) when group names live in Python variables:

```python
import re

test = "John Smith"
first_key = "first"
last_key = "last"
pattern = rf"(?P<{first_key}>\w+) (?P<{last_key}>\w+)"
if match := re.fullmatch(pattern, test):
    name_dict = match.groupdict()
    print(f"rf-pattern: {name_dict[first_key]}, {name_dict[last_key]}")
```

### Non-Capturing Groups

Sometimes you need parentheses to group an alternation or quantifier (`+`, `?`, `{m,n}`) **without** polluting `groups()` or `findall()`. Prefix the group with `?:`:

```python
import re

# Matches "cat" or "cats" without adding an extra capture group
COUNT_RE = re.compile(r"(\d+) (?:cat|dog)s?")
print(COUNT_RE.findall("3 cats and 1 dog"))
# Output: ['3', '1']
```

Without `?:`, `findall()` would return `[('3', 'cat'), ('1', 'dog')]` instead of just the numbers. (See [2022 Day 19](/2022/19) for a real puzzle example.)

## Iterating Through Matches

`finditer()` yields `Match` objects lazily for every **non-overlapping** match, giving you exact positions via `.start()`, `.end()`, and `.span()`:

```python
import re

text = "Hello, Mycroft! Mycroft is a hunky cat."
for match in re.finditer(r"Mycroft", text):
    print(f"{match.group()!r} at {match.span()} (start={match.start()}, end={match.end()})")
```

Output:

```text
'Mycroft' at (7, 14) (start=7, end=14)
'Mycroft' at (16, 23) (start=16, end=23)
```

## Overlapping Matches

Standard `re` advances past each match, so `re.findall(r"one|eight", "oneight")` only returns `["one"]` — a classic AoC trap (like **2023 Day 1**). You have two clean options:

1. **Stdlib lookahead (`(?=...)`)** — zero extra dependencies:
   ```python
   import re

   text = "oneight"
   print(re.findall(r"(?=(one|eight))", text))
   # Output: ['one', 'eight']
   ```
2. **Third-party [`regex`](https://pypi.org/project/regex/){:target="_blank"} package** (already in this repo's `pyproject.toml`) — far easier to read for complex patterns:
   ```python
   import regex

   print(regex.findall(r"one|eight", "oneight", overlapped=True))
   # Output: ['one', 'eight']
   ```

## Replacing with `re.sub()`

Use `re.sub()` to replace occurrences of a match. Reference captured groups with `\1`, `\2`, etc. (inside a raw replacement string `r"..."`):

```python
import re

# Turn any integer into RULE_<n>
print(re.sub(r"(\d+)", r"RULE_\1", "15: 2 3"))
# Output: RULE_15: RULE_2 RULE_3

# Wrap numbers with X(...)
text = "a + 456"
print(re.sub(r"(\d+)", r"X(\1)", text))
# Output: a + X(456)

# Rewrite "= x yz | ab c" -> "= ((x yz) / (ab c))"
rule = "= x yz | ab c"
print(re.sub(r"= (.*) \| (.*)$", r"= ((\1) / (\2))", rule))
# Output: = ((x yz) / (ab c))
```

Two handy `re.sub()` features worth knowing:
- **`count=1`** replaces only the *first* match — used in [2021 Day 18](/2021/18) (`snail_math.py`) to split just the leftmost number `>= 10`:
  ```python
  str_repr = re.sub(r"(\d{2,})", new_str, str_repr, count=1)
  ```
- **Callable replacement:** Pass a function `lambda m: str(int(m.group(1)) * 2)` instead of a replacement string whenever the replacement needs logic.

## Useful Flags

Pass flags to `re.compile()` (combine multiple flags with `|`):

- **`re.MULTILINE` (`re.M`):** Makes `^` and `$` match the start and end of *each line*, not just the whole string (used in [`src/aoc_common/search.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/aoc_common/search.py){:target="_blank"} for parsing YAML frontmatter and Markdown headings).
- **`re.DOTALL` (`re.S`):** Lets `.` match newlines (`\n`) across multi-line blocks.
- **`re.VERBOSE` (`re.X`):** Lets you spread complex regexes across multiple lines with indentation and `#` comments:

```python
import re

CUBOID_RE = re.compile(
    r"""
    (?P<state>on|off) \s+          # action
    x=(?P<x1>-?\d+)\.\.(?P<x2>-?\d+),
    y=(?P<y1>-?\d+)\.\.(?P<y2>-?\d+),
    z=(?P<z1>-?\d+)\.\.(?P<z2>-?\d+)
    """,
    re.VERBOSE,
)
```

## Extracting Integers from AoC Input

When puzzle lines are just coordinates or numbers peppered with prose, one helper handles dozens of AoC days without writing bespoke regexes every time:

```python
import re

def extract_ints(text: str, *, negative: bool = True) -> list[int]:
    """Extract all integer values from a string in order of appearance."""
    pattern = r"-?\d+" if negative else r"\d+"
    return [int(x) for x in re.findall(pattern, text)]

line = "Sensor at x=2389, y=-12003: closest beacon is at x=-500, y=998"
sx, sy, bx, by = extract_ints(line)
print(sx, sy, bx, by)
# Output: 2389 -12003 -500 998
```

## More AoC Patterns

### Ordered Alternation Tokeniser

In [2020 Day 24](/2020/) ([`tile_arranging_with_sets_and_vis.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2020/d24_hexagons_and_neighbours/tile_arranging_with_sets_and_vis.py){:target="_blank"}), hex-grid directions arrive concatenated with no spaces (`"sesenwnenenewseeswwsws"`). Regex alternation (`|`) matches **left to right and stops at the first hit**, so two-letter directions (`ne`, `se`, `sw`, `nw`) **must** appear before single-letter prefixes (`e`, `w`):

```python
import re

DIR_RE = re.compile(r"ne|nw|se|sw|e|w")
print(DIR_RE.findall("sesenwnenenew"))
# Output: ['se', 'se', 'nw', 'ne', 'ne', 'ne', 'w']
```

### Asserting the Match and Mapping

When every line in a puzzle input follows the exact same format (for example `"4,14 through 6,16"` in [2015 Day 6](/2015/6)):

```python
import re

INSTR_PATTERN = re.compile(r"(\d+),(\d+) through (\d+),(\d+)")

for line in data:
    match = INSTR_PATTERN.search(line)
    assert match is not None, f"Unexpected instruction line: {line!r}"
    tl_x, tl_y, br_x, br_y = map(int, match.groups())
```

- `assert match is not None` documents the format contract, fails loudly on bad data, and narrows `match`'s type for `pyright`.
- `map(int, match.groups())` converts the tuple of strings directly into unpacked integers.

### Why `fullmatch()` / `search()` Beats `findall()[0]`

In older AoC scripts you will occasionally see:

```python
# Older style — avoid when expecting a single match:
tl_x, tl_y, br_x, br_y = map(int, INSTR_PATTERN.findall(line)[0])
```

While it works on guaranteed-good input, **`fullmatch()` or `search()` is almost always better** when you only expect one match per line:

- `findall()` scans the entire remainder of the line even after finding match #1.
- Indexing `[0]` raises a cryptic `IndexError: list index out of range` if a line fails to match.
- `findall()` strips out named group access (`groupdict()`).

Save `findall()` for extracting **multiple** matches from a string (like `extract_ints()` or the hex-direction tokeniser above).

## Examples

- [Using `search()` — 2015 Day 5](/2015/5)
- [Using `search()` and `assert` — 2015 Day 6](/2015/6)
- [Using `sub()` to parse literals — 2015 Day 8](/2015/8)
- [Using `findall()` — 2015 Day 9](/2015/9)
- [Using `finditer()` for all matches — 2015 Day 19](/2015/19)
- [Ordered alternation tokeniser — 2020 Day 24](/2020/) ([`tile_arranging_with_sets_and_vis.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2020/d24_hexagons_and_neighbours/tile_arranging_with_sets_and_vis.py){:target="_blank"})
- [Using `sub(..., count=1)` — 2021 Day 18](/2021/18)
- [Signed multi-field cuboid parsing — 2021 Day 22](/2021/22)
- [Using `search()` and `if` — 2022 Day 5](/2022/5)
- [Using `findall()` and `int` — 2022 Day 11](/2022/11)
- [Using `findall()` with `map()` and tuple unpacking — 2022 Day 15](/2022/15)
- [Using `(?:...)` for non-capturing groups — 2022 Day 19](/2022/19)
- [Using `finditer()` — 2024 Day 3 (Mull It Over)](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2024/Dazbo's_Advent_of_Code_2024.ipynb){:target="_blank"}
