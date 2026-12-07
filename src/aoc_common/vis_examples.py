"""Tiny, self-contained runnable reference for modern AoC visualisation patterns.

Run directly from the repository root to generate all five reference outputs::

    uv run python -m aoc_common.vis_examples --out /tmp/aoc_vis_demo

Each function is intentionally short and copy-pasteable so it can serve as a
starting point for 2026+ puzzle visualisations, and is exercised in CI by
``src/tests/test_vis.py`` to guarantee it never rots.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import aoc_common.aoc_commons as ac
import aoc_common.vis as vis


def demo_terminal_points() -> str:
    """Render sparse 2D points straight to the terminal (OCR / folding puzzles)."""
    dots = {
        ac.Point(0, 0), ac.Point(0, 1), ac.Point(0, 2), ac.Point(0, 3), ac.Point(0, 4),
        ac.Point(1, 2), ac.Point(2, 2),
        ac.Point(3, 0), ac.Point(3, 1), ac.Point(3, 2), ac.Point(3, 3), ac.Point(3, 4),
        ac.Point(5, 0), ac.Point(6, 0), ac.Point(7, 0),
        ac.Point(6, 1), ac.Point(6, 2), ac.Point(6, 3),
        ac.Point(5, 4), ac.Point(6, 4), ac.Point(7, 4),
    }
    return ac.render_points(dots, fill_char="#", empty_char=" ")


def demo_static_grid_png(out_dir: Path) -> Path:
    """Render a discrete 2D grid to a crisp scaled PNG using CSS colour names."""
    grid = ac.Grid.from_text(
        "########\n"
        "#S..#..#\n"
        "#.#.#.##\n"
        "#...#E.#\n"
        "########"
    )
    palette = {
        "#": "midnightblue",
        ".": "whitesmoke",
        "S": "limegreen",
        "E": "gold",
    }
    img = vis.grid_to_image(grid, palette, scale=24)
    out_path = out_dir / "01_static_grid.png"
    img.save(out_path)
    return out_path


def demo_grid_animation(out_dir: Path) -> Path:
    """Animate a discrete 2D grid straight to animated WebP (no Matplotlib)."""
    palette = {".": "darkorange", ">": "black", "v": "white"}
    rows, cols = 8, 10
    recorder = vis.FrameRecorder()

    for step in range(10):
        grid = [["."] * cols for _ in range(rows)]
        for r in range(rows):
            grid[r][(r + step) % cols] = ">"
        for c in range(0, cols, 2):
            grid[(c + step) % rows][c] = "v"
        recorder.add_grid(grid, palette, scale=20)

    return recorder.save_webp(out_dir / "02_grid_animation.webp", fps=8)


def demo_scatter_animation(out_dir: Path) -> Path:
    """Animate moving entities by reusing Matplotlib scatter artists + FrameRecorder."""
    fig, ax = plt.subplots(figsize=(4.5, 4.5), dpi=90)
    ax.set_aspect("equal")
    ax.set_facecolor("black")
    ax.set_xlim(-1, 10)
    ax.set_ylim(-1, 10)

    trail_sc = ax.scatter([], [], marker="x", s=30, color="grey")
    body_sc = ax.scatter([], [], marker="o", s=45, color="white")
    head_sc = ax.scatter([], [], marker="o", s=95, color="red")

    path = [(i, i) for i in range(9)] + [(8, 8 - i) for i in range(1, 5)]
    trail: list[tuple[int, int]] = []

    recorder = vis.FrameRecorder()
    for step in range(len(path)):
        head = path[step]
        body = path[max(0, step - 3) : step]
        if step >= 3:
            trail.append(path[step - 3])

        trail_sc.set_offsets(trail or np.empty((0, 2)))
        body_sc.set_offsets(body or np.empty((0, 2)))
        head_sc.set_offsets([head])
        ax.set_title(f"Step {step} | trail {len(trail)}")
        recorder.add_figure(fig)

    plt.close(fig)
    return recorder.save_webp(out_dir / "03_scatter_animation.webp", fps=6)


def demo_terrain_path(out_dir: Path) -> Path:
    """Plot a 2D elevation/distance array with imshow + path overlay + colourbar."""
    yy, xx = np.mgrid[0:20, 0:30]
    heights = np.clip(25 - np.hypot(xx - 22, yy - 10) * 1.4, 0, 25)
    path_x = [1, 6, 12, 18, 22, 22]
    path_y = [10, 12, 14, 13, 12, 10]

    fig, ax = plt.subplots(figsize=(6, 3.2), dpi=110)
    im = ax.imshow(heights, cmap="terrain", origin="upper")
    ax.plot(path_x, path_y, color="crimson", linewidth=2.2, label="Shortest path")
    ax.scatter([path_x[0]], [path_y[0]], color="lime", edgecolors="black", s=50, zorder=5, label="Start")
    ax.scatter([path_x[-1]], [path_y[-1]], color="gold", edgecolors="black", marker="*", s=100, zorder=5, label="Goal")
    ax.set_axis_off()
    ax.legend(loc="upper left", framealpha=0.88, fontsize=8)
    fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02, label="Elevation")
    fig.tight_layout()

    out_path = out_dir / "04_terrain_path.png"
    fig.savefig(out_path, dpi=110, bbox_inches="tight")
    plt.close(fig)
    return out_path


def run_all(out_dir: Path) -> dict[str, Path | str]:
    """Run all five modern visualisation reference examples."""
    out_dir.mkdir(parents=True, exist_ok=True)
    return {
        "terminal_points": demo_terminal_points(),
        "static_grid_png": demo_static_grid_png(out_dir),
        "grid_animation_webp": demo_grid_animation(out_dir),
        "scatter_animation_webp": demo_scatter_animation(out_dir),
        "terrain_path_png": demo_terrain_path(out_dir),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate modern AoC visualisation reference outputs.")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("/tmp/aoc_vis_demo"),
        help="Output directory for generated PNG/WebP reference files (default: /tmp/aoc_vis_demo).",
    )
    args = parser.parse_args()

    results = run_all(args.out)
    print("Terminal points demo:\n" + str(results["terminal_points"]) + "\n")
    for name, value in results.items():
        if isinstance(value, Path):
            print(f"  {name:24s} -> {value} ({value.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
