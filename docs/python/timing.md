---
title: Timing and Progress
description: Benchmarking execution time in Python with time.perf_counter, the ac.timer context manager, automated Template v3 profiling, tqdm (including tqdm.auto), and rich.progress.
main_img:
  name: Timing and Progress
  link: /assets/images/progress.jpg
tags: 
  - name: Time
    link: https://docs.python.org/3/library/time.html
  - name: String format()
    link: https://www.w3schools.com/python/ref_string_format.asp
  - name: f-strings
    link: https://www.freecodecamp.org/news/python-f-strings-tutorial-how-to-use-f-strings-for-string-formatting
  - name: tqdm (progress bar)
    link: https://pypi.org/project/tqdm
---
## Page Contents

- [Measuring Time with time.perf_counter](#measuring-time-with-timeperf_counter)
- [The ac.timer() Context Manager](#the-actimer-context-manager)
- [Automated Profiling in Template v3](#automated-profiling-in-template-v3)
- [Progress Bars with `tqdm` and `rich.progress`](#progress-bars-with-tqdm-and-richprogress)
- [Examples](#examples)

## Measuring Time with time.perf_counter

The standard library [time](https://docs.python.org/3/library/time.html){:target="_blank"} module is the most straightforward way to measure elapsed code execution time in Python.

For basic benchmarking, use `time.perf_counter()`. Unlike `time.time()`, `perf_counter()` is a **monotonic clock** with the highest available resolution on your platform, meaning it is not affected by system clock updates or daylight saving adjustments:

```python
import time

t1 = time.perf_counter()
time.sleep(2)  # Simulate a 2-second computation
t2 = time.perf_counter()

print(f"Execution time: {t2 - t1:0.4f} seconds")
```

Output:

```text
Execution time: 2.0037 seconds
```

We format the elapsed duration with 4 decimal places of precision using `:0.4f` inside a Python f-string.

Here is a shorter measurement:

```python
import time

t1 = time.perf_counter()
time.sleep(0.01)  # Simulate waiting for 10ms
t2 = time.perf_counter()

print(f"Execution time: {t2 - t1:0.4f} seconds")
```

Output:

```text
Execution time: 0.0109 seconds
```

## The ac.timer() Context Manager

Writing manual `t1` and `t2` boilerplate around every function quickly clutters your solution. To keep things clean, our shared `aoc_common` library provides the `ac.timer()` context manager in `src/aoc_common/aoc_commons.py`:

```python
import aoc_common.aoc_commons as ac

with ac.timer("Solving Part 1"):
    # Run intensive algorithm or search
    result = solve_part1(data)
```

When the `with` block finishes, `ac.timer()` calculates the elapsed time and logs it automatically through the configured logger:

```text
INFO Solving Part 1: 0.145 seconds
```

## Automated Profiling in Template v3

Even better: in modern [Template v3](/python/my-aoc-template3) solutions, you do not need to write any timing code at all!

When you execute a puzzle with `uv run aoc run <target>`:

```bash
uv run aoc run 2026d01
```

The shared test runner (`src/aoc_common/runner.py`) uses `perf_counter` under the hood to time each part cleanly (parsing runs beforehand into fresh copies so mutations cannot leak):

1. Part 1 execution time (`part1`).
2. Part 2 execution time (`part2`).

It formats the elapsed duration dynamically with `ac.format_duration` (rendering microseconds, milliseconds, or seconds appropriately) and displays the results in a clean Rich summary table with colourised status markers.

## Progress Bars with `tqdm` and `rich.progress`

The [tqdm](https://pypi.org/project/tqdm/){:target="_blank"} package is a fantastic utility for displaying **dynamic progress bars**. When working on a heavy algorithm (such as simulating millions of state transitions), `tqdm` provides real-time feedback on iteration speed, percent completed, and estimated time remaining.

To install `tqdm` into your managed environment using `uv`:

```bash
uv add tqdm
```

Wrap `tqdm` around any iterable — prefer **`tqdm.auto`** so the same code automatically picks the right bar for both terminals and Jupyter notebooks:

```python
from time import sleep
from tqdm.auto import tqdm

steps = 10

for step in tqdm(range(steps)):
    sleep(0.5)
```

Which import to choose:

| Import | Best For |
| :--- | :--- |
| `from tqdm.auto import tqdm` | **Recommended default:** uses a rich widget in Jupyter and a terminal bar in scripts |
| `from tqdm import tqdm` | Terminal-only scripts (also supports manual `tqdm(total=..., desc=..., unit="frame")`) |
| `from tqdm.notebook import tqdm` | Explicitly forcing Jupyter widget output (older 2017/2023/2024 notebooks) |
| `from rich.progress import track` | Colourised terminal bars with **no extra package** if `Rich` is already installed |

![Progress Bar]({{ '/assets/images/progress_bar.gif' | relative_url }})

### Built-In Alternative: `rich.progress`

Because [`Rich`](https://rich.readthedocs.io/){:target="_blank"} is already a core dependency in this repository's `pyproject.toml`, you can add colourised terminal progress bars without importing `tqdm` at all (used in [`src/AoC_2026/d06/d06.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2026/d06/d06.py){:target="_blank"} and [Animations](/python/animations)):

```python
from time import sleep
from rich.progress import track

for step in track(range(10), description="Simulating..."):
    sleep(0.5)
```

For broader terminal styling (`Console`, tables, markup), see [Terminal Colours & Rich](/python/colours).

## Examples

See how progress bars and timing can be applied in practice:

- [2022 Day 11 Walkthrough](/2022/11)
- [My Advent of Code Template v3](/python/my-aoc-template3)
