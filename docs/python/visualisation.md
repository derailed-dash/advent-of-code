---
title: Visualisation in Python
description: Comprehensive guide to data and algorithmic visualisation in Python for Advent of Code, covering Matplotlib, 3D animations, Rich terminal rendering, and Pillow GIFs.
redirect_from: /python/matplotlib
main_img:
  name: Visualisation in Python
  link: /assets/images/python-vis-collections.png
tags: 
  - name: Matplotlib
    link: https://matplotlib.org/
  - name: Rich
    link: https://github.com/Textualize/rich
  - name: Pillow & aoc_common.vis
    link: /python/images
  - name: Plotly (Interactive 3D)
    link: https://plotly.com/python/
  - name: Seaborn
    link: https://seaborn.pydata.org/
  - name: Graphviz
    link: https://graphviz.readthedocs.io/
  - name: NumPy
    link: /python/numpy
---
## Page Contents

- [Overview & The AoC Visualisation Playbook](#overview--the-aoc-visualisation-playbook)
- [Installing](#installing)
- [Basic Usage](#basic-usage)
  - [Getting Axes](#getting-axes)
  - [Showing the Visualisation](#showing-the-visualisation)
  - [Grid Lines and Axis Limits](#grid-lines-and-axis-limits)
  - [Saving the Visualisation to a File](#saving-the-visualisation-to-a-file)
- [Examples](#examples)
  - [Basic Line Plot](#basic-line-plot)
  - [Line Plots with Equations](#line-plots-with-equations)
  - [Argand Diagram](#argand-diagram)
  - [Scatter Plot: No Lines](#scatter-plot-no-lines)
  - [Inverted and With Hidden Axes: Rendering Characters!](#inverted-and-with-hidden-axes-rendering-characters)
  - [Rendering Cubes using Matplotlib and NumPy](#rendering-cubes-using-matplotlib-and-numpy)
  - [Rendering 3D Conway Cubes — Vectorised 3D Scatter vs Plotly](#rendering-3d-conway-cubes--vectorised-3d-scatter-vs-plotly)
  - [2D Hexagons Animation (Legacy Per-Frame PNGs)](#2d-hexagons-animation-legacy-per-frame-pngs)
  - [2D Migration Animation](#2d-migration-animation)
  - [Rendering an Animated Snake with Scatter](#rendering-an-animated-snake-with-scatter)
  - [Visualising a Path Through a Maze](#visualising-a-path-through-a-maze)
  - [Another Grid Visualisation](#another-grid-visualisation)
  - [Plotting Trajectories](#plotting-trajectories)
  - [Plotting 3D Beacons](#plotting-3d-beacons)
  - [Plotting a 2D grid from NumPy, with Legend](#plotting-a-2d-grid-from-numpy-with-legend)
  - [Plotting and Filling a Polygon](#plotting-and-filling-a-polygon)
  - [Plotting a Perimeter and Marking Contained Points](#plotting-a-perimeter-and-marking-contained-points)
  - [Creating Squares Around Points (Legacy Loop vs PatchCollection)](#creating-squares-around-points-legacy-loop-vs-patchcollection)
- [Animating with Matplotlib (`FuncAnimation`)](#animating-with-matplotlib-funcanimation)
- [Going Beyond Matplotlib](#going-beyond-matplotlib)
  - [Console & TUI Visualisation with Rich](#console--tui-visualisation-with-rich)
  - [Generating GIFs, Animated WebP & MP4 with `aoc_common.vis.FrameRecorder`](#generating-gifs-animated-webp--mp4-with-aoc_commonvisframerecorder)
  - [Complex 3D Animations](#complex-3d-animations)
- [Seaborn](#seaborn)

## Overview & The AoC Visualisation Playbook

> **Looking for Pillow image resizing, alpha masks, `ImageDraw`, or Pillow ↔ NumPy conversions?** Head over to [Working with Images](/python/images) — this page is the single home for **plotting and animating AoC puzzles**.

Visualisation is a superpower. Whether you're debugging a tricky 2D grid or showing off a solution on Reddit, a good chart or animation is worth a thousand `print()` statements.

Because this page has grown over several years of Advent of Code, you'll see both **modern recommended patterns** and **historical 2020–2023 snippets** below (clearly flagged where a newer, faster alternative exists). Use this playbook to pick the right tool before writing any code:

| AoC Puzzle Archetype | Recommended Tool | Pros / Cons | Best Output Format | What Good Looks Like (Repo Examples) |
| :--- | :--- | :--- | :--- | :--- |
| **2D discrete grids & cellular automata** | NumPy LUT + [`aoc_common.vis`](#generating-gifs-animated-webp--mp4-with-aoc_commonvisframerecorder) (`grid_to_image`, `FrameRecorder`) | 50–100× faster than `putdata()` / Matplotlib loops; pixel-sharp `NEAREST` scaling; no axes/legends | Animated **WebP** or palette-capped **GIF** (`<= 100 KB`) | [BFS Flood-Fill Demo below](#generating-gifs-animated-webp--mp4-with-aoc_commonvisframerecorder), [2026 Day 3](/2026/3) |
| **2D paths, polygons & geometry** | **Matplotlib** (`imshow`, `fill`, `LineCollection`, `PatchCollection`) | Crisp axes, legends, annotations; single vectorised draw call for thousands of shapes | **PNG** (`<= 800px`) or `FuncAnimation` | [2026 Day 3 Rotated Square](/2026/3), [2023 Day 18](/2023/) |
| **3D point clouds, voxels & circuits** | **Plotly** (`Scatter3d` / `Mesh3d`) for debugging; Matplotlib `FuncAnimation` for embedded videos | Plotly orbits smoothly in browser/Jupyter; `mplot3d` is slow to rotate interactively | Interactive **HTML** (local) / **H.264 MP4** (docs) | [2022 Day 18](/2022/18), [2025 Day 8](/2025/8) |
| **Graphs, BFS trees & logic circuits** | **Graphviz** (`dot`) for DAGs/circuits; **NetworkX** for graph analysis; **Pillow** for educational cards | Graphviz produces clean hierarchical circuit layouts where `spring_layout` tangles | **SVG** / **PNG** / lightweight **GIF** | [NetworkX Guide](/python/networkx), [2026 Day 5](/2026/5) |
| **1D tapes, intervals & live debugging** | **Rich** (`rich.live.Live`, `Console.save_svg`) or **Pillow `ImageDraw`** | Zero-setup terminal TUI while solving; crisp SVG export for docs | Terminal / **SVG** / lightweight **GIF** | [2025 Day 5](/2025/5), [2026 Day 4](/2026/4) |
| **ASCII art / OCR output** | **`ac.render_points()`** (terminal) or 3-line `ax.imshow` | Zero dependencies in terminal; instant readability | Plain text / Rich | [Reusable Code](/python/reusable_code) |
| **Interactive frame scrubbing** | **`ipywidgets` (`@interact`)** in JupyterLab | One decorator turns any static plot into an interactive step slider | Live notebook UI | [Jupyter Notebooks](/python/jupyter-notebooks) |

> **Runnable Reference Starter Kit:** Want copy-pasteable, CI-verified templates for all five core patterns (terminal `render_points`, static `grid_to_image` PNG, `add_grid` WebP animation, reused-artist Matplotlib scatter WebP, and `imshow` terrain + path overlay)? Run [`src/aoc_common/vis_examples.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/aoc_common/vis_examples.py){:target="_blank"} directly:
>
> ```bash
> uv run python -m aoc_common.vis_examples --out /tmp/aoc_vis_demo
> ```

## Installing

```bash
# Core visualisation stack (already in pyproject.toml):
uv add matplotlib numpy pillow rich graphviz

# Optional extras for interactive 3D and statistical charts:
uv add plotly seaborn
```

## Basic Usage

- Many of the basic capabilities you'll need are exposed through the `pyplot`. So the first thing you'll want to do is import `pyplot`.
- Visualisations are created on `figures`, which in turn contain one or more `axes`; i.e. an individual plot area.

### Getting Axes

Here are a few ways to obtain axes for plotting on:

```python
from matplotlib import pyplot as plt

fig, axes = plt.subplots()

# or with 'get current axes'
axes = plt.gca()

# to set all axes to use equal aspects, rather than auto...
axes.set_aspect('equal', adjustable='box')
```

### Showing the Visualisation

```python
# To show interactively, i.e. pausing code execution until the window is closed
plt.show()
```

### Grid Lines and Axis Limits

```python
# add grid lines
axes.grid(True)

# set the limits for each axis
axes.set_xlim(-4, 4)
axes.set_ylim(-4, 4)
axes.set_xlabel("real")
axes.set_ylabel("imag")

plt.show()
```

The output looks like this:

<img src="{{'/assets/images/matplotlib_axes.png' | relative_url }}" alt="Axes" style="width:480px;" />

Of course, there's no data yet.

### Saving the Visualisation to a File

Instead of rendering the visualisation interactively, we can instead save it. This is easy to do.  Instead of using `plt.show()`, we use `plt.savefig()` and pass in the file we want to save to.

```python
# Save visualisation to a file
plt.savefig("myfile.jpg")

# With a transparent background
plt.savefig("myfile.jpg", transparent=True)
```

Maybe we want to save to a particular folder, and create that folder if it doesn't already exit:

```python
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent            # working directory
OUTPUT_DIR = Path(SCRIPT_DIR, "output/")      # where we want to put our new file
OUTPUT_FILE = Path(OUTPUT_DIR, "my_vis.png")  # the name of our new file

if not Path.exists(OUTPUT_DIR):               # Create folder if it doesn't exist
    Path.mkdir(OUTPUT_DIR)
plt.savefig(OUTPUT_FILE)
```

## Examples

The next few examples will start with this:

```python
from matplotlib import pyplot as plt

fig, axes = plt.subplots()

# add grid lines
axes.grid(True)
axes.set_xlabel("x")
axes.set_ylabel("y")
```

### Basic Line Plot 

```python
# create list of points
points = [ (1, 4), (2, 3), (4, 4), (0, 5) ]

# Unpack our x, y vals
all_x, all_y = zip(*points)

# Create out axes
fig, axes = plt.subplots()

# add lines at x=0, y=0 and labels
plt.axhline(0, color='black')
plt.axvline(0, color='black')
axes.set_xlim(0, max(all_x)+1)
axes.set_ylim(0, max(all_y)+1)
axes.set_xlabel("x")
axes.set_ylabel("y")

# add grid lines
axes.grid(True)

plt.plot(all_x, all_y)
plt.show()
```

Output:

<img src="{{'/assets/images/matplotlib_basic_line.png' | relative_url }}" alt="Line Plot" style="width:480px;" />

### Line Plots with Equations

```python
x = np.linspace(0, 2, 100) # Generate a numpy array of data to plot

fig, ax = plt.subplots()  # Create a figure and an axes
ax.plot(x, x, label='linear')  # Plot some data on the axes
ax.plot(x, x**2, label='quadratic')  # Plot more data on the axes...
ax.plot(x, x**3, label='cubic')  # ... and some more.
ax.set_xlabel('x label')  # Add an x-label to the axes.
ax.set_ylabel('y label')  # Add a y-label to the axes.
ax.set_title("Simple Plot")  # Add a title to the axes.
ax.legend()  # Add a legend.

plt.show()
```

Output:

<img src="{{'/assets/images/matplotlib_line.png' | relative_url }}" alt="Line Plot from Equations" style="width:480px;" />

### Argand Diagram

```python
def cw_rotate(z: complex, degrees: float) -> complex:
    """ Returns a new point, after rotating the supplied point about the origin, clockwise.

    Args:
        z (complex): Point to rotate
        degrees (float): Degrees to rotate, CW

    Returns:
        complex: A new points
    """
    # Note that complex number phase is expressed as a CCW angle to the real axis.
    # Thus, to rotate CW, we have to always take the supplied angle from 360.
    return z * 1j**((360-degrees)/90)

points: list[complex] = [] # store our points

POINT = 3+2j # starting point
print(POINT)
points.append(POINT)

for cw_angle in (90, 180, 270):
    rotated_point = cw_rotate(POINT, cw_angle)
    points.append(rotated_point)

fig, axes = plt.subplots()  # Create out axes
axes.set_aspect('equal') # set x and y to equal aspect
axes.grid(True) # add grid lines

# add lines at x=0, y=0
plt.axhline(0, color='black')
plt.axvline(0, color='black')

# set the limits and labels for each axis
all_x = [num.real for num in points]
all_y = [num.imag for num in points]
axes.set_xlim(min(all_x), max(all_x))
axes.set_ylim(min(all_y), max(all_y))
axes.set_xlabel("real")
axes.set_ylabel("imag")

colours = ['blue', 'orange', 'green', 'red']

# Iterate over each point and plot
for i, point in enumerate(points):
    # For this point, plot from origin to the point
    plt.plot([0, point.real], [0, point.imag], '-', marker='o', color=colours[i])
    
    # Add an annotation to the point.  We can do this one of two ways...
    # plt.text(point.real, point.imag, str(point))
    plt.annotate(str(point), (point.real, point.imag), color=colours[i])
    
plt.show()
```

Output:

<img src="{{'/assets/images/matplotlib_argand.png' | relative_url }}" alt="Argand Plot" style="width:480px;" />

### Scatter Plot: No Lines

We can amend one line above and use the format string parameter to remove the lines, as follows:

```python
plt.plot([0, point.real], [0, point.imag], 'o', color=colours[i])
```

<img src="{{'/assets/images/matplotlib_argand_scatter.png' | relative_url }}" alt="Argand Plot" style="width:480px;" />

### Inverted and With Hidden Axes: Rendering Characters!

Imagine we have a number of (x,y) coordinates defined in a set of `point` objects called `dots`.  We can render them in a cool way, like this:

```python
""" Render these coordinates as a scatter plot """
all_x = [point.x for point in dots]
all_y = [point.y for point in dots]

axes = plt.gca()
axes.set_aspect('equal')
plt.axis("off") # hide the border around the plot axes
axes.set_xlim(min(all_x)-1, max(all_x)+1)
axes.set_ylim(min(all_y)-1, max(all_y)+1)
axes.invert_yaxis()

axes.scatter(all_x, all_y, marker="o", s=50)
plt.show()
```

Output:

<img src="{{'/assets/images/matplotlib_render_dots.png' | relative_url }}" alt="Render Dots" style="width:480px;" />

> **Faster modern alternative (zero Matplotlib):** For AoC OCR puzzles where you just need to read letters off a sparse set of `Point`s, [`aoc_common.render_points()`](/python/reusable_code) prints them straight to the terminal in a single line:
>
> ```python
> import aoc_common.aoc_commons as ac
>
> print(ac.render_points(dots, fill_char="#", empty_char=" "))
> ```
>
> Output (re-run on the same 2021 Day 13 data in ~2 ms):
>
> ```text
>  ##  #  # ###  ###  ###   ##  #  # ####
> #  # #  # #  # #  # #  # #  # #  #    #
> #  # #### #  # #  # #  # #  # #  #   # 
> #### #  # ###  ###  ###  #### #  #  #  
> #  # #  # #    # #  #    #  # #  # #   
> #  # #  # #    #  # #    #  #  ##  ####
> ```

### Rendering Cubes Using Matplotlib and NumPy

Here's an example that renders 3D cubes based on a `set` of 3D coordinates:

```python
    def vis(self):
        """ Render a visualisation of our droplet """

        axes = [self._max_x+1, self._max_y+1, self._max_z+1]  # set bounds
        grid = np.zeros(axes, dtype=np.int8)   # Initialise 3d grid to empty
        for point in self.filled_cubes:  # set our array to filled for all filled cubes
            grid[point.x, point.y, point.z] = 1
        
        facecolors = np.where(grid==1, 'red', 'black')
        
        # Plot figure
        fig = plt.figure()
        ax = fig.add_subplot(111, projection='3d')
        ax.voxels(grid, facecolors=facecolors, edgecolors="grey", alpha=0.3)
        ax.set_aspect('equal')
        plt.axis("off")
        plt.show()
```

The code above is taken from my [2022 Day 18](/2022/18) solution.  The rendered image looks like this:

![Droplet](/assets/images/lava_droplet.png)

### Rendering 3D Conway Cubes — Vectorised 3D Scatter vs Plotly

Taken from [2020 Day 17: Conway Cubes](https://github.com/derailed-dash/Advent-of-Code/tree/master/src/AoC_2020/d17_conway_cubes_cell_knows_neighbours).

> **Performance fix:** My original 2020 code called `axes.scatter3D(*index, ...)` inside a Python `np.ndenumerate(xyz)` loop — issuing one draw call per voxel! Passing all active coordinates in a single vectorised `axes.scatter3D(*np.nonzero(xyz))` call is dramatically faster and cleaner:

```python
def show_grid(xyz: np.ndarray) -> None:
    """Plot active and inactive 3D Conway cubes in two vectorised scatter calls."""
    fig, ax = plt.subplots(subplot_kw={"projection": "3d"})

    active_x, active_y, active_z = np.nonzero(xyz == 1)
    inactive_x, inactive_y, inactive_z = np.nonzero(xyz == 0)

    ax.scatter(active_x, active_y, active_z, c="blue", marker="s", s=200, alpha=0.7, label="Active")
    ax.scatter(inactive_x, inactive_y, inactive_z, c="yellow", marker="s", s=80, alpha=0.2, label="Inactive")

    ax.set(xlabel="x", ylabel="y", zlabel="z", title="Conway 3D Cells")
    ax.legend()
    plt.show()
```

<img src="{{'/assets/images/conway_3d.png' | relative_url }}" alt="Conway 3D" style="width:480px;" />

#### Why Plotly Beats `mplot3d` for Interactive 3D AoC Puzzles

Matplotlib's `mplot3d` is fine for static screenshots, but it is sluggish and awkward to orbit interactively when you're trying to inspect 3D beacons (2021 Day 19), falling bricks (2023 Day 22), or 3D circuits (2025 Day 8). For interactive 3D exploration in JupyterLab or a browser, **[Plotly](https://plotly.com/python/){:target="_blank"}** (`uv add plotly`) gives you smooth WebGL pan, zoom, hover tooltips, and orbit in five lines:

```python
import plotly.graph_objects as go

fig = go.Figure(
    data=go.Scatter3d(
        x=active_x,
        y=active_y,
        z=active_z,
        mode="markers",
        marker={"size": 6, "color": active_z, "colorscale": "Viridis", "opacity": 0.85},
    )
)
fig.update_layout(title="Interactive 3D AoC Point Cloud", scene_aspectmode="data")
fig.show()  # Opens interactive WebGL 3D view (or fig.write_html("cloud.html"))
```

### 2D Hexagons Animation (Legacy Per-Frame PNGs)

> **Legacy approach (not recommended for new code):** This 2020 example creates a brand-new `plt.subplots()` figure and saves a temporary PNG file to disk on every single frame. For new animations, either reuse artists with `FuncAnimation(..., blit=True)` or capture in-memory frames with [`aoc_common.vis.FrameRecorder`](#generating-gifs-animated-webp--mp4-with-aoc_commonvisframerecorder).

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

### 2D Migration Animation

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

### Rendering an Animated Snake with Scatter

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

### Visualising a Path Through a Maze

Taken from [2021 Day 15: Risk Maze](/2021/15):

```python
def visualise_path(grid: Grid, path: list[tuple[Point, int]]):
    """ Render this paper and its dots as a scatter plot """
    all_x = [point.x for point in grid.all_points()]
    all_y = [point.y for point in grid.all_points()]
    labels = [grid.value_at_point(point) for point in grid.all_points()]
    path_points = [Point(0,0)] + [path_item[0] for path_item in path]
    
    axes = plt.gca()
    axes.set_aspect('equal')
    plt.axis("off") # hide the border around the plot axes
    axes.set_xlim(min(all_x)-1, max(all_x)+1)
    axes.set_ylim(min(all_y)-1, max(all_y)+1)
    axes.invert_yaxis()
    
    for point, label in zip(grid.all_points(), labels):
        if point in path_points:
            plt.text(point.x, point.y, s=str(label), color="r")
        else:
            plt.text(point.x, point.y, s=str(label), color="b")
        
    plt.show()
```

![Chiton Maze Path]({{"/assets/images/chiton_maze_path.png" | relative_url }}){:style="width:300px"}

### Another Grid Visualisation

Taken from [2022 Day 12: Hill Climbing](/2022/12):

```python
def render_as_plt(grid, path):
    """ Render the display as a scatter plot """  
    x_vals = [point.x for point in grid.all_points()]
    y_vals = [point.y for point in grid.all_points()]
    
    path_x = [point.x for point in path]
    path_y = [point.y for point in path]
    
    axes = plt.gca()
    axes.set_aspect('equal')
    axes.set_xlim(min(x_vals)-1, max(x_vals)+1)
    axes.set_ylim(min(y_vals)-1, max(y_vals)+1)
    axes.invert_yaxis()
    
    axes.scatter(x_vals, y_vals, marker="o", s=5, color="black")
    axes.scatter(path_x, path_y, marker="o", s=5, color="red")
    plt.show()    
```

![Hill Climbing]({{"/assets/images/hill_climbing.png" | relative_url }}){:style="width:420px"}

> **Modern alternative (`imshow` + path overlay):** Plotting every grid cell as a black scatter dot throws away the elevation data. Rendering the 2D height array with `ax.imshow(heights, cmap="terrain")` and overlaying the shortest path with `ax.plot(path_x, path_y, color="red", linewidth=2)` is both faster and far more informative:
>
> ```python
> fig, ax = plt.subplots(figsize=(9, 3.2))
> im = ax.imshow(heights, cmap="terrain", origin="upper")
> ax.plot([p.x for p in path], [p.y for p in path], color="crimson", linewidth=2.2, label="Shortest path")
> ax.set_axis_off()
> fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02, label="Elevation (a=0 .. z=25)")
> plt.show()
> ```
>
> Output (re-run on the real 2022 Day 12 input — notice how the spiral ascent up the peak becomes immediately obvious):
>
> ![Modern Hill Climbing Terrain & Shortest Path](/assets/images/python-vis-hill-climbing-modern.png){:style="width:680px"}

### Plotting Trajectories

Taken from [2021 Day 17: Probe Trajectories](/2021/17):

```python
def plot_trajectory(trajectory: list[Point], target: Rect, outputfile=None):
    """ Render this trajectory as a plot, and optionally save it """
    axes = plt.gca()
    
    # Add axis lines at x=0 and y=0
    plt.axhline(0, color='green')
    plt.axvline(0, color='green') 
    axes.grid(True) # grid lines on
    
    # Set up titles
    axes.set_title("Trajectory")
    axes.set_xlabel("Horizontal")
    axes.set_ylabel("Height")
    
    axes.fill(*target.as_polygon(), 'cyan')  # add the target area
    plt.annotate("TARGET", (target.left_x, target.top_y), 
                 xytext=(target.left_x + ((target.right_x - target.left_x)/2)-2, 
                        (target.top_y - (target.top_y-target.bottom_y)/2)-1), 
                 color="blue", weight='bold') 
    
    # Plot the trajectory points
    all_x = [point.x for point in trajectory]
    all_y = [point.y for point in trajectory]
    plt.plot(all_x, all_y, marker="o", markerfacecolor="red", markersize=4, color='black')
    
    x, y = trajectory[1].x, trajectory[1].y
    plt.annotate(f"Vel {x},{y}", (x,y), xytext=(x-3, y+2))  # label first point
    x, y = [(point.x, point.y) for point in trajectory if point.y == max(point.y for point in trajectory)][0]
    plt.annotate(f"({x},{y})", (x,y), xytext=(x+1, y-1))  # label highest point    
        
    if outputfile:
        dir_path = Path(outputfile).parent
        if not Path.exists(dir_path):
            Path.mkdir(dir_path)
        plt.savefig(outputfile)
        logger.info("Plot saved to %s", outputfile)        
    else:
        plt.show()
```

![Trajectories]({{"/assets/images/trajectory.png" | relative_url }}){:style="width:400px"}

### Plotting 3D Beacons

Taken from [2021 Day 19: Beacons and Scanners](/2021/19):

```python
def plot(scanner_locations: dict[int, Vector], beacon_locations: set[Vector], outputfile=None):
    _ = plt.figure(111)
    axes = plt.axes(projection="3d")
    axes.set_xlabel("x")
    axes.set_ylabel("y")
    axes.set_zlabel("z")

    axes.grid(True) # grid lines on
    
    x,y,z = zip(*scanner_locations.values())    # scanner locations
    axes.scatter3D(x, y, z, marker="o", color='r', s=40, label="Sensor")
    offset=50
    for x, y, z, scanner in zip(x, y, z, scanner_locations.keys()): # add scanner numbers
        axes.text3D(x+offset, y+offset, z+offset, s=scanner, color="red", fontweight="bold")
    
    x,y,z = zip(*beacon_locations)
    axes.scatter3D(x, y, z, marker=".", c='blue', label="Probe", s=10)
    
    x_line = [min(x), max(x)]
    y_line = [0, 0]
    z_line = [0, 0]
    plt.plot(x_line, y_line, z_line, color="black", linewidth=1)
    
    x_line = [0, 0]
    y_line = [min(y), max(y)]
    z_line = [0, 0]
    plt.plot(x_line, y_line, z_line, color="black", linewidth=1)
    
    x_line = [0, 0]
    y_line = [0, 0]
    z_line = [min(z), max(z)]
    plt.plot(x_line, y_line, z_line, color="black", linewidth=1)
    
    axes.legend()
    plt.title("Scanner and Beacon Locations", fontweight="bold")

    if outputfile:
        dir_path = Path(outputfile).parent
        if not Path.exists(dir_path):
            Path.mkdir(dir_path)
        plt.savefig(outputfile)
        logger.info("Plot saved to %s", outputfile)        
    else:
        plt.show()
```

![Plot of Scanners and Beacons]({{"/assets/images/scanners-and-beacons.png" | relative_url }}){:style="width:700px"}

#### Modern Interactive Alternative (Plotly 3D)

For 3D beacon clouds where you actually want to orbit, zoom, and hover over individual scanner IDs without fighting `mplot3d`:

```python
import plotly.graph_objects as go

sx, sy, sz = zip(*scanner_locations.values(), strict=True)
bx, by, bz = zip(*beacon_locations, strict=True)

fig = go.Figure(
    data=[
        go.Scatter3d(x=bx, y=by, z=bz, mode="markers", name="Beacons", marker={"size": 3, "color": "dodgerblue"}),
        go.Scatter3d(
            x=sx, y=sy, z=sz, mode="markers+text", name="Scanners",
            text=[f"S{k}" for k in scanner_locations],
            marker={"size": 6, "color": "crimson"},
        ),
    ]
)
fig.update_layout(title="Interactive 3D Scanners & Beacons", scene_aspectmode="data")
fig.show()
```

### Plotting a 2D grid from NumPy, with Legend

Sometimes it can be more effective to convert a 2D array into NumPy format before plotting. E.g.

Taken from [2023 Day 21: Finding Paths](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2023/Dazbo's_Advent_of_Code_2023.ipynb){:target="_blank"}:

```python
def plot(grid, start, visited: set):
    # Map the characters to numbers: S -> 0, # -> 1, . -> 2, O -> 3
    char_to_num = {'S': 0, '#': 1, '.': 2, 'O': 3}
    cmap = mcolors.ListedColormap(['black', 'red', 'blue', 'yellow'])
    numeric_grid = [[char_to_num[char] for char in row] for row in grid]
        
    # Convert to a NumPy array for better handling by Matplotlib
    numeric_grid = np.array(numeric_grid)

    for (ci,ri) in visited: # update visited
        numeric_grid[ri][ci] = 3
    numeric_grid[start[1],start[0]] = 0 # update start
    
    # Create custom patches for the legend
    labels = ['Start', 'Rock', 'Plot', 'Reachable']
    colors = ['black', 'red', 'blue', 'yellow']
    patches = [mpatches.Patch(color=colors[i], label=labels[i]) for i in range(len(colors))]

    plt.imshow(numeric_grid, cmap=cmap, vmin=0, vmax=3)
    plt.legend(handles=patches, bbox_to_anchor=(1.05, 1), loc=2, borderaxespad=0.)
    plt.show()
```

![2023 Day 21 Part 1 Sample](/assets/images/2023d21_pt1_sample_plot.png)

### Plotting and Filling a Polygon

Taken from [2023 Day 18: Filling the Lava Lagoon](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2023/Dazbo's_Advent_of_Code_2023.ipynb){:target="_blank"}:

```python
def plot_path(perimeter: list[tuple[int, int]]) -> None:
    # Extract x and y values from the perimeter
    perimeter_x_values = [point[0] for point in perimeter]
    perimeter_y_values = [point[1] for point in perimeter]
    
    # Plot the perimeter as a line
    plt.plot(perimeter_x_values, perimeter_y_values, 
             marker=MarkerStyle('o'), linestyle='-', color="blue", label="Perimeter")

    # Fill the inside of the perimeter
    plt.fill(perimeter_x_values, perimeter_y_values, color="red", alpha=0.8)  # Adjust alpha for transparency

    plt.title('Path Plot')
    plt.xlabel('X-axis')
    plt.ylabel('Y-axis')
    plt.gca().invert_yaxis()  # Invert the y-axis
    plt.gca().set_aspect('equal', adjustable='box')  # Set equal scale 
    plt.grid(True)
    plt.show()
```

![Dig plan - Part 2](/assets/images/lava_lagoon_real_pt2.png)

### Plotting a Perimeter and Marking Contained Points

Taken from [2023 Day 18: Filling the Lava Lagoon](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2023/Dazbo's_Advent_of_Code_2023.ipynb){:target="_blank"}:

```python
def plot_path(path: list[tuple[int, int]], inside: set[tuple[int, int]] | None = None) -> None:
    inside = inside or set()
    # Extract x and y values from the path
    loop_x_values = [point[0] for point in path]
    loop_y_values = [point[1] for point in path]
    
    # Extract x and y values from the inside set
    inside_x_values = [point[0] for point in inside]
    inside_y_values = [point[1] for point in inside]

    # Plot the line and scatter graphs
    plt.plot(loop_x_values, loop_y_values, 
             marker=MarkerStyle('o'), linestyle='-', color="blue", label="Loop")
        
    plt.scatter(inside_x_values, inside_y_values, 
                marker=MarkerStyle('x'), color="red", label="Inside")
    
    plt.title('Path Plot')
    plt.xlabel('X-axis')
    plt.ylabel('Y-axis')
    plt.gca().invert_yaxis()  # Invert the y-axis
    plt.gca().set_aspect('equal', adjustable='box') # set equal scale 
    plt.grid(True)
    plt.show()
```

![Sample data lava lagoon](/assets/images/lava_lagoon_sample.png)

### Creating Squares Around Points (Legacy Loop vs `PatchCollection`)

> **Legacy approach vs modern vectorised Matplotlib:** In my 2023 Day 18 snippet below, I called `ax.add_patch(Rectangle(...))` inside a Python loop for every cell. On large grids (thousands of cells), batching all rectangles into a single `PatchCollection` and all path segments into a `LineCollection` renders orders of magnitude faster:

```python
from matplotlib.collections import LineCollection, PatchCollection
from matplotlib.patches import Rectangle

fig, ax = plt.subplots(figsize=(6.4, 3.4), dpi=120)

patches = [Rectangle((x - 0.45, y - 0.45), 0.9, 0.9) for x, y in points]
ax.add_collection(PatchCollection(patches, facecolor="#3B82F6", edgecolor="#1E3A8A", alpha=0.8))

segments = [path[i : i + 2] for i in range(len(path) - 1)]
ax.add_collection(LineCollection(segments, colors="#EA580C", linewidths=3.0, zorder=5))

ax.set_aspect("equal")
ax.invert_yaxis()
ax.grid(True, linestyle="--", alpha=0.35)
```

![Vectorised PatchCollection and LineCollection rendered in a single draw call](/assets/images/python-vis-collections.png)

For comparison, here is the original loop-based version from [2023 Day 18: Filling the Lava Lagoon](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2023/Dazbo's_Advent_of_Code_2023.ipynb){:target="_blank"}:

```python
def plot_path(path: list[tuple[int, int]], inside: set[tuple[int, int]] | None = None) -> None:
    inside = inside or set()
    fig, ax = plt.subplots()

    # Function to add a 1x1 square with the point at its centre
    def add_square(x: int, y: int, colour: str, fill: bool = False) -> None:
        square = Rectangle((x - 0.5, y - 0.5), 1, 1, fill=fill, edgecolor=colour, facecolor=colour)
        ax.add_patch(square)

    # Plot each point in the path as a square
    for point in path:
        add_square(point[0], point[1], 'blue')

    # Plot each point in the inside set as a square
    for point in inside:
        add_square(point[0], point[1], 'red', fill=True)

    # Extract x and y values for vertices
    path_x_values = [point[0] for point in path]
    path_y_values = [point[1] for point in path]
    inside_x_values = [point[0] for point in inside]
    inside_y_values = [point[1] for point in inside]
    
    # Plot the actual vertex points
    ax.scatter(path_x_values, path_y_values, color="blue", zorder=5)
    ax.scatter(inside_x_values, inside_y_values, color="blue", zorder=5)
    
    # Set limits for x and y axis
    all_x_values = [point[0] for point in path] + [point[0] for point in inside]
    all_y_values = [point[1] for point in path] + [point[1] for point in inside]

    ax.set_xlim(min(all_x_values) - 1, max(all_x_values) + 1)
    ax.set_ylim(min(all_y_values) - 1, max(all_y_values) + 1)

    plt.title('Path Plot')
    plt.xlabel('X-axis')
    plt.ylabel('Y-axis')
    plt.gca().invert_yaxis()
    plt.gca().set_aspect('equal', adjustable='box')
    plt.grid(True)
    plt.show()
```

![Dig plan](/assets/images/lava_lagoon_1-by-1_squares.png)

## Animating with Matplotlib (`FuncAnimation`)

When you need Matplotlib axes, legends, or vector markers in an animation, `FuncAnimation(..., blit=True)` is far faster than clearing and redrawing axes every frame — provided you avoid two classic traps:
1. **Don't leak figures:** Create the figure once inside `create_animation()` (not in `__init__` *and* again in `create_animation()`), and always call `plt.close(fig)` afterwards.
2. **Update incrementally (`O(1)` per frame):** Append the new frame's point to a per-direction buffer instead of re-slicing `self._visited[:n + 1]` from scratch on every frame (`O(N^2)`).

Adapted from [2024 Day 6: Guard Gallivant](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/AoC_2024/Dazbo's_Advent_of_Code_2024.ipynb){:target="_blank"}:


My `VisGuardMap` extends `GuardMap`. It animates the path of a guard moving through a grid.

- `create_animation()` sets up the animation using matplotlib's `FuncAnimation`. 
- It initialises a plot showing obstacles and creates empty scatter plots for each movement direction.
- The key is `animate_step`, called for each frame. It iterates through the `_visited` list, which stores visited grid points and their associated directions up to the current frame (`n`).
- For each direction, it updates the corresponding scatter plot with the coordinates of newly visited points.
- FuncAnimation then compiles these frames into an animation, saved as a video file.

This approach is efficient since we don't recreate the axes with each frame.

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
# Implementing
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

## Going Beyond Matplotlib

Sometimes Matplotlib isn't the right tool for the job. Maybe you want a zero-setup **live terminal UI (TUI)** while debugging, a crisp **animated WebP** for your walkthrough, or an interactive **3D WebGL** view.

### Console & TUI Visualisation with Rich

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

### Generating GIFs, Animated WebP & MP4 with `aoc_common.vis.FrameRecorder`

In earlier 2022–2025 scripts, I wrote ad-hoc `self._animator.add_frame(BytesIO)` wrappers around `plt.savefig()`. That pattern is now replaced by [`aoc_common.vis.FrameRecorder`](/python/reusable_code#visualisation--animation-aoc_commonvis), which either renders 2D grids directly with `add_grid()` (accepting CSS3 colour names, `#RRGGBB` hex strings, or RGB tuples) or captures Matplotlib figures straight from `buffer_rgba()` with `add_figure()`.

#### Choosing an Animation Format: GIF vs WebP vs MP4

Huge multi-megabyte GIFs bloat Git repositories and slow down web pages (some of my early 2021–2025 GIFs hit 6–85 MB!). Choose your export format based on length and colour depth:

| Format | Best For | Pros | Cons | How to Export |
| :--- | :--- | :--- | :--- | :--- |
| **Animated WebP** | Almost all web/blog grid & diagram animations | Full 24-bit colour, typically **5–10× smaller than GIF**, native browser support, zero `ffmpeg` needed | Slightly older desktop viewers may not animate it | `recorder.save_webp("out.webp", fps=10, quality=80)` |
| **Optimised GIF** | Short, low-colour diagrams (≤ 60 frames, ≤ 64 colours) or Discord/chat embeds | Universal compatibility everywhere | 256-colour palette cap; balloons rapidly on smooth gradients or > 100 frames | `recorder.save_gif("out.gif", fps=10, colors=64, max_width=800)` |
| **H.264 MP4** | Long simulations (> 100 frames), smooth Matplotlib gradients, or 3D orbits | Scrubbing playback controls, tiny file size for long videos, 30–60 fps | Requires `<video>` tag in Markdown and `ffmpeg` installed | `recorder.save_mp4("out.mp4", fps=24)` or `FuncAnimation.save(..., writer="ffmpeg")` |

> **Embedding animated WebP in Markdown:** Animated WebP renders natively using standard Markdown image syntax — `![My animation](/assets/images/python-vis-floodfill.webp)` — just like a GIF! Jekyll turns it into a plain `<img>` tag, and every modern browser (Chrome, Edge, Firefox, Safari) plays it automatically with no `<video>` tag or JavaScript required.

#### Example 1: 2D BFS Flood-Fill Grid Animation (No Matplotlib Needed)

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

#### Example 2: Capturing Matplotlib Figures into `FrameRecorder`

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

### Complex 3D Animations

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

## Seaborn

[Seaborn](https://seaborn.pydata.org/){:target="_blank"} (`uv add seaborn`) sits on top of Matplotlib and gives you attractive statistical charts, annotated heatmaps, and colourblind-safe themes in a single call.

### When to Choose Seaborn vs Plain Matplotlib vs `aoc_common.vis`

| Need | Best Choice | Why |
| :--- | :--- | :--- |
| **Annotated numeric heatmaps** (BFS distance tables, risk grids, transition matrices) | **Seaborn** (`sns.heatmap`) | Automatic cell text annotations, contrasting label colours, and clean colourbar in one line |
| **Input distributions & anomaly spotting** (histograms, KDE curves, boxplots) | **Seaborn** (`sns.histplot`, `sns.boxplot`) | Instantly reveals bimodal inputs, outliers, or skewed cycle lengths |
| **Benchmark comparisons** (Part 1 vs Part 2, naive vs optimised timings) | **Seaborn** (`sns.barplot` + `pandas.DataFrame`) | Grouped bars, error bars, and legends with minimal boilerplate |
| **Discrete pixel grids, polygons, or frame-by-frame animations** | **`aoc_common.vis` / Matplotlib** | Seaborn adds statistical overhead with zero benefit for pixel art or custom geometry |

### Example 1: Annotated BFS Distance Heatmap & Input Distribution

```python
import matplotlib.pyplot as plt
import seaborn as sns

# Apply a clean theme and colourblind-safe palette globally
sns.set_theme(style="darkgrid", palette="colorblind")
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.8))

# 1. Annotated 2D heatmap (e.g. shortest-path distance matrix)
sns.heatmap(dist_grid, annot=True, fmt="d", cmap="viridis", cbar=True, ax=ax1)
ax1.set_title("Annotated BFS Distance Heatmap")

# 2. Input distribution with smooth KDE curve (spotting bimodal puzzle inputs)
sns.histplot(step_counts, bins=18, stat="density", kde=True, color="#EA580C", ax=ax2)
ax2.set_title("Puzzle Input Distribution (Hist + KDE)")

fig.tight_layout()
plt.show()
```

![Annotated BFS distance heatmap and KDE distribution plot](/assets/images/python-vis-seaborn-demo.png)

### Example 2: Comparing Solution Runtimes with a Pandas DataFrame

```python
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

df = pd.DataFrame(
    [
        {"Day": "Day 1", "Approach": "Naive", "ms": 48.2},
        {"Day": "Day 1", "Approach": "Optimised", "ms": 1.4},
        {"Day": "Day 4", "Approach": "Naive", "ms": 72.9},
        {"Day": "Day 4", "Approach": "Optimised", "ms": 14.1},
    ]
)

sns.set_theme(style="whitegrid", palette="colorblind")
ax = sns.barplot(data=df, x="Day", y="ms", hue="Approach")
ax.set_title("AoC Runtime Comparison (Lower Is Better)")
plt.tight_layout()
plt.show()
```
