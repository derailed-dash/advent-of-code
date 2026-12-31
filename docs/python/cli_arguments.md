---
title: Command-Line Arguments & Building CLIs
description: "Comparing sys.argv + dispatch dicts, stdlib argparse, Click, and Typer side by side in Python >=3.13 — with practical CLI habits from this repository's uv run aoc runner."
main_img:
  name: Command-Line Arguments & Building CLIs
  link: /assets/images/pj_cli_arguments_hero.png
tags:
  - name: Functions
    link: /python/functions
  - name: My AoC Template (v1 → v3)
    link: /python/my-aoc-template3
  - name: Logging
    link: /python/logging
  - name: Terminal Colours & Rich
    link: /python/colours
  - name: argparse Docs
    link: https://docs.python.org/3/library/argparse.html
---

## Page Contents

- [Why Not Hardcode Inputs?](#why-not-hardcode-inputs)
- [Quick Comparison](#quick-comparison)
- [1. `sys.argv` + Dispatch Dict (Zero Boilerplate)](#1-sysargv--dispatch-dict-zero-boilerplate)
- [2. `argparse` (Standard Library Workhorse)](#2-argparse-standard-library-workhorse)
- [3. `click` (Decorator-Driven Third-Party Classic)](#3-click-decorator-driven-third-party-classic)
- [4. `typer` (Type-Hint-Driven Modern CLI)](#4-typer-type-hint-driven-modern-cli)
- [Practical CLI Habits Worth Copying](#practical-cli-habits-worth-copying)
- [When to Graduate to the Next Tool](#when-to-graduate-to-the-next-tool)

## Why Not Hardcode Inputs?

Early scripts often toggle behaviour by commenting and uncommenting lines in source code (just like my old Template v1 toggled `# INPUT_FILE = ...`). Passing command-line arguments instead — such as `python script.py run 5 --debug` — makes your scripts reusable, easier to test, and safe to automate.

Python gives you a clear ladder of options, from ten lines of standard library code up to full type-hint-driven CLI frameworks. To compare them fairly, every example below implements the same tiny AoC-style helper with two actions (`run` and `fetch`), a `day` number, and an optional `--debug` flag (where applicable).

## Quick Comparison

| Option | Dependencies | Flags & `--help` | Best For | Key Trade-offs |
| :--- | :--- | :--- | :--- | :--- |
| **`sys.argv` + dispatch dict** | None (stdlib) | Manual | Tiny helper scripts with 2–5 fixed commands and no flags | Minimal boilerplate; no built-in `--help`, type coercion, or flag validation |
| **`argparse`** | None (stdlib) | Built-in | Production scripts and repo CLIs that must stay dependency-free (e.g. `uv run aoc` in [`cli.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/aoc_common/cli.py){:target="_blank"}) | Full flags, subparsers, validation, and `--help` out of the box; noticeably more verbose than Click or Typer |
| **`click`** | Third-party (`uv add click`) | Built-in | Mature, extensible multi-command CLIs with nested groups and plugins | Battle-tested ecosystem and clean `CliRunner` test helper; decorator-heavy and does not infer types from annotations alone |
| **`typer`** | Third-party (`uv add typer`, built on `click`) | Built-in (+ `Rich`) | Modern developer tools when adding a dependency is acceptable and you already write type hints | Infers options, validation, and `--help` directly from Python type annotations; slightly heavier dependency tree than stdlib `argparse` |

> **Repo note:** This repository keeps its own CLI dependency-free using stdlib **`argparse`** (paired with `Rich` for colourised tables and progress output). `click` and `typer` are **not** listed in `pyproject.toml`, and are included here as third-party reference options for your wider Python projects.

---

## 1. `sys.argv` + Dispatch Dict (Zero Boilerplate)

`sys.argv` is simply the list of strings passed on the command line: `sys.argv[0]` is the script name, and `sys.argv[1:]` are the arguments after it.

Paired with a **dispatch table** (introduced in [Functions](/python/functions#dispatch-tables-command-pattern)), this handles a handful of fixed zero-argument subcommands cleanly with zero imports beyond `sys`:

```python
import sys
from collections.abc import Callable, Sequence


def create_workspace() -> None:
    print("Creating workspace...")


def run_analysis() -> None:
    print("Running analysis...")


def cleanup() -> None:
    print("Cleaning up...")


COMMANDS: dict[str, Callable[[], None]] = {
    "create": create_workspace,
    "run": run_analysis,
    "cleanup": cleanup,
}


def main(argv: Sequence[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    command = args[0] if args else "run"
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

Usage:

```bash
python tool.py run        # Running analysis...
python tool.py cleanup    # Cleaning up...
python tool.py nope       # Unknown command 'nope'. Supported: create, run, cleanup (exit 1)
```

- **Why wrap it in `main(argv)`?** Accepting `argv: Sequence[str] | None = None` lets [unit tests](/python/unit_test) call `main(["run"])` directly without monkeypatching `sys.argv` or catching `SystemExit`.
- **When it breaks down:** The moment you need `--debug`, `-d 5`, `int` conversion, or `--help`, hand-rolling checks over `sys.argv` turns brittle fast. That is your cue to move to `argparse`.

---

## 2. `argparse` (Standard Library Workhorse)

[`argparse`](https://docs.python.org/3/library/argparse.html){:target="_blank"} is built into Python's standard library. It handles positional arguments, short/long flags, automatic type conversion, choices, defaults, **subcommands** (via `add_subparsers`), and formatted `--help` text automatically:

```python
import argparse
from collections.abc import Sequence


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Mini AoC helper CLI.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    run_p = subparsers.add_parser("run", help="Run a puzzle day")
    run_p.add_argument("day", type=int, help="Puzzle day (1-25)")
    run_p.add_argument("-d", "--debug", action="store_true", help="Enable debug logging")

    fetch_p = subparsers.add_parser("fetch", help="Fetch puzzle input for a day")
    fetch_p.add_argument("day", type=int, help="Puzzle day (1-25)")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "run":
        print(f"Running day {args.day} (debug={args.debug})")
    elif args.command == "fetch":
        print(f"Fetching day {args.day}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

Usage:

```bash
python tool.py --help
python tool.py run 5 --debug     # Running day 5 (debug=True)
python tool.py run nope          # error: argument day: invalid int value: 'nope'
```

### Real-World Example in This Repository

This is the exact pattern powering both:
- **`uv run aoc`** in [`src/aoc_common/cli.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/aoc_common/cli.py){:target="_blank"} (`run`, `list`, `fetch`, `new-year`, `clean-inputs`, `search`).
- **Every [Template v3](/python/my-aoc-template3) puzzle script**, which delegates `-p` / `--part`, `-s` / `--sample-only`, `--no-samples`, `-d` / `--debug`, and `--json` to `ac.run_puzzle(..., argv=argv)`.

*(Tip: `argparse` scales well to medium CLIs, though large multi-command trees start feeling verbose compared to `click` or `typer`.)*

---

## 3. `click` (Decorator-Driven Third-Party Classic)

[`Click`](https://click.palletsprojects.com/){:target="_blank"} is the battle-tested third-party library behind tools like Flask. Instead of building a parser object imperatively, you attach `@click.command()`, `@click.argument()`, and `@click.option()` decorators directly to your functions:

```bash
uv add click
```

```python
import click


@click.group()
def cli() -> None:
    """Mini AoC helper CLI."""


@cli.command()
@click.argument("day", type=click.IntRange(1, 25))
@click.option("-d", "--debug", is_flag=True, help="Enable debug logging.")
def run(day: int, debug: bool) -> None:
    """Run a puzzle day."""
    click.echo(f"Running day {day} (debug={debug})")


@cli.command()
@click.argument("day", type=click.IntRange(1, 25))
def fetch(day: int) -> None:
    """Fetch puzzle input for a day."""
    click.echo(f"Fetching day {day}")


if __name__ == "__main__":
    cli()
```

- **Strengths:** Built-in range validation (`click.IntRange(1, 25)`), clean subcommand nesting, plugin-friendly composition, and `click.testing.CliRunner` for fast unit tests.
- **Trade-off:** Notice that `day: int` and `debug: bool` are effectively declared *twice* — once in the `@click.*` decorators and once in the Python type hints.

---

## 4. `typer` (Type-Hint-Driven Modern CLI)

[`Typer`](https://typer.tiangolo.com/){:target="_blank"} is built on top of `Click` (by the creator of FastAPI). It eliminates decorator repetition by reading your **Python type annotations and docstrings** directly to build options, validation, shell completion, and `Rich`-formatted `--help` screens:

```bash
uv add typer
```

```python
from typing import Annotated

import typer

app = typer.Typer(help="Mini AoC helper CLI.")


@app.command()
def run(
    day: Annotated[int, typer.Argument(min=1, max=25, help="Puzzle day (1-25).")],
    debug: Annotated[bool, typer.Option("-d", "--debug", help="Enable debug logging.")] = False,
) -> None:
    """Run a puzzle day."""
    print(f"Running day {day} (debug={debug})")


@app.command()
def fetch(
    day: Annotated[int, typer.Argument(min=1, max=25, help="Puzzle day (1-25).")],
) -> None:
    """Fetch puzzle input for a day."""
    print(f"Fetching day {day}")


if __name__ == "__main__":
    app()
```

- **Strengths:** One source of truth (type hints *are* the CLI spec), minimal boilerplate, automatic `Rich` help formatting, and `typer.testing.CliRunner` for tests.
- **Trade-off:** Adds `typer` (plus `click` and `rich`) as dependencies — overkill for tiny standalone scripts, brilliant for team CLIs and developer tools.

---

## Practical CLI Habits Worth Copying

Whichever option you pick, four small habits make Python CLIs dramatically easier to test and automate:

1. **Keep `main(argv)` testable:** Return an `int` exit code (`0` for success, non-zero for errors) and call `raise SystemExit(main())` inside `if __name__ == "__main__":`.
2. **Separate `stdout` from `stderr`:** Write errors and diagnostic [logs](/python/logging) to `stderr` whenever a command emits machine-readable data (like `--json`) on `stdout`. That is why `uv run aoc run ... --json` passes `stderr=True` into `ac.setup_logging(...)`.
3. **Validate bounds early:** Prefer `type=int`, `choices=[...]`, or `min`/`max` constraints at the CLI boundary rather than letting bad input crash halfway through a calculation.
4. **Stay dependency-light for scripts:** Default to `argparse` when shipping a small helper inside an existing repo; reach for `typer` when building a polished standalone developer tool.

## When to Graduate to the Next Tool

- **2–5 fixed commands, no flags, throwaway script?** `sys.argv` + dispatch dict.
- **Need flags, types, `--help`, or zero external dependencies?** **`argparse`**.
- **Building a rich standalone developer CLI and already using type hints?** **`typer`**.
- **Building a heavily customised multi-plugin CLI framework?** **`click`**.
