---
title: Logging in Python
description: How Python's standard logging module works — severity levels, formatters, file handlers with Path, lazy formatting — and how modern AoC solutions configure RichHandler via aoc_common.setup_logging.
---
## Why `logging` Beats `print()`

During early debugging it is tempting to scatter `print()` statements everywhere. Once a script grows — or when you need clean machine-readable CLI output, selective verbosity (e.g. `debug` or `info`), or persistent file output — `print()` quickly becomes painful to strip back out.

Python's built-in [`logging`](https://docs.python.org/3/library/logging.html) module separates **emitting messages** from **deciding how and where they appear**.

---

## Standard Log Levels

Each log record carries a severity level so callers can filter out noise at runtime without touching code:

| Level | Numeric Value | Typical Use in AoC |
| :--- | :---: | :--- |
| `DEBUG` | `10` | Detailed grid dumps, BFS frontier states, per-iteration trace (`-d` / `--debug`) |
| `INFO` | `20` | High-level progress, sample verification results, final answers |
| `WARNING` | `30` | Unexpected input quirks, locked `git-crypt` fallback hints, slow thresholds |
| `ERROR` | `40` | Missing input file, invalid CLI arguments, non-fatal failure |
| `CRITICAL` | `50` | Unrecoverable error terminating execution |

---

## Named Loggers & Formatters

When you call `logging.info("hello")` directly, Python sends the message through one shared, global logger called the **root logger**. That works for a tiny throwaway script, but it causes three headaches as soon as you import other files or libraries:

- **You can't tell *where* a message came from** — everything prints as `root`, whether it came from your script or a helper file.
- **Noisy all-or-nothing filtering** — switching the root logger to `DEBUG` turns on debug noise from *every* third-party library you import (such as `requests` or `matplotlib`), drowning out your own messages.
- **Conflicting configuration** — if an imported helper module configures the root logger itself, it can accidentally overwrite the level or format chosen by the main script (or by a test runner).

Instead, create a **named logger** at the top of each module using Python's built-in `__name__` variable:

```python
logger = logging.getLogger(__name__)
```

Python automatically sets `__name__` to the module's name (for example `aoc_common.runner`, or `__main__` when you run a file directly). That gives you two big wins:

1. **Clear origin:** Every log line shows which file produced it.
2. **One place in charge:** Helper modules simply log messages with their named logger; only your main script (or test runner) decides the log level, format, and whether output goes to the console or a file. That also lets you turn on `DEBUG` for *just* your own module while keeping libraries quiet.

Two small habits make standard logging even cleaner:

1. **Lazy `%`-formatting**: Pass arguments separately (`logger.debug("Visited %d states", len(seen))`) rather than eager f-strings. If `DEBUG` is disabled, Python skips formatting its value entirely!
2. **`pathlib.Path` with `encoding="utf-8"`**: Always specify `encoding="utf-8"` when writing log files so Unicode symbols or box characters never break across platforms.

```python
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def configure_basic_logging(log_file: Path | None = None, *, verbose: bool = False) -> None:
    """Configure standard console and optional file logging."""
    level = logging.DEBUG if verbose else logging.INFO
    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%H:%M:%S",
    )

    handlers: list[logging.Handler] = []

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    handlers.append(console_handler)

    if log_file is not None:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file, mode="w", encoding="utf-8")
        file_handler.setFormatter(formatter)
        handlers.append(file_handler)

    logging.basicConfig(level=level, handlers=handlers, force=True)
```

Notice `force=True` on `logging.basicConfig`: if a Jupyter notebook or another library already attached a handler, `force=True` cleanly replaces stale handlers instead of printing duplicate lines.

---

## Modern Logging in AoC with `Rich` and `aoc_common`

Rather than writing custom ANSI formatter subclasses by hand, modern scripts in this repository delegate terminal formatting to `Rich` via [`aoc_common`](/python/reusable_code):

```python
import logging
import aoc_common as ac

ac.setup_logging(logging.DEBUG)  # Attaches RichHandler with colourised levels & tracebacks
logger = logging.getLogger(__name__)
logger.info("Sample checks passed")
logger.debug("Grid dimensions: %dx%d", 140, 140)
```

### Automatic CLI & `--json` Support

When you run a puzzle through [Template v3](/python/my-aoc-template3) or `uv run aoc run`:

- Default runs call `ac.setup_logging(logging.INFO)`, keeping normal puzzle runs crisp and uncluttered.
- Passing `-d` or `--debug` switches `setup_logging` to `logging.DEBUG` automatically so you can inspect internal state without editing source code.
- Passing `--json` sets `stderr=True` (`ac.setup_logging(..., stderr=True)`), routing diagnostic logs to `stderr` so `stdout` emits pure, parseable JSON for automation and benchmarking scripts.
- Passing `ac.setup_file_logging(logger, folder)` adds a UTF-8 log file alongside terminal output whenever you want to inspect huge trace logs in an editor.

For full styling controls (`Console`, markup, `Table`), see [Terminal Colours & Rich](/python/colours).
