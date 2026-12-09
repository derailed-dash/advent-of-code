---
title: Animations & Live Visualisations in Python
description: How to animate Advent of Code simulations in Python using aoc_common.vis.FrameRecorder (animated WebP & GIF), Matplotlib FuncAnimation (2D & 3D H.264 MP4), and Rich live terminal UIs.
main_img:
  name: BFS Flood-Fill Animation
  link: /assets/images/python-vis-floodfill.webp
tags:
  - name: aoc_common.vis
    link: /python/reusable_code
  - name: Visualisations & Static Plots
    link: /python/visualisation
  - name: Working with Images (Pillow)
    link: /python/images
  - name: Matplotlib FuncAnimation
    link: https://matplotlib.org/stable/api/animation_api.html
  - name: Rich Live TUI
    link: https://github.com/Textualize/rich
---
## Page Contents

- [Overview & Format Guide (GIF vs WebP vs MP4)](#overview--format-guide-gif-vs-webp-vs-mp4)
- [Fast Grid & Figure Animations with `aoc_common.vis.FrameRecorder`](#fast-grid--figure-animations-with-aoc_commonvisframerecorder)
  - [Example 1: 2D BFS Flood-Fill Grid Animation (No Matplotlib Needed)](#example-1-2d-bfs-flood-fill-grid-animation-no-matplotlib-needed)
  - [Example 2: Capturing Matplotlib Figures into `FrameRecorder`](#example-2-capturing-matplotlib-figures-into-framerecorder)
  - [Example 3: Colour-Mapped Ring Animation (`cmap` LUT + `show_progress=True`)](#example-3-colour-mapped-ring-animation-cmap-lut--show_progresstrue)
- [Legacy vs Modern AoC Animation Case Studies](#legacy-vs-modern-aoc-animation-case-studies)
  - [2D Hexagons Animation (Legacy Per-Frame PNGs vs `FrameRecorder`)](#2d-hexagons-animation-legacy-per-frame-pngs-vs-framerecorder)
  - [2D Migration Animation (Legacy Scatter/`BytesIO` vs `add_grid`)](#2d-migration-animation-legacy-scatterbytesio-vs-add_grid)
  - [Rendering an Animated Snake with Scatter (Legacy `axes.clear` vs Pre-Created Artists)](#rendering-an-animated-snake-with-scatter-legacy-axesclear-vs-pre-created-artists)
- [Animating with Matplotlib (`FuncAnimation`)](#animating-with-matplotlib-funcanimation)
  - [2D Guard Patrol (`VisGuardMap` -> MP4)](#2d-guard-patrol-visguardmap---mp4)
  - [Complex 3D Animations (`Line3DCollection` -> H.264 MP4)](#complex-3d-animations-line3dcollection---h264-mp4)
- [Console & TUI Visualisation with Rich](#console--tui-visualisation-with-rich)

## Overview & Format Guide (GIF vs WebP vs MP4)

> **Looking for static 2D/3D plots, Plotly, or Seaborn charts?** Head to [Visualisations & Plots](/python/visualisation). **Looking for Pillow image resizing, alpha compositing, or `ImageDraw`?** See [Working with Images](/python/images).
>
> **Runnable Reference Starter Kit:** Generate live copies of the core grid, scatter, and terrain patterns anytime with:
>
> ```bash
> uv run python -m aoc_common.vis_examples --out /tmp/aoc_vis_demo
> ```

Huge multi-megabyte GIFs bloat Git repositories and slow down web pages (some of my early 2021–2025 GIFs hit 6–85 MB!). Choose your export format based on length and colour depth:

| Format | Best For | Pros | Cons | How to Export |
| :--- | :--- | :--- | :--- | :--- |
| **Animated WebP** | Almost all web/blog grid & diagram animations | Full 24-bit colour, typically **5–10× smaller than GIF**, native browser support, zero `ffmpeg` needed | Slightly older desktop viewers may not animate it | `recorder.save_webp("out.webp", fps=10, quality=80)` |
| **Optimised GIF** | Short, low-colour diagrams (≤ 60 frames, ≤ 64 colours) or Discord/chat embeds | Universal compatibility everywhere | 256-colour palette cap; balloons rapidly on smooth gradients or > 100 frames | `recorder.save_gif("out.gif", fps=10, colors=64, max_width=800)` |
| **H.264 MP4** | Long simulations (> 100 frames), smooth Matplotlib gradients, or 3D orbits | Scrubbing playback controls, tiny file size for long videos, 30–60 fps | Requires `<video>` tag in Markdown and `ffmpeg` installed | `recorder.save_mp4("out.mp4", fps=24)` or `FuncAnimation.save(..., writer="ffmpeg")` |

> **Embedding animated WebP in Markdown:** Animated WebP renders natively using standard Markdown image syntax — `![My animation](/assets/images/python-vis-floodfill.webp)` — just like a GIF! Jekyll turns it into a plain `<img>` tag, and every modern browser (Chrome, Edge, Firefox, Safari) plays it automatically with no `<video>` tag or JavaScript required.

## Fast Grid & Figure Animations with `aoc_common.vis.FrameRecorder`

In earlier 2022–2025 scripts, I wrote ad-hoc `self._animator.add_frame(BytesIO)` wrappers around `plt.savefig()`. That pattern is now replaced by [`aoc_common.vis.FrameRecorder`](/python/reusable_code#visualisation--animation-aoc_commonvis), which either renders 2D grids directly with `add_grid()` (accepting CSS3 colour names, `#RRGGBB` hex strings, or RGB tuples) or captures Matplotlib figures straight from `buffer_rgba()` with `add_figure()`.

### Example 1: 2D BFS Flood-Fill Grid Animation (No Matplotlib Needed)

```python
from collections import deque
import aoc_common.vis as vis

# 0=empty, 1=wall, 2=visited, 3=active frontier, 4=start
palette = ["whitesmoke", "midnightblue", "dodgerblue", "darkorange", "forestgreen"]

recorder = vis.FrameRecorder()
recorder.add_grid(grid, palette, scale=28)

frontier = deque([start])
visited = {start}
while frontier:
    grid[grid == 3] = 2  # Previous frontier becomes visited
    for _ in range(len(frontier)):
        cx, cy = frontier.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = cx + dx, cy + dy
            if 0 <= nx < w and 0 <= ny < h and grid[ny, nx] == 0 and (nx, ny) not in visited:
                visited.add((nx, ny))
                grid[ny, nx] = 3
                frontier.append((nx, ny))
    recorder.add_grid(grid, palette, scale=28)

recorder.save_webp("output/floodfill.webp", fps=6, quality=85)
```

That 35-frame animation weighs just **16.7 KB** as an animated WebP:

![35-frame BFS flood-fill animation generated with aoc_common.vis FrameRecorder](/assets/images/python-vis-floodfill.webp)

### Example 2: Capturing Matplotlib Figures into `FrameRecorder`

```python
import matplotlib.pyplot as plt
import aoc_common.vis as vis

recorder = vis.FrameRecorder()
fig, ax = plt.subplots(figsize=(6, 4), dpi=100)

for step, grid in enumerate(simulation_steps):
    ax.clear()
    ax.imshow(grid, cmap="viridis", vmin=0, vmax=3)
    ax.set_title(f"Step {step}")
    recorder.add_figure(fig)  # Zero BytesIO PNG round-trip!

plt.close(fig)
recorder.save_webp("output/sim.webp", fps=10, quality=80)
```

- **When to prefer `FrameRecorder` over `FuncAnimation`:** Whenever frame logic is driven by a puzzle simulation loop (BFS, falling sand, cellular automata) or you want pixel-sharp grids without Matplotlib overhead.
- **When to prefer `FuncAnimation`:** When you already have all frames/positions pre-computed and want smooth Matplotlib axes/legends blitted directly to MP4.

For a real AoC example of this grid-simulation animation pattern, see [2025 Day 4](/2025/4):

![Day 4 GIF]({{'/assets/media/2025_d04_vis.gif' | relative_url }})

### Example 3: Colour-Mapped Ring Animation (`cmap` LUT + `show_progress=True`)

Taken from [2026 Day 6: Obscured Airfield](/2026/6) ([`d06.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2026/d06/d06.py){:target="_blank"}), this reference pattern shows how to render a smooth multi-step gradient on a discrete grid **without** creating a Matplotlib figure:

- We borrow `plt.get_cmap("plasma")` + `np.linspace(...)` purely to generate a smooth list of RGB colours for our lookup table (`palette`), mixing hex strings (`"#0F172A"`), RGB tuples, and CSS3 names (`"gold"`).
- `vis.FrameRecorder.add_grid()` paints the integer `canvas` directly via NumPy + Pillow (~50× faster than Matplotlib figure rendering).
- Passing `show_progress=True` displays a Rich stderr spinner while encoding the WebP (silent by default so unit tests and `--json` runs stay clean).

```python
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from rich.progress import track
import aoc_common.vis as vis


def visualise_rings(grid_ids: list[list[int]], rings: list[set[int]], output_path: Path) -> Path:
    size = len(grid_ids)
    pos_by_id = {light: (x, y) for y, row in enumerate(grid_ids) for x, light in enumerate(row)}

    # Borrow Matplotlib's colormap registry purely as a gradient generator (no figure created)
    cmap = plt.get_cmap("plasma")
    ring_colours: list[vis.RGB] = [
        (int(r * 255), int(g * 255), int(b * 255))
        for r, g, b, _ in (cmap(float(t)) for t in np.linspace(0.15, 0.87, max(1, len(rings) - 1)))
    ]
    # LUT: 0 = unpeeled dark slate, 1..k-1 = ring gradient, k = gold middle light
    palette: list[vis.Colour] = ["#0F172A", *ring_colours, "gold"]

    canvas = np.zeros((size, size), dtype=np.int32)
    scale = max(6, 420 // size)  # Target ~420 px wide with a 6 px minimum cell floor

    recorder = vis.FrameRecorder()
    recorder.add_grid(canvas, palette, scale=scale)  # Blank frame 0
    for idx, ring in enumerate(track(rings, description="Rendering rings..."), start=1):
        for light in ring:
            x, y = pos_by_id[light]
            canvas[y, x] = idx  # NumPy indexes rows first: [y, x]
        recorder.add_grid(canvas, palette, scale=scale)

    for _ in range(10):  # Brief hold on final frame before looping
        recorder.add_grid(canvas, palette, scale=scale)

    return recorder.save_webp(output_path, fps=8, quality=85, show_progress=True)
```

That 32-frame `410 × 410` animated WebP weighs just **14 KB**:

![Animated concentric onion-peeling rings from 2026 Day 6](/assets/images/2026-06-onion-peel.webp){:style="width:380px"}

## Legacy vs Modern AoC Animation Case Studies

These three real AoC puzzles show how my 2020–2022 animation code evolved into much shorter, faster modern patterns with `FrameRecorder`.

### 2D Hexagons Animation (Legacy Per-Frame PNGs vs `FrameRecorder`)

> **Legacy approach (not recommended for new code):** This 2020 example creates a brand-new `plt.subplots()` figure and saves a temporary PNG file to disk on every single frame.

Taken from [2020 Day 24: Hexagons and Neighbours](https://github.com/derailed-dash/Advent-of-Code/tree/master/src/AoC_2020/d24_hexagons_and_neighbours):

```python
def vis_state(black_tiles, all_tiles, iteration):
    white_tiles = all_tiles.difference(black_tiles)

    all_x, all_y = zip(*all_tiles)
    white_x, white_y = zip(*white_tiles)
    black_x, black_y = zip(*black_tiles)
    
    min_x, max_x = min(all_x), max(all_x)
    min_y, max_y = min(all_y), max(all_y)

    # hexagon!
    shape = 'h'

    fig, ax = plt.subplots(dpi=141)
    ax.set_facecolor('xkcd:orange')
    ax.set_xlim(min_x-1, max_x+1)
    ax.set_ylim(min_y-1, max_y+1)

    # we want x axis compressed, given our hex geometry.
    # I.e. given that e or w = 2 units.
    ax.set_aspect(1.75)

    # dynamically compute the marker size
    fig.canvas.draw()
    mkr_size = ((ax.get_window_extent().width / (max_x-min_x) * (134/fig.dpi)) ** 2)

    # make sure the ticks have integer values
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    
    ax.scatter(black_x, black_y, marker=shape, s=mkr_size, color='black', edgecolors='black')
    ax.scatter(white_x, white_y, marker=shape, s=mkr_size, color='white', edgecolors='black')
    ax.set_title(f"Tile Floor, Iteration: {iteration-1}")
    
    output_dir = Path(OUTPUT_DIR)
    output_dir.mkdir(parents=True, exist_ok=True)

    # save the plot as a frame and close the figure to avoid leaking memory
    filename = output_dir / f"tiles_anim_{iteration}.png"
    plt.savefig(filename)
    plt.close(fig)
    anim_frame_files.append(filename)
```

![Hexagons Animation](/assets/images/opt_hex_anim.gif)

#### Modern Replacement (Reused Artists + `FrameRecorder`)

Instead of rebuilding `plt.subplots()` and writing temporary PNGs to disk on every step, reuse two `scatter` artists via `set_offsets()` and export directly to animated WebP:

```python
import matplotlib.pyplot as plt
import numpy as np
import aoc_common.vis as vis

fig, ax = plt.subplots(dpi=120)
ax.set_facecolor("xkcd:orange")
ax.set_aspect(1.75)
black_scat = ax.scatter([], [], marker=shape, s=mkr_size, color="black")
white_scat = ax.scatter([], [], marker=shape, s=mkr_size, color="white", edgecolors="black")

recorder = vis.FrameRecorder()
for step, (black_pts, white_pts) in enumerate(hex_history):
    black_scat.set_offsets(list(black_pts) or np.empty((0, 2)))
    white_scat.set_offsets(list(white_pts) or np.empty((0, 2)))
    ax.set_title(f"Tile Floor, Iteration: {step}")
    recorder.add_figure(fig)  # Zero disk PNGs, zero BytesIO!

plt.close(fig)
recorder.save_webp("output/hex_anim.webp", fps=8)
```

Output (re-run on the same 2020 Day 24 sample input — 10 frames, animated WebP, 23% smaller than the legacy GIF with stable axes and zero temp files):

![Modern Hexagons Animation (WebP)](/assets/images/python-vis-hex-modern.webp){:style="width:480px"}

### 2D Migration Animation (Legacy Scatter/`BytesIO` vs `add_grid`)

Taken from [2021 Day 25: Migrating Sea Cucumbers](/2021/25):

```python
    def _render_frame(self):
        """ Only renders an animation frame if we've attached an Animator """
        if not self._animator:
            return
        
        east = set()
        south = set()
        
        for y in range(self._grid_len):
            for x in range(self._row_len):
                if self._grid[y][x] == ">":
                    east.add((x,y))
                elif self._grid[y][x] == "v":
                    south.add((x,y))
        
        east_x, east_y = zip(*east)
        south_x, south_y = zip(*south)
        
        axes, mkr_size = self._plot_info
        
        axes.clear()
        min_x, max_x = -0.5, self._row_len - 0.5
        min_y, max_y = -0.5, self._grid_len - 0.5
        axes.set_xlim(min_x, max_x)
        axes.set_ylim(max_y, min_y)
        
        axes.scatter(east_x, east_y, marker=">", s=mkr_size, color="black")
        axes.scatter(south_x, south_y, marker="v", s=mkr_size, color="white")
        
        # save the plot as a frame; store the frame in-memory, using a BytesIO buffer
        frame = BytesIO()
        plt.savefig(frame, format='png') # save to memory, rather than file
        self._animator.add_frame(frame)

    def setup_fig(self):
        if not self._animator:
            return
        
        my_dpi = 120
        fig, axes = plt.subplots(figsize=(1024/my_dpi, 768/my_dpi), dpi=my_dpi, facecolor="black") # set size in pixels

        axes.get_xaxis().set_visible(False)
        axes.get_yaxis().set_visible(False)
        axes.set_aspect('equal') # set x and y to equal aspect
        axes.set_facecolor('xkcd:orange')
        
        min_x, max_x = -0.5, self._row_len - 0.5
        min_y, max_y = -0.5, self._grid_len - 0.5
        axes.set_xlim(min_x, max_x)
        axes.set_ylim(max_y, min_y)

        # dynamically compute the marker size
        fig.canvas.draw()
        mkr_size = ((axes.get_window_extent().width / (max_x-min_x) * (45/fig.dpi)) ** 2)
        return axes, mkr_size
```

![Migrating Sea Cucumbers](/assets/images/opt_migrating_sea_cucumbers.gif)

#### Modern Replacement (6 Lines with `aoc_common.vis.FrameRecorder`)

Because this is a discrete 2D grid (`>`, `v`, `.`) with no axes or legends needed, skipping Matplotlib altogether and calling `vis.FrameRecorder.add_grid()` replaces 55 lines of scatter/`BytesIO` boilerplate and runs **50× faster**:

```python
import aoc_common.vis as vis

palette = {".": "darkorange", ">": "black", "v": "white"}
recorder = vis.FrameRecorder()
for grid_state in cucumber_steps:
    recorder.add_grid(grid_state, palette, scale=8)

recorder.save_webp("output/sea_cucumbers.webp", fps=12)
```

Output (re-run on the same 2021 Day 25 sample input — 117 frames, pixel-crisp `add_grid()` animated WebP):

![Modern Migrating Sea Cucumbers (WebP)](/assets/images/python-vis-cucumbers-modern.webp){:style="width:320px"}

### Rendering an Animated Snake with Scatter (Legacy `axes.clear` vs Pre-Created Artists)

Taken from [2022 Day 09 - Rope Bridge](/2022/9):

```python
    def _init_plt(self):
        """ Generate a Figure and Axes objects which are reused. """
        my_dpi = 120
        figure, axes = plt.subplots(figsize=(1024/my_dpi, 768/my_dpi), dpi=my_dpi, facecolor="white") # set size in pixels
        axes.set_aspect('equal') # set x and y to equal aspect
        axes.set_facecolor('xkcd:black')
        
        return figure, axes
    
    def _render_frame(self, visited: set[Point], iteration: int=0):
        """ Only renders an animation frame if we've attached an enabled Animator """
        
        fig, axes = self._plt_info
        axes.clear()
        
        # The grid will grow as the rope heads moves around
        max_x = max(self._all_head_locations, key=lambda point: point.x).x
        min_x = min(self._all_head_locations, key=lambda point: point.x).x
        max_y = max(self._all_head_locations, key=lambda point: point.y).y
        min_y = min(self._all_head_locations, key=lambda point: point.y).y
        axes.set_xlim(min_x - 2, max_x + 2)
        axes.set_ylim(min_y - 2, max_y + 2)

        # dynamically compute the marker size
        fig.canvas.draw()
        factor = 40  # Smaller factor means smaller markers
        mkr_size = int((axes.get_window_extent().width / (max_x-min_x+1) * (factor/fig.dpi)) ** 2)

        # make sure the ticks have integer values
        axes.xaxis.set_major_locator(MaxNLocator(integer=True))
        
        head = self._knots[0]
        tail = self._knots[-1]
        others_knots = self._knots[1:-1]
        
        visited_x = [point.x for point in visited if point != tail]
        visited_y = [point.y for point in visited if point != tail]

        for knot in others_knots:
            axes.scatter(knot.x, knot.y, marker=MarkerStyle("."), s=mkr_size/2, color="white")
            
        axes.scatter(head.x, head.y, marker=MarkerStyle("."), s=mkr_size, color="red")
        axes.scatter(visited_x, visited_y, marker=MarkerStyle("x"), s=mkr_size/3, color="grey")
        axes.scatter(tail.x, tail.y, marker=MarkerStyle("*"), s=mkr_size/2, color="yellow")
                
        axes.set_title(f"Iteration: {iteration}; tail has visited {len(visited)} locations")
        
        # save the plot as a frame; store the frame in-memory, using a BytesIO buffer
        frame = BytesIO()
        plt.savefig(frame, format='png') # save to memory, rather than file
        self._animator.add_frame(frame)
```

![Snake](/assets/images/rope.gif)

#### Modern Replacement (Pre-Created Artists + `FrameRecorder`)

Instead of calling `axes.clear()`, looping `for knot in others_knots: axes.scatter(...)`, and encoding PNGs into `BytesIO` on every frame, pre-create four scatter artists once and update them with `set_offsets()`:

```python
import matplotlib.pyplot as plt
import numpy as np
import aoc_common.vis as vis

fig, ax = plt.subplots(figsize=(8, 6), dpi=120)
ax.set_aspect("equal")
ax.set_facecolor("black")

visited_sc = ax.scatter([], [], marker="x", s=20, color="grey")
body_sc = ax.scatter([], [], marker=".", s=40, color="white")
tail_sc = ax.scatter([], [], marker="*", s=60, color="yellow")
head_sc = ax.scatter([], [], marker=".", s=90, color="red")

recorder = vis.FrameRecorder()
for step, (knots, visited) in enumerate(rope_frames):
    visited_sc.set_offsets([(p.x, p.y) for p in visited] or np.empty((0, 2)))
    body_sc.set_offsets([(p.x, p.y) for p in knots[1:-1]])
    tail_sc.set_offsets([(knots[-1].x, knots[-1].y)])
    head_sc.set_offsets([(knots[0].x, knots[0].y)])
    ax.set_title(f"Step {step} | tail visited {len(visited)}")
    recorder.add_figure(fig)

plt.close(fig)
recorder.save_webp("output/rope.webp", fps=15)
```

Output (re-run on the same 2022 Day 09 10-knot sample input — 97 frames, animated WebP, 16% smaller than the legacy GIF):

![Modern Animated Snake (WebP)](/assets/images/python-vis-rope-modern.webp){:style="width:480px"}

## Animating with Matplotlib (`FuncAnimation`)

When you need Matplotlib axes, legends, or vector markers in an animation, `FuncAnimation(..., blit=True)` is far faster than clearing and redrawing axes every frame — provided you avoid two classic traps:
1. **Don't leak figures:** Create the figure once inside `create_animation()` (not in `__init__` *and* again in `create_animation()`), and always call `plt.close(fig)` afterwards.
2. **Update incrementally (`O(1)` per frame):** Append the new frame's point to a per-direction buffer instead of re-slicing `self._visited[:n + 1]` from scratch on every frame (`O(N^2)`).

### 2D Guard Patrol (`VisGuardMap` -> MP4)

Adapted from [2024 Day 6: Guard Gallivant](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2024/Dazbo's_Advent_of_Code_2024.ipynb){:target="_blank"}:

My `VisGuardMap` extends `GuardMap`. It animates the path of a guard moving through a grid.

- `create_animation()` sets up the animation using matplotlib's `FuncAnimation`. 
- It initialises a plot showing obstacles and creates empty scatter plots for each movement direction.
- The key is `animate_step`, called for each frame. It appends the visited grid point for step `n` to the corresponding direction buffer and updates that scatter artist's offsets in `O(1)`.
- `FuncAnimation` then compiles these frames into an animation, saved as an MP4 video file.

```python
class VisGuardMap(GuardMap):
    def __init__(self, grid_array: list[list[str]], **kwargs: object) -> None:
        super().__init__(grid_array=grid_array, **kwargs)
        self._visited_scatters: dict[str, object] = {}
        self._points_by_dir: dict[str, list[tuple[int, int]]] = {d: [] for d in VisGuardMap.DIRECTIONS}

    def _setup_fig(self) -> tuple[object, object, float, dict[str, object]]:
        """Initialise the plot and pre-create one scatter artist per direction."""
        my_dpi = 120
        fig, axes = plt.subplots(figsize=(1024 / my_dpi, 768 / my_dpi), dpi=my_dpi, facecolor="white")
        axes.tick_params(axis="both", colors="black")
        axes.invert_yaxis()
        axes.set_aspect("equal")
        axes.set_facecolor("xkcd:black")

        min_x, max_x = -0.5, self._width - 0.5
        min_y, max_y = -0.5, self._height - 0.5
        axes.set_xlim(min_x, max_x)
        axes.set_ylim(max_y, min_y)

        fig.canvas.draw()
        mkr_size = ((axes.get_window_extent().width / (max_x - min_x) * (45 / fig.dpi)) ** 2)

        obst_x, obst_y = zip(*[(point.x, point.y) for point in self._all_obstacles], strict=True)
        axes.scatter(obst_x, obst_y, marker="*", s=mkr_size * 0.5, color="xkcd:azure", label="Obstacle")

        visited_scatters = {
            dirn: axes.scatter([], [], marker=dirn, s=mkr_size * 0.5, color="white", label=f"Visited {dirn}")
            for dirn in VisGuardMap.DIRECTIONS
        }
        return fig, axes, mkr_size, visited_scatters

    def create_animation(self, output_folder: Path, file_name: str, fps: int = 10) -> Path:
        """Render the guard patrol animation and save to MP4 without leaking figures."""
        fig, _, _, self._visited_scatters = self._setup_fig()
        self._points_by_dir = {d: [] for d in VisGuardMap.DIRECTIONS}

        anim = FuncAnimation(
            fig,
            self.animate_step,
            frames=len(self._visited),
            interval=1000 / fps,
            blit=True,
        )

        output_folder.mkdir(parents=True, exist_ok=True)
        output_path = output_folder / file_name
        anim.save(output_path, writer="ffmpeg")
        plt.close(fig)
        return output_path

    def animate_step(self, n: int) -> list[object]:
        """Incrementally append step ``n`` in O(1) instead of rescanning ``[:n + 1]``."""
        point, dirn = self._visited[n]
        self._points_by_dir[dirn].append((point.x, point.y))
        self._visited_scatters[dirn].set_offsets(self._points_by_dir[dirn])
        return list(self._visited_scatters.values())
```

And we can use it like this:

```python
guard_map = VisGuardMap(data)
while guard_map.move():
    pass

guard_map.create_animation(output_folder=locations.output_dir, 
                            file_name=name, 
                            fps=fps)
```

<video width="640" controls>
  <source src="/assets/media/anim_2024d06_sample.mp4" type="video/mp4">
Your browser does not support the video tag.
</video>
<br>

### Complex 3D Animations (`Line3DCollection` -> H.264 MP4)

Taken from [2025 Day 8: Playground](/2025/8) ([`d08.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2025/d08/d08.py){:target="_blank"}), this animation connects 3D lighting circuits between junction boxes while smoothly orbiting the camera. The two key performance tricks are:

1. **`Line3DCollection`** — batching all established 3D edges into a single artist (`set_segments(...)`) instead of calling `ax.plot()` 1,000+ times.
2. **H.264 MP4 export via `ffmpeg`** — far smaller and smoother than GIF for 30 fps 3D video.

```python
from pathlib import Path
import matplotlib.animation as animation
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Line3DCollection
from tqdm import tqdm

plt.style.use("dark_background")
fig = plt.figure(figsize=(10, 8))
ax = fig.add_subplot(1, 1, 1, projection="3d")
ax.set_axis_off()
ax.set_facecolor("black")
fig.patch.set_facecolor("black")
fig.subplots_adjust(left=0, right=1, bottom=0, top=1)

# Initial 3D points + a single Line3DCollection for all established edges
scatter = ax.scatter(xs, ys, zs, c="dodgerblue", s=15, alpha=0.8)
line_segments: list[list[tuple[int, int, int]]] = []
line_collection = Line3DCollection([], colors="white", linewidths=1.5, alpha=0.5)
ax.add_collection(line_collection)
title_text = ax.text2D(0.05, 0.95, "", transform=ax.transAxes, color="white", fontsize=14)


def update(frame_idx: int) -> None:
    box1, box2, circuit_count = frames_list[frame_idx]
    ax.view_init(elev=20, azim=(frame_idx * 0.5) % 360)  # Smooth camera orbit
    line_segments.append([(box1.x, box1.y, box1.z), (box2.x, box2.y, box2.z)])
    line_collection.set_segments(line_segments)
    title_text.set_text(f"Circuits: {circuit_count}")


ani = animation.FuncAnimation(
    fig, update, frames=len(frames_list), interval=33, blit=False
)

output_path = Path("output/2025_d08_vis.mp4")
output_path.parent.mkdir(parents=True, exist_ok=True)
with tqdm(total=len(frames_list), desc="Saving MP4", unit="frame") as pbar:
    ani.save(
        output_path,
        writer="ffmpeg",
        fps=30,
        extra_args=["-vcodec", "libx264"],
        progress_callback=lambda cur, _tot: (setattr(pbar, "n", cur), pbar.refresh()),
    )
plt.close(fig)
```

Output:

<video width="100%" controls autoplay loop muted>
  <source src="/assets/media/2025_d08_vis.mp4" type="video/mp4">
Your browser does not support the video tag.
</video>
<br/>

## Console & TUI Visualisation with Rich

**Rich** (already a core dependency in `pyproject.toml`) shines for live debugging in the terminal — no GUI windows, no Matplotlib overhead, and full ANSI colour support:

- **`rich.live.Live`**: Updates a `Table`, `Panel`, or coloured grid in place at 10–30 fps while your solver runs (great for watching interval merges, BFS frontiers, or falling sand).
- **`Console(record=True).save_svg(...)`**: Exports a razor-sharp vector SVG of any terminal dashboard straight into your documentation!

```python
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

console = Console(record=True, width=72)
table = Table(title="AoC 2026 Day 5 — Live BFS Frontier", border_style="cyan")
table.add_column("Depth", justify="right", style="bold cyan")
table.add_column("New States", justify="right", style="green")
table.add_column("Total Visited", justify="right", style="yellow")
table.add_column("Sample Values", style="white")
table.add_row("0", "1", "1", "0")
table.add_row("1", "1", "2", "9")
table.add_row("2", "4", "6", "4, 11, 81, 99")
table.add_row("3", "16", "22", "1, 2, 5, 8, 13, 36, ... 999")

console.print(Panel(table, title="Rich Console.save_svg() Demo", border_style="bright_blue"))
console.save_svg("output/rich_tui.svg", title="AoC Rich TUI")
```

Here is the vector SVG exported directly by that snippet (16.7 KB):

![Rich TUI table exported directly to SVG via Console.save_svg](/assets/images/python-vis-rich-tui.svg)

And for a live zooming terminal animation from **2025 Day 5: Cafeteria** (using `rich.live.Live` + `Layout`):

```python
    def check_zoom(self, next_interval_end: int):
        """Checks if we need to zoom out to fit the next interval."""
        screen_end = self.to_screen_x(next_interval_end)
        
        # If the new interval would fall off the screen
        if screen_end >= self.view_width:
            # ONE STEP ZOOM ONLY - Allows animation of the zoom process
            self.current_scale *= 5.0
            return True # Zoom happened
        return False
```

![Console Visualisation]({{'/assets/media/2025-d05-vis.gif' | relative_url }})
