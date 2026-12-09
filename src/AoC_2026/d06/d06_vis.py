"""Visualisation script for AoC 2026 Day 6: Obscured Airfield.

Generates the 4-act smoothstep animation (tangled wire loom -> unfolded 9x9
grid -> dihedral flip/rotate -> airfield pin snap) with optical neon bloom via
:class:`aoc_common.vis.FrameRecorder`.

Run directly::

    uv run --no-sync python src/AoC_2026/d06/d06_vis.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.collections import LineCollection
from matplotlib.figure import Figure
from PIL import Image, ImageChops, ImageFilter

import aoc_common.vis as vis


def smoothstep(t: float) -> float:
    """Cubic Hermite easing curve mapping ``0..1`` smoothly to ``0..1``."""
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def add_bloom(img: Image.Image, *, radius: float = 2.5, intensity: float = 0.45) -> Image.Image:
    """Apply subtle optical neon bloom via Gaussian blur + screen blend."""
    glow = img.filter(ImageFilter.GaussianBlur(radius=radius))
    if intensity < 1.0:
        glow = Image.fromarray((np.asarray(glow, dtype=np.float32) * intensity).astype(np.uint8))
    return ImageChops.screen(img, glow)


def _build_layouts(
    grid_size: int,
) -> tuple[list[tuple[int, int]], np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Build orthogonal wire edges and the 4 keyframe coordinate arrays."""
    rng = np.random.default_rng(202606)
    num_nodes = grid_size * grid_size
    centre = (grid_size - 1) / 2.0

    edges = [
        (r * grid_size + c, r * grid_size + (c + 1))
        for r in range(grid_size)
        for c in range(grid_size - 1)
    ] + [
        (r * grid_size + c, (r + 1) * grid_size + c)
        for r in range(grid_size - 1)
        for c in range(grid_size)
    ]

    angles = rng.uniform(0, 2 * np.pi, num_nodes)
    radii = rng.uniform(0.4, centre + 0.6, num_nodes)
    p_tangled = np.column_stack([centre + radii * np.cos(angles), centre + radii * np.sin(angles)])
    p_unfolded = np.array([(float(c), float(r)) for r in range(grid_size) for c in range(grid_size)])
    rel = p_unfolded - centre
    p_rotated = np.column_stack([centre + rel[:, 1], centre + rel[:, 0]])  # fliplr + rot90
    p_snapped = p_rotated + np.array([4.5, 3.5])
    return edges, p_tangled, p_unfolded, p_rotated, p_snapped


def _render_morph_frame(
    fig: Figure,
    ax: Axes,
    pts: np.ndarray,
    edges: list[tuple[int, int]],
    anchors: list[int],
    anchor_colours: list[str],
    p_snapped: np.ndarray,
    centre_node: int,
    title: str,
    subtitle: str,
    *,
    show_pins: bool = False,
    snapped: bool = False,
) -> Image.Image:
    """Render one frame of the Day 6 untangle/alignment morph with optical bloom."""
    ax.clear()
    ax.set_facecolor("#0B1120")
    ax.set_xlim(-1.6, 13.8)
    ax.set_ylim(12.8, -1.6)
    ax.set_aspect("equal")
    ax.grid(True, color="#1E293B", linewidth=0.6)
    ax.tick_params(colors="#64748B", labelsize=8)
    for spine in ax.spines.values():
        spine.set_color("#334155")

    if show_pins:
        for idx, col in zip(anchors, anchor_colours):
            px, py = p_snapped[idx]
            ax.scatter([px], [py], s=260, facecolors="none", edgecolors=col, linewidths=2.2, linestyle="--", zorder=2)

    segs = [[pts[u], pts[v]] for u, v in edges]
    ax.add_collection(LineCollection(segs, colors="#38BDF8", linewidths=1.1, alpha=0.45, zorder=3))
    ax.scatter(pts[:, 0], pts[:, 1], s=28, color="#94A3B8", edgecolors="#E2E8F0", linewidths=0.4, zorder=4)

    for idx, col in zip(anchors, anchor_colours):
        ax.scatter([pts[idx, 0]], [pts[idx, 1]], s=110, color=col, edgecolors="white", linewidths=1.5, zorder=5)
    ax.scatter(
        [pts[centre_node, 0]],
        [pts[centre_node, 1]],
        s=170 if snapped else 110,
        color="#FACC15",
        edgecolors="white",
        marker="*" if snapped else "o",
        linewidths=1.4,
        zorder=6,
    )

    ax.set_title(f"{title}\n{subtitle}", color="#F8FAFC", fontsize=10, fontweight="bold", pad=8)
    return add_bloom(vis.figure_to_image(fig))


def visualise_untangle_morph(output_path: Path, *, grid_size: int = 9) -> Path:
    """Render the 4-act Untangle -> Orient -> Snap animation as an animated WebP."""
    edges, p_tangled, p_unfolded, p_rotated, p_snapped = _build_layouts(grid_size)
    anchors = [1 * grid_size + 2, 6 * grid_size + 1, 2 * grid_size + 7]
    anchor_colours = ["#EF4444", "#0EA5E9", "#10B981"]
    centre_node = (grid_size // 2) * grid_size + (grid_size // 2)

    fig, ax = plt.subplots(figsize=(6.4, 5.8), dpi=100)
    fig.patch.set_facecolor("#0B1120")
    fig.subplots_adjust(left=0.06, right=0.97, top=0.88, bottom=0.06)

    recorder = vis.FrameRecorder()

    def step_frame(pts: np.ndarray, title: str, subtitle: str, *, show_pins: bool = False, snapped: bool = False) -> Image.Image:
        frame = _render_morph_frame(
            fig, ax, pts, edges, anchors, anchor_colours, p_snapped, centre_node,
            title, subtitle, show_pins=show_pins, snapped=snapped,
        )
        recorder.add_image(frame)
        return frame

    # Act 1: Hold tangled loom
    first = step_frame(p_tangled, "Act 1: Tangled Airfield Wire Loom", "81 lights, 144 orthogonal wires — no coordinates yet")
    for _ in range(8):
        recorder.add_image(first)

    # Act 2: Smoothstep untangle
    last = first
    for i in range(1, 17):
        s = smoothstep(i / 16)
        last = step_frame(
            (1 - s) * p_tangled + s * p_unfolded,
            "Act 2: Untangling into a Square Grid",
            "Typewriter scanline reconstruction (unfold_grid)",
        )
    for _ in range(5):
        recorder.add_image(last)

    # Act 3: Rotate & flip in place
    for i in range(1, 13):
        s = smoothstep(i / 12)
        step_frame(
            (1 - s) * p_unfolded + s * p_rotated,
            "Act 3: Orienting to Match Anchor Pins",
            "Testing 8 dihedral symmetries (np.fliplr + np.rot90)",
            show_pins=True,
        )

    # Act 4: Slide & snap onto pins
    for i in range(1, 15):
        s = smoothstep(i / 14)
        last = step_frame(
            (1 - s) * p_rotated + s * p_snapped,
            "Act 4: Sliding onto Airfield Coordinates",
            "Constant translation shift +(dx, dy) locks all 3 pins",
            show_pins=True,
            snapped=(i == 14),
        )
    for _ in range(14):
        recorder.add_image(last)

    plt.close(fig)
    return recorder.save_webp(output_path, fps=12, quality=82, show_progress=True)


if __name__ == "__main__":
    out = Path(__file__).parent / "output" / "d06_untangle_morph.webp"
    saved = visualise_untangle_morph(out)
    print(f"Saved {saved} ({saved.stat().st_size // 1024} KB)")
