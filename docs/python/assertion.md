---
title: Assertion
description: "Testing invariants in Python with assert statements, real AoC patterns, common gotchas, type narrowing, typing.assert_never(), and Template v3 sample validation."
tags: 
  - name: Assertions in Python
    link: https://www.tutorialspoint.com/python/assertions_in_python.htm
  - name: Exceptions
    link: /python/exceptions
  - name: Template v3
    link: /python/my-aoc-template3
  - name: Unit Testing
    link: /python/unit_test
---
## Page Contents

- [Assertions and Invariants](#assertions-and-invariants)
  - [Overview](#overview)
  - [Handling AssertionError](#handling-assertionerror)
  - [Assertions as a Way to Comment Code](#assertions-as-a-way-to-comment-code)
  - [Asserting Unreachable Conditions](#asserting-unreachable-conditions)
  - [Common `assert` Gotchas](#common-assert-gotchas)
  - [Performance Considerations](#performance-considerations)
- [Real Examples from Advent of Code](#real-examples-from-advent-of-code)
- [Assertions in Advent of Code (Template v3)](#assertions-in-advent-of-code-template-v3)
- [From `assert` to `pytest`](#from-assert-to-pytest)
- [Examples](#examples)

## Assertions and Invariants

### Overview

Assertions are a great way to check that your code is doing what you _think_ it should be doing. We use assertions to **test for invariants**.  This means checking a condition that we always believe should be true. Or to put it another way:

Use assertions to **test for something that you believe should *always* be true**. Or, to put it another way: to generate a runtime error whenever we hit a condition that we believe should never happen.

(Contrast [exceptions](/python/exceptions), which should be used for conditions that might happen, and which generally need to be handled.)

In plain English, an assertion might go something like this:

> "I assert that the variable called _okay_ is always `True`"

The general Python syntax is:

```python
assert condition [, message]
```

So, for the example above:

```python
assert okay, "We're not okay!"
```

If the assertion is `True`, then the program continues without displaying any message.  If the assertion fails (i.e. the condition is `False`), then an `AssertionError` will be thrown.  Unless the exception is caught, this will cause your program to terminate.

Let's try it out:

```python
okay = True
assert okay, "We're not okay!"
print("Finished")
```

Output:

```text
Finished
```

```python
okay = False
assert okay, "We're not okay!"
print("Finished")
```

Output:

```text
Traceback (most recent call last):
  File "/path/to/advent-of-code/src/snippets/assertion_demo.py", line 2, in <module>
    assert okay, "We're not okay!"
AssertionError: We're not okay!
```

### Handling AssertionError

Like any exception in Python, we _can_ handle it programmatically:

```python
okay = False

try:
    print("About to assert...")
    assert okay, "We're not okay!"
    print("If our assertion fails, this message won't print.")
except AssertionError as e:
    print(e)
    
print("Finished")
```

Output:

```text
About to assert...
We're not okay!
Finished
```

### Assertions as a Way to Comment Code

**Assertions are helpful in checking our code is behaving as we expect.**  At the same time, **they are a useful way to document our code**. So think about where an assertion might be preferable over a normal comment.

### Asserting Unreachable Conditions

Consider using `assert False` for any condition that you believe should never happen.

I'll set up a trivial example:

```python
validated_input = "c"
if validated_input == "y":
    print("Yes")
elif validated_input == "n":
    print("No")
else:
    assert False, "Looks like we did a poor job validating the input."
```

Pretend that the variable called `validated_input` was set by some sort of user input process.  We believe this user input has validation in place, such that at this point in the code, the variable can only be set to `"y"` or to `"n"`. But somehow our validation has failed, and the variable has been set to `"c"`.  This shouldn't be possible! The `assert` statement helps us identify that this scenario has happened.

Output:

```text
Traceback (most recent call last):
  File "/path/to/advent-of-code/src/snippets/assertion_demo.py", line 7, in <module>
    assert False, "Looks like we did a poor job validating the input."   
AssertionError: Looks like we did a poor job validating the input.  
```

This can save you a lot of time in debugging problems in your code!

*(Modern Python 3.11+ tip: inside exhaustive `match` / `case` statements, prefer [`typing.assert_never(value)`](https://docs.python.org/3/library/typing.html#typing.assert_never){:target="_blank"} over `assert False` — type checkers like `pyright` then warn you statically if you forget to handle a new branch or `Enum` member.)*

### Common `assert` Gotchas

Three subtle traps catch even experienced Python developers:

1. **Wrapping condition and message in parentheses:**
   ```python
   # BROKEN: a non-empty 2-tuple is ALWAYS truthy, so this never fails!
   assert (x == 5, "x must be 5")

   # CORRECT: no outer parentheses
   assert x == 5, "x must be 5"
   ```
2. **Forgetting `()` on a method call:**
   Writing `assert value.isdigit, "Must be number"` checks whether the *method object itself* is truthy (which is always `True`!) instead of calling `value.isdigit()`. (That exact typo even slipped into an older script in [2021 Day 24](/2021/24)!)
3. **Never rely on `assert` for real input validation or security:**
   Running Python with `-O` (optimised mode) strips every `assert` statement completely — including any function call with side effects inside the condition. Use explicit `if ...: raise ValueError(...)` checks for untrusted data.

### Performance Considerations

Used judiciously, assertions should have no significant impact on your application's performance. But there are some considerations:

- It may not be wise to place an assert within a loop that runs many times. (But sometimes it may be worth it!)
- It is unwise to provide an assert condition that is computationally intensive.
- You can always tell your program to run without assertions, by passing the `-O` command line parameter at run time.

## Real Examples from Advent of Code

Across my solutions, `assert` turns up in three distinct roles:

### 1. Algorithm & Maths Sanity Checks

Catching a buggy formula immediately before wasting time chasing a wrong final answer:

```python
# 2021 Day 19 — 3D scanner orientation permutations
assert len(orientations) == 48, "Orientations borked"

# 2021 Day 24 — confirming the Cartesian search space size
assert len(any_digits) == 9**shrink_count, "Cartesian product messed up"
```

### 2. Parsing & Structural Invariants

Making sure parsed inputs and tree nodes match the puzzle contract before the main loop runs:

```python
# 2021 Day 12 — graph endpoints must exist in the adjacency map
assert self.start in self._node_map, "Start needs to be mapped"
assert self.end in self._node_map, "Finish needs to be mapped"

# 2021 Day 13 — fold instructions only ever use 'x' or 'y'
assert instruction.axis in ("x", "y"), "Instruction must be 'x' or 'y'"

# 2021 Day 18 — snailfish split precondition
assert node.val >= 10, "We can only split numbers >= 10"
```

### 3. Type Narrowing for `pyright` / Pylance

When a variable is typed as `int | None` (or a union) and you *know* from earlier logic that it cannot be `None` here, an `assert` both checks that assumption at runtime **and** narrows the type for your editor and type checker:

```python
# 2021 Day 23 — narrowing an optional room index to int
assert isinstance(dest_idx, int), "We've determined we can move to this room"

# 2021 Day 18 — narrowing node.val from int | None to int
assert node.val is not None, "We've reached the value on the left"
```

## Assertions in Advent of Code (Template v3)

In Advent of Code, assertions are also how we prove our solver matches the worked examples in the puzzle brief before touching real input data.

In [Template v3](/python/my-aoc-template3) (for example [2026 Day 5](/2026/5)), each puzzle declares sample cases as `(source, expected_answer)` pairs:

```python
PART1_SAMPLES: list[ac.SampleInput] = [
    (locations.input_dir / "sample_input_part_1.txt", 4268),
]
PART2_SAMPLES: list[ac.SampleInput] = [
    (locations.input_dir / "sample_input_part_1.txt", 35332647),
]
```

Each `source` can be either a `pathlib.Path` to a sample file or a raw inline string (`"1abc2\npqr3stu8vwx"`). When you run `uv run aoc run <target> -s` (or `make run <target> ARGS="-s"`), [`ac.check_samples()`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/aoc_common/runner.py){:target="_blank"} runs a clear five-step loop:

1. **Enables `DEBUG` logging temporarily** (always restoring the original level in a `finally:` block).
2. **Skips unstarted cases cleanly:** If `expected` is `None` (still scaffolding) or `part_fn(parsed)` returns `None`, that check is skipped rather than failing.
3. **Guards sample files:** Checks that any `Path` sample exists and is non-empty, raising `FileNotFoundError` or `ValueError` with a clear message.
4. **Parses fresh per sample:** Calls `parse_input(raw)` separately for each sample so in-place mutations in one test can never leak into the next.
5. **Checks equality via `ac.validate(actual, expected)`:** On mismatch, raises a descriptive `AssertionError` naming which sample failed, what it returned, and what it expected — never calling `sys.exit()`, so Jupyter notebook cells stay safe.

> **Subtle detail:** `ac.validate()` uses an explicit `if test != answer: raise AssertionError(f"{test} != {answer}")` rather than a bare `assert` statement. That means sample checks still run even if someone invokes Python with `-O`!

## From `assert` to `pytest`

Once you move from quick inline checks to a real test suite, [`pytest`](/python/unit_test) uses **plain `assert` statements** as its entire assertion API — automatically rewriting them to display detailed diffs when a test fails (no `self.assertEqual(...)` boilerplate needed).

## Examples

- [2015 Day 6](/2015/6) — basic inline assertions
- [2021 Day 12](/2021/12) & [2021 Day 13](/2021/13) — parsing & structural invariants
- [2021 Day 18](/2021/18) & [2021 Day 23](/2021/23) — tree invariants & type narrowing
- [2021 Day 19](/2021/19) & [2021 Day 24](/2021/24) — algorithm & search-space sanity checks
- [2026 Day 5](/2026/5) — declarative Template v3 `PART1_SAMPLES` / `PART2_SAMPLES`
