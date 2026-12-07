---
title: Working with Images and Animations
description: Modern image manipulation, NumPy-to-Pillow pixel grids, aoc_common.vis FrameRecorder, and choosing between GIF, animated WebP, and H.264 MP4 for Advent of Code.
main_img:
  name: Working with Images
  link: /assets/images/rgb_image.gif
tags: 
  - name: Pillow
    link: https://pillow.readthedocs.io/en/stable/
  - name: NumPy
    link: /python/numpy
  - name: Visualisations and Plots
    link: /python/visualisation
  - name: Reusable Code (aoc_common.vis)
    link: /python/reusable_code
  - name: ImageIO (Niche Video I/O)
    link: https://imageio.readthedocs.io/en/stable/
---
## Page Contents

- [Overview & Choosing a Library](#overview--choosing-a-library)
- [Fast Grid Rendering and Animations with `aoc_common.vis`](#fast-grid-rendering-and-animations-with-aoc_commonvis)
- [Choosing an Animation Format: GIF vs WebP vs MP4](#choosing-an-animation-format-gif-vs-webp-vs-mp4)
- [Converting Between Pillow, NumPy, Matplotlib, and ImageIO](#converting-between-pillow-numpy-matplotlib-and-imageio)
  - [Loading and Showing with Pillow](#loading-and-showing-with-pillow)
  - [Pillow ↔ NumPy (`asarray` and `Image.fromarray`)](#pillow--numpy-asarray-and-imagefromarray)
  - [Zero-Overhead Matplotlib → Pillow (`buffer_rgba`)](#zero-overhead-matplotlib--pillow-buffer_rgba)
  - [ImageIO (Niche: Video Streams & MP4)](#imageio-niche-video-streams--mp4)
- [Historical AoC Examples (and How They Evolved)](#historical-aoc-examples-and-how-they-evolved)
  - [Heatmap (2021 Day 9 — Legacy `putdata`)](#heatmap-2021-day-9--legacy-putdata)
  - [Flashing Grid with Text Overlay (2021 Day 11)](#flashing-grid-with-text-overlay-2021-day-11)
  - [Trench Map (2021 Day 20)](#trench-map-2021-day-20)
  - [Height Map (2022 Day 8)](#height-map-2022-day-8)

## Overview & Choosing a Library

Digital images are 2D pixel grids. A grayscale image is a 2D NumPy `ndarray` of shape `(height, width)` (i.e. `(y, x)`), while a colour RGB image has shape `(height, width, 3)` (`(y, x, 3)` with `uint8` channels `0..255`).

Over several years of Advent of Code, my image workflow evolved from ad-hoc `Image.putdata()` loops and `BytesIO` PNG round-trips to a much leaner modern stack:

| Library | Best Used For | Pros | Cons / Caveats | When to Pick Over Alternatives |
| :--- | :--- | :--- | :--- | :--- |
| **Pillow** (`PIL.Image`, `ImageDraw`) | Loading/resizing/saving PNG, JPEG, GIF, WebP; stamping text, shapes, and diagrams | Lightweight, pure-Python friendly, crisp `NEAREST` upscaling, adaptive-palette GIF & animated WebP built in | Slow for per-pixel math loops; no axes or legends | Pick over **Matplotlib** for pixel grids/diagrams; pick over **ImageIO** for PNG/JPEG/GIF/WebP |
| **NumPy** (`ndarray`) | Fast vectorised pixel math, colour lookup tables (`palette[grid]`), masking, thresholding | 50–100× faster than Python pixel loops; shared memory format across Pillow, Matplotlib, and ImageIO | Pure data array — cannot save or display images by itself | Always pair with **Pillow** (`Image.fromarray`) instead of `Image.putdata()` loops |
| **`aoc_common.vis`** | Reusable `grid_to_image`, `figure_to_image`, and `FrameRecorder` | 5-line AoC grid/plot animations, automatic palette optimisation & `max_width` capping | Thin wrapper over Pillow/NumPy (MP4 still needs `ffmpeg`) | Default choice for any new AoC grid or step-by-step animation in this repo |
| **Matplotlib** (`pyplot`) | Scientific plots, coordinate axes, legends, colormaps, polygons, `LineCollection` | Publication-quality charts and vectorised geometry | Slower per frame than Pillow for raw pixel grids | Pick over **Pillow** whenever you need axes, tick labels, colourbars, or legends (see [Visualisations](/python/visualisation)) |
| **ImageIO** (`imageio.v3`) | Streaming raw NumPy frames straight to MP4 video, or reading frames from video files | Clean one-liner `iio.imwrite("out.mp4", frames, fps=24)` | Extra dependency for PNG/GIF/WebP where Pillow already excels | **Niche:** pick over **Pillow** only for MP4/video streams (or when you don't want `FuncAnimation`) |
| **OpenCV (`cv2`) / scikit-image** | Real-time computer vision, edge detection, connected-component morphology | Blazing-fast C++ vision algorithms | Heavy install; OpenCV uses BGR channel order (easy source of swapped-colour bugs) | Rarely needed in AoC — `scipy.ndimage` / NumPy + Pillow cover 99% of puzzles |

All core image packages are pre-configured in `pyproject.toml`:

```bash
uv add pillow numpy matplotlib imageio
```

## Fast Grid Rendering and Animations with `aoc_common.vis`

In older AoC scripts, I wrote repetitive loops converting grids into flat lists of RGB tuples and calling `Image.putdata()`, or bouncing Matplotlib figures through `BytesIO` into an external `Animator` helper.

Today, [`src/aoc_common/vis.py`](https://github.com/derailed-dash/Advent-of-Code/blob/master/src/aoc_common/vis.py){:target="_blank"} replaces all of that boilerplate with three focused tools:

- **`vis.grid_to_image(grid, palette, *, scale=1)`**: Maps any 2D NumPy integer array, `ac.Grid`, or `list[str]` directly into a `(H, W, 3)` `uint8` array and upscales with `Image.Resampling.NEAREST` so pixel cells stay razor sharp.
- **`vis.figure_to_image(fig, *, close=False)`**: Reads pixels straight from Matplotlib's `fig.canvas.buffer_rgba()` with zero PNG encode/decode overhead.
- **`vis.FrameRecorder`**: Collects frames in memory (`add_image`, `add_grid`, `add_figure`) and exports optimised **GIF**, **animated WebP**, or **H.264 MP4**.

Here is a complete 2D BFS flood-fill animation written with `aoc_common.vis` — no `putdata()`, no `BytesIO`, and no temporary PNG files on disk:

```python
from collections import deque
import numpy as np
import aoc_common.vis as vis

# 0=empty, 1=wall, 2=visited, 3=active frontier, 4=start
palette = [
    (241, 245, 249),  # empty
    (15, 23, 42),     # wall
    (59, 130, 246),   # visited
    (249, 115, 22),   # frontier
    (22, 163, 74),    # start
]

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

## Choosing an Animation Format: GIF vs WebP vs MP4

Huge multi-megabyte GIFs bloat Git repositories and slow down web pages (some of my early 2021–2025 GIFs hit 6–85 MB!). Choose your export format based on length and colour depth:

| Format | Best For | Pros | Cons | How to Export |
| :--- | :--- | :--- | :--- | :--- |
| **Animated WebP** | Almost all web/blog grid & diagram animations | Full 24-bit colour, typically **5–10× smaller than GIF**, native browser support, zero `ffmpeg` needed | Slightly older desktop viewers may not animate it | `recorder.save_webp("out.webp", fps=10, quality=80)` |
| **Optimised GIF** | Short, low-colour diagrams (≤ 60 frames, ≤ 64 colours) or Discord/chat embeds | Universal compatibility everywhere | 256-colour palette cap; balloons rapidly on smooth gradients or > 100 frames | `recorder.save_gif("out.gif", fps=10, colors=64, max_width=800)` |
| **H.264 MP4** | Long simulations (> 100 frames), smooth Matplotlib gradients, or 3D orbits | Scrubbing playback controls, tiny file size for long videos, 30–60 fps | Requires `<video>` tag in Markdown and `ffmpeg` installed | `recorder.save_mp4("out.mp4", fps=24)` or `FuncAnimation.save(..., writer="ffmpeg")` |

> **Rule of thumb:** Default to **`save_webp()`** (or palette-capped **`save_gif(..., colors=64)`** for short diagrams) and switch to **MP4** as soon as an animation crosses ~100 frames or uses 3D/continuous shading.

## Converting Between Pillow, NumPy, Matplotlib, and ImageIO

Because no single Python library does *everything* best, real-world visualisations often hand image data across library boundaries — for example, computing pixels in **NumPy**, annotating or resizing in **Pillow**, plotting axes in **Matplotlib**, or exporting long videos with **ImageIO**. Here is **when and why** you would make each conversion, and the cleanest way to do it.

### Loading and Showing with Pillow

**When & why:** Use Pillow whenever you need to open an existing image file, inspect its dimensions/mode, resize it (e.g. downscaling a hero illustration to `800px` wide progressive JPEG), or save it in a different format.

```python
from pathlib import Path
from PIL import Image

img_file = Path("my_pic.jpg")
with Image.open(img_file) as pil_img:
    print(f"Size: {pil_img.size}, Format: {pil_img.format}, Mode: {pil_img.mode}")
    pil_img.show()
```

### Pillow ↔ NumPy (`asarray` and `Image.fromarray`)

**When & why:**
- **Pillow → NumPy (`np.asarray(pil_img)`):** When you loaded an image with Pillow and want fast vectorised pixel math — e.g. thresholding brightness, inverting channels, masking regions, or feeding pixels into Matplotlib's `ax.imshow()`.
- **NumPy → Pillow (`Image.fromarray(arr)`):** When you computed a 2D AoC grid or RGB array in NumPy and want crisp `NEAREST` upscaling, text overlays via `ImageDraw`, or direct export to PNG, JPEG, GIF, or animated WebP.

Converting between the two is instant and lossless — just remember Pillow reports `(width, height)` while NumPy arrays are row-major `(height, width, 3)`:

```python
import numpy as np
from PIL import Image

# Pillow -> NumPy (height, width, 3) uint8
arr = np.asarray(pil_img)
print(arr.shape, arr.dtype)  # e.g. (225, 400, 3) uint8

# NumPy -> Pillow (Pillow infers RGB automatically from (H, W, 3) uint8)
back_to_pil = Image.fromarray(arr)
```

### Zero-Overhead Matplotlib → Pillow (`buffer_rgba`)

**When & why:** Use this when your frame *needs* Matplotlib features (coordinate axes, legends, polygons, or LaTeX labels), and you want to capture each rendered figure into Pillow or [`FrameRecorder`](#fast-grid-rendering-and-animations-with-aoc_commonvis) to stitch an animated WebP or GIF — without writing temporary PNGs to disk or installing `ffmpeg`.

> **Legacy pattern to avoid:** Older snippets saved every Matplotlib frame into a `BytesIO` buffer with `plt.savefig(frame, format="png")` and re-opened it with `Image.open(frame)`. That wastes CPU compressing and decompressing PNGs on every single frame!

Instead, read the rendered pixel buffer directly (wrapped for you in `vis.figure_to_image(fig, close=True)`):

```python
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

fig, ax = plt.subplots()
ax.plot([0, 1, 2], [0, 1, 4])

fig.canvas.draw()
pil_frame = Image.fromarray(np.asarray(fig.canvas.buffer_rgba())).convert("RGB")
plt.close(fig)  # Always close figures created inside loops!
```

### ImageIO (Niche: Video Streams & MP4)

**When & why:** While my early 2021–2022 scripts used `imageio` for GIFs, **Pillow already handles PNG, JPEG, GIF, and animated WebP natively** with better palette control (`Image.Palette.ADAPTIVE`). Today, reach for `imageio.v3` only when you have a long simulation (> 100 frames) or smooth 3D frames that would bloat as a GIF and want to stream `(H, W, 3)` NumPy frames straight to **H.264 MP4** (or read frames back out of a video file):

```python
import imageio.v3 as iio

# Stream a list of (H, W, 3) uint8 NumPy arrays straight to MP4 (requires ffmpeg):
iio.imwrite("output/simulation.mp4", rgb_frames, fps=24)
```

## Historical AoC Examples (and How They Evolved)

The examples below come from my 2021–2022 AoC solutions. They still work, and I've kept them here with notes showing where modern `NumPy` + `aoc_common.vis` simplifies them.

### Heatmap (2021 Day 9 — Legacy `putdata`)

> **Historical note:** This 2021 snippet builds a flat Python list of RGB tuples and calls `image.putdata(...)`. In new code, build a `(H, W, 3)` `uint8` NumPy array (or pass your grid and palette straight to `vis.grid_to_image(grid, palette, scale=scale)`) instead of looping in Python.

From [2021 Day 9 — Lava Basins](/2021/9):

```python
def render_image(self, target_width: int = 600) -> Image.Image:
    """Render grid as a heatmap image."""
    scale = max(1, target_width // self._width)

    height_values = [
        self.height_at_point(Point(x, y))
        for y in range(self._height)
        for x in range(self._width)
    ]
    max_height = max(height_values)

    # Yellow -> amber -> red: R=255, B=0, G varies with height
    pixel_colour_map = [
        (255, int(255 * ((max_height - h) / max_height)), 0)
        for h in height_values
    ]

    image = Image.new(mode="RGB", size=(self._width, self._height))
    image.putdata(pixel_colour_map)
    return image.resize((self._width * scale, self._height * scale), Image.Resampling.NEAREST)
```

![Heatmap](/assets/images/d9_real_heatmap.png)

### Flashing Grid with Text Overlay (2021 Day 11)

`ImageDraw.Draw` + `textbbox()` (which replaced Pillow 9's removed `textsize()`) is still the cleanest way to stamp crisp counters or labels onto pixel-grid frames. Taken from [2021 Day 11 — Flashing Octopi](/2021/11):

```python
def stamp_generation(image: Image.Image, generation: int) -> None:
    """Draw the current step counter in the bottom-right corner of a Pillow frame."""
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=24)
    text = str(generation)
    left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
    text_w, text_h = right - left, bottom - top
    margin = 10
    draw.text(
        (image.width - text_w - margin, image.height - text_h - margin),
        text,
        font=font,
        fill=(140, 200, 250),
    )
```

![Flashing Octopi](/assets/images/opt_octopi.gif)

### Trench Map (2021 Day 20)

From [2021 Day 20 — Trench Map Enhancement](/2021/20) — using `vis.grid_to_image` with a sparse `set[Point]` becomes just a few lines of NumPy:

```python
def render_trench(pixels: set[Point], min_x: int, max_x: int, min_y: int, max_y: int) -> Image.Image:
    width = (max_x + 1) - min_x
    height = (max_y + 1) - min_y
    grid = np.zeros((height, width), dtype=np.uint8)
    for pt in pixels:
        grid[pt.y - min_y, pt.x - min_x] = 1
    return vis.grid_to_image(grid, [(128, 0, 0), (255, 255, 255)], scale=4)
```

![Trench Map](/assets/images/trench_anim_sample.gif)

### Height Map (2022 Day 8)

From [2022 Day 8 — Treetop Tree House](/2022/8):

![Hidden Trees](/assets/images/hidden_trees.png)

*(For Matplotlib-based animations such as 2022 Day 9 Rope Bridge, `FuncAnimation`, Plotly 3D, Seaborn, and Rich terminal UIs, see [Visualisations and Plots](/python/visualisation).)*
