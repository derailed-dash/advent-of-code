---
title: Functions
description: "Defining reusable functions, modern Python 3.13+ type hinting, keyword-only parameters, closures, lambda expressions, and dispatch tables in Advent of Code."
main_img:
  name: Functions
  link: /assets/images/functions.png
tags: 
  - name: Functions
    link: https://www.programiz.com/python-programming/function
  - name: Docstrings
    link: https://www.geeksforgeeks.org/python-docstrings/
  - name: Exceptions
    link: /python/exceptions
  - name: Lambda Functions
    link: https://realpython.com/python-lambda/
  - name: Map, Filter, Reduce
    link: /python/map-filter-reduce
---
## Functions

### Page Contents

- [Overview](#overview)
- [Keyword-Only and Positional-Only Parameters](#keyword-only-and-positional-only-parameters)
- [Fibonacci Example](#fibonacci-example)
- [Lambda Functions](#lambda-functions)
- [Passing Functions with `Callable`, Closures & Default Arguments](#passing-functions-with-callable-closures--default-arguments)
- [Dispatch Tables (Command Pattern)](#dispatch-tables-command-pattern)
- [Examples](#examples)

### Overview

A **function** is a way of taking some code and making it callable. This allows us to implement chunks of code that we want to reuse. It also helps us break down our code into manageable and readable units of functionality.

The general syntax is:

```python
def my_function(some_arg: str, some_other_arg: int) -> str:
    """ Some docstring """
    some_result = do_some_stuff(some_arg)
    ret_value = do_some_other_stuff(some_other_arg, some_result)
    return ret_value
```

- The `def` keyword binds a function body (i.e. the code) to a name, such that a function is simply an object. Thus, a function is a _callable object_.
- After a function has been defined, we can call our function from another part of our code.
- Function arguments are passed in the brackets. Functions do not always require arguments.
- It is _useful_ to include a _docstring_, i.e. brief documentation that explains what the function does, and how to use it.
- A function does not always need to return a value. But often, a function does something, and then returns a value as output. If no return value is explicitly specified, the function will always return `None`.
- Functions can return multiple values, as a `tuple`. Whenever more than one value is returned by a function, it is automatically converted to a tuple. For example:

```python
def min_and_max(items: list[int]) -> tuple[int, int]:
    """ Takes a list of values, and returns the smallest and largest values from the list.
        Returns: a tuple, composed of the min and max values from the list """
    return min(items), max(items)

print(min_and_max([50, 5, 20, 30]))
```

Output:

```text
(5, 50)
```

Note how the output is actually just a single tuple, containing our two values.

### Keyword-Only and Positional-Only Parameters

In Python, you can place a bare `*` in a function's parameter list to force every parameter **after** it to be **keyword-only** (PEP 3102):

```python
def bfs_reachable_values(
    buttons: list[Button],
    *,
    max_presses: int | None = None,
    max_value: int | None = None,
) -> dict[int, int]:
    ...

bfs_reachable_values(buttons, max_presses=3)  # OK
bfs_reachable_values(buttons, max_value=9999) # OK
bfs_reachable_values(buttons, 3, 9999)        # TypeError: takes 1 positional argument
```

- **Why use `*`?** When a function takes multiple optional parameters of the same type (like two `int | None` limits in [2026 Day 5](/2026/5)), a bare `*` prevents accidentally passing `9999` positionally into `max_presses` instead of `max_value`, and keeps every call site self-documenting.
- **Its counterpart `/`:** A bare `/` makes every parameter **before** it **positional-only** (commonly seen in Python built-ins like `len(obj, /)`). You can even combine both: `def f(pos_only, /, standard, *, kw_only): ...`.

### Fibonacci Example

The Fibonacci sequence is an infinite sequence where each value is the sum of the previous two values.

```
1, 1, 2, 3, 5, 8, 13, 21, etc
```

Here I implement a function that generates the sequence with n iterations.

```python
def fib(n: int) -> list[str]:
    """ Generate the Fibonacci Sequence for n iterations """
    ret_val: list[str] = []
    if n == 0:
        return ret_val

    a = 0
    b = 1

    for iteration in range(n):
        ret_val.append(f"Iteration {iteration}: value={b}")
        a, b = b, a + b

    return ret_val

# Test our code
try:
    iterations = int(input("How many Fibonacci numbers would you like? "))
    values = fib(iterations)
    for v in values:
        print(v)
except ValueError:
    print("You didn't enter a number, you muppet.")
```

Some points to note:

_In place swapping is cool!_

Instead of this:

```python
temp = a
a = b
b = a + temp
```

We can write this:

```python
a, b = b, a + b
```

- To handle bad input, I'm using exceptions. Check out my page on this, [here](/python/exceptions).
- I'm using `range(n)` in combination with a `for` loop so that we can iterate over the loop `n` times.

### Lambda Functions

A lambda function is a small _anonymous_ function that contains only a single expression. When we say _"anonymous"_, we mean that the function is not explicitly defined using `def`. Instead, it is simply defined as an expression, at the point it is required.

A lambda function can have zero, one, or many arguments, and contains a single expression that evaluates to a result (no multi-line statements).

Clear as mud?

This will help:

```python
# Here we define a function explicitly, using the def keyword
def add(x: int, y: int) -> int:
    return x + y

# But this lambda function is equivalent.
# The accepted arguments are always placed before the colon.
# The expression that returns is written after the colon.
lambda x, y: x + y
```

Let's try using a lambda function to do something useful.

Imagine we have a list of names, where each name is given in the format "firstname lastname". We want to sort the list based on the _lastname_.

We can do this with a lambda:

```python
people = [
    "Bob Pleb",
    "Duncan Idaho",
    "Fred Planck",
    "Oliver Smith",
    "Russ Martin",
    "Zoltan Adler"]

# sort using lambda that splits each name and returns the last name
sorted_people = sorted(people, key=lambda name: name.split()[-1])
print("\n".join(sorted_people))
```

Our lambda function is simply this:

```python
lambda name: name.split()[-1]
```

It expects a single parameter, called name. It splits this name, and then returns the last word from the split. Hence, if `name` is `"firstname lastname"`, then the result of `name.split()[-1]` will be `"lastname"`.

We pass this lambda function into our `sorted()` function, which then applies the lambda function to every member of this list.

Thus, the output is sorted in alphabetically last name order, as required:

```text
Zoltan Adler
Duncan Idaho
Russ Martin
Fred Planck
Bob Pleb
Oliver Smith
```

Consequently, lambda functions are extremely useful as parameters to any functions that work on collections, such as `min`, `max`, `sorted`, `map`, `filter`, and `reduce`.

### Passing Functions with `Callable`, Closures & Default Arguments

Because functions are **first-class objects** in Python, you can store them in variables, put them in lists or dictionaries, and pass them around just like numbers or strings.

#### 1. Type-Hinting a Stored Function with `Callable`

When a variable or class field holds a function, use `collections.abc.Callable[[ArgTypes...], ReturnType]` to describe what arguments it accepts and what it returns:

- `Callable[[int], int]` means *"any function that takes one `int` and returns an `int`."*
- `Callable[[str, int], bool]` means *"takes a `str` and an `int`, returns a `bool`."*
- `Callable[[], None]` means *"takes no arguments and returns nothing."*

Here is a simple `Button` [`dataclass`](/python/classes#dataclass) (covered later in [Classes and Objects](/python/classes)) that stores an action function in its `apply` field:

```python
from collections.abc import Callable
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class Button:
    label: str
    apply: Callable[[int], int]  # Any function taking an int and returning an int

double = Button("[*2]", lambda val: val * 2)
print(double.label, "->", double.apply(5))
```

Output:

```text
[*2] -> 10
```

#### 2. What Is a Closure — and the Classic Loop Bug?

Now suppose you want to build several `Button` objects in a `for` loop. A function created inside another scope that remembers variables from that outer scope is called a **closure**.

This is where a famous Python gotcha trips almost everyone up:

```python
# BROKEN: every lambda looks up `factor` later, when the loop has already finished!
broken_buttons: list[Button] = []
for factor in [2, 3, 10]:
    broken_buttons.append(Button(f"[*{factor}]", lambda val: val * factor))

print([btn.apply(5) for btn in broken_buttons])
```

Output:

```text
[50, 50, 50]
```

Every button multiplied by `10` instead of `2`, `3`, and `10`! Why? Because Python binds closure variables **late**: each `lambda` does not freeze the *value* of `factor` when it is created — it remembers the *variable name* `factor`. By the time you call `btn.apply(5)`, the loop has finished and `factor` is `10`.

#### 3. The Fix: A Factory Function

Wrapping the `lambda` inside a small helper ("factory") function gives each call its **own fresh scope**, so `factor` (and `offset`) are captured cleanly:

```python
def make_multiplier(factor: int, *, offset: int = 0) -> Button:
    """Create a Button whose lambda captures its own `factor` and `offset`."""
    return Button(f"[*{factor}]", lambda val: val * factor + offset)


buttons = [make_multiplier(f) for f in [2, 3, 10]]
print([btn.apply(5) for btn in buttons])

plus_one = make_multiplier(3, offset=1)
print(plus_one.apply(5))
```

Output:

```text
[10, 15, 50]
16
```

Two small details to notice:
- **Each call to `make_multiplier()` creates a separate closure** — so `buttons[0]` keeps `factor=2`, `buttons[1]` keeps `factor=3`, and `buttons[2]` keeps `factor=10`.
- **`*, offset: int = 0` is a keyword-only default argument** (see [Keyword-Only and Positional-Only Parameters](#keyword-only-and-positional-only-parameters)): callers must write `offset=1` explicitly, which keeps call sites readable.

*(You may also see the shorter trick `lambda val, f=factor: val * f` in older code, which captures `factor` as a default argument value. It works too, though a small factory function is usually easier to read and type-check.)*

### Dispatch Tables (Command Pattern)

Because functions are first-class objects, you can store them in a [`dict`](https://docs.python.org/3/tutorial/datastructures.html#dictionaries){:target="_blank"} (a key–value mapping; see also [Dictionary Comprehensions](/python/comprehensions#dictionary-comprehension) and [Defaultdict](/python/defaultdict)) keyed by a string command or operator name instead of writing a long `if` / `elif` chain. This **dispatch table** pattern gives you `O(1)` lookup (constant-time — roughly instant regardless of how many commands exist), a single source of truth for supported commands, and a safe alternative to `eval()` (see [Eval and Literal Eval](/python/eval)) or dynamic `__getattribute__` calls (looking up method names by string at runtime; see [Virtual Machines](/python/virtual_machines)).

In Advent of Code, it is especially clean whenever every branch shares the **same signature** — for example, mapping operator symbols to functions from the stdlib [`operator`](https://docs.python.org/3/library/operator.html){:target="_blank"} module (`{"+": operator.add, "*": operator.mul}`), or routing subcommands in a tiny utility script:

```python
import sys
from collections.abc import Callable, Sequence

def create_agent() -> None:
    print("Creating agent...")

def run_analysis() -> None:
    print("Running analysis...")

def cleanup() -> None:
    print("Cleaning up...")

COMMANDS: dict[str, Callable[[], None]] = {
    "create": create_agent,
    "run": run_analysis,
    "cleanup": cleanup,
}

def main(argv: Sequence[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    command = args[0] if args else "create"
    if (handler := COMMANDS.get(command)) is None:
        print(
            f"Unknown command {command!r}. Supported: {', '.join(COMMANDS)}",
            file=sys.stderr,
        )
        return 1
    handler()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
```

A few details worth noticing in the modern Python `>=3.13` form:
- **Type-annotated mapping (`dict[str, Callable[[], None]]`):** Keeps `pyright` happy and makes the required handler signature explicit.
- **Testable `main(argv)` returning an exit code:** Accepting `argv: Sequence[str] | None = None` lets [unit tests](/python/unit_test) call `main(["run"])` directly without monkeypatching `sys.argv` or catching `SystemExit` — the same convention used in [Template v3](/python/my-aoc-template3).
- **Walrus (`:=`) + `.get()` + `", ".join(COMMANDS)`:** Assigns and checks the looked-up handler in one step (see [Small Daily Ergonomics](/python/modern_python#small-daily-ergonomics)) and formats supported command names cleanly without `list(COMMANDS.keys())`.

**Dispatch dict vs `match` / `case`:** Reach for a dispatch table when every handler shares the same signature and you want easy introspection or data-driven registration. Reach for structural pattern matching (`match` / `case`, covered in [Modern Python Ergonomics](/python/modern_python#structural-pattern-matching-match--case)) when branches unpack different arities, destructure sequences/objects, or need `if` guards.

#### Choosing a CLI Argument-Parsing Approach

For small internal scripts with a handful of fixed subcommands, a dispatch dict plus `sys.argv` is hard to beat. Once your script grows flags, typed options, or proper `--help` output, step up to a dedicated parser:

| Option | Dependencies | Best For | Key Trade-offs |
| :--- | :--- | :--- | :--- |
| **Dispatch dict + `sys.argv`** | None (stdlib only) | Tiny throwaway or helper scripts with 2–5 fixed subcommands and no flags | Minimal boilerplate and instant readability; no built-in `--help`, option parsing, type coercion, or flag validation |
| **`argparse`** | None (stdlib) | Production scripts and repo CLIs that must stay dependency-free (e.g. this repo's `uv run aoc` in [`cli.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/aoc_common/cli.py){:target="_blank"}) | Full flags, subparsers, automatic `--help`, and validation out of the box; noticeably more verbose than Typer or Click |
| **`click`** | Third-party | Mature, extensible multi-command CLIs where decorator composition and plugins matter | Battle-tested ecosystem, clean testing helpers (`CliRunner`), great subcommand nesting; decorator-heavy and does not infer types from annotations alone |
| **`typer`** | Third-party (built on `click`) | Modern developer tools when adding a dependency is acceptable and you already write type hints | Infers CLI options, validation, and `--help` directly from Python type annotations and docstrings, with minimal boilerplate and Rich integration; slightly heavier dependency tree than stdlib `argparse` |

### Examples

See:
- [Lambda — 2015 Day 21](/2015/21)
- [Lambda — 2021 Day 7](/2021/7)
- [Callable, lambdas, and factory closures — 2026 Day 5](/2026/5)
